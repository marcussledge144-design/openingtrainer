// Stripe tells us about payments here. Stripe signs every call; unsigned calls are rejected.
import Stripe from "npm:stripe@17.7.0";
import { createClient } from "npm:@supabase/supabase-js@2.120.1";

const stripe = new Stripe(Deno.env.get("STRIPE_SECRET_KEY") ?? "", { httpClient: Stripe.createFetchHttpClient() });
const whsec = Deno.env.get("STRIPE_WEBHOOK_SECRET") ?? "";
const db = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!);

const ACTIVE = new Set(["trialing", "active", "past_due"]);

function subFields(sub: Stripe.Subscription) {
  const item = sub.items?.data?.[0] as any;
  const end = (sub as any).current_period_end ?? item?.current_period_end ?? null;
  const interval = item?.price?.recurring?.interval;
  return {
    pro: ACTIVE.has(sub.status),
    plan: interval === "year" ? "year" : interval === "month" ? "month" : null,
    pro_until: end ? new Date(end * 1000).toISOString() : null,
    stripe_subscription: sub.id,
    stripe_customer: typeof sub.customer === "string" ? sub.customer : sub.customer.id,
    updated_at: new Date().toISOString(),
  };
}

// Free Pro that Marcus gives away (plan "comp") never ends. If such an account ever pays too, keep only the
// Stripe ids (so deleting the account still cancels the paid plan) and leave pro, plan and pro_until alone.
async function save(col: "id" | "stripe_customer", val: string, f: ReturnType<typeof subFields>) {
  const { data, error: e1 } = await db.from("profiles").select("plan").eq(col, val).maybeSingle();
  if (e1) throw e1;
  if (!data) return;
  const fields = data.plan === "comp"
    ? { stripe_subscription: f.stripe_subscription, stripe_customer: f.stripe_customer, updated_at: f.updated_at }
    : f;
  const { error } = await db.from("profiles").update(fields).eq(col, val);
  if (error) throw error;
}

Deno.serve(async (req) => {
  if (req.method !== "POST") return new Response("method not allowed", { status: 405 });
  if (!whsec || !Deno.env.get("STRIPE_SECRET_KEY")) return new Response("not configured", { status: 500 });
  const sig = req.headers.get("stripe-signature");
  const body = await req.text();
  let event: Stripe.Event;
  try {
    event = await stripe.webhooks.constructEventAsync(body, sig ?? "", whsec, undefined, Stripe.createSubtleCryptoProvider());
  } catch (_e) {
    return new Response("bad signature", { status: 400 });
  }

  try {
    if (event.type === "checkout.session.completed") {
      const s = event.data.object as Stripe.Checkout.Session;
      const uid = s.client_reference_id;
      if (uid && /^[0-9a-f-]{36}$/i.test(uid) && s.subscription) {
        const sub = await stripe.subscriptions.retrieve(typeof s.subscription === "string" ? s.subscription : s.subscription.id);
        await save("id", uid, subFields(sub));
      }
    } else if (event.type.startsWith("customer.subscription.")) {
      // Stripe doesn't promise event order, so read the subscription's current state instead of
      // trusting this (possibly older) event's copy. Otherwise a late "updated" could undo a cancel.
      const evSub = event.data.object as Stripe.Subscription;
      let sub = evSub;
      try {
        sub = await stripe.subscriptions.retrieve(evSub.id);
      } catch (e) {
        if ((e as any)?.code !== "resource_missing") throw e; // Stripe hiccup: 500 so Stripe retries
      }
      const f = subFields(sub);
      if (event.type === "customer.subscription.deleted" || sub.status === "canceled") f.pro = false;
      await save("stripe_customer", f.stripe_customer, f);
    }
  } catch (e) {
    console.error("webhook handling failed", event.type, String(e));
    return new Response("error", { status: 500 }); // Stripe retries on 5xx
  }
  return new Response(JSON.stringify({ received: true }), { headers: { "Content-Type": "application/json" } });
});

