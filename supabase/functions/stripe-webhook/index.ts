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

// ---- trial reminder: one email, 3 days before the first charge (wording approved by Marcus, Dec 28, 2026) ----
// Stripe sends its own reminder for trials longer than 7 days, so this covers only the 7-day ones.
const PORTAL = "https://billing.stripe.com/p/login/6oU3cxezGgvx3N58Ai5ZC00";
const DAY = 86400;

// Dates are worked out in US Pacific time: everyone east of it reaches the end of the "cancel by" day sooner,
// so that date is never too late. Hawaii and Alaska are further west and get their own.
function zone(a: { country?: string | null; state?: string | null; postal_code?: string | null } | null | undefined) {
  if (a?.country === "US" && (a.state === "HI" || /^96[78]/.test(a.postal_code ?? ""))) return "Pacific/Honolulu";
  if (a?.country === "US" && (a.state === "AK" || /^99[5-9]/.test(a.postal_code ?? ""))) return "America/Anchorage";
  return "America/Los_Angeles";
}

function reminderEmail(end: number, interval: string, cents: number, discounted: boolean, tz: string) {
  const day = (t: number) => new Intl.DateTimeFormat("en-US", { weekday: "long", month: "long", day: "numeric", timeZone: tz }).format(new Date(t * 1000));
  const ends = day(end), by = day(end - DAY), price = "$" + (cents % 100 ? (cents / 100).toFixed(2) : String(cents / 100));
  const again = interval === "year" ? "the same once a year until you turn off renewal" : "the same every month until you cancel";
  const charge = discounted
    ? `Your card will then be charged ${price} minus your discount, plus sales tax where it applies. After any discount ends, you pay ${price} ${interval === "year" ? "once a year until you turn off renewal" : "every month until you cancel"}.`
    : `Your card will then be charged ${price}, plus sales tax where it applies, and ${again}.`;
  const p = [
    "Hi,",
    `Your free trial ends on ${ends}. ${charge}`,
    "Want to keep going? You don't need to do anything.",
    `Not for you? Cancel by ${by} and you won't be charged:`,
    "You keep full access until the trial ends either way.",
    "Any questions, just reply to this email.",
    "Marcus, ChessSplits",
  ];
  const steps = ["Sign in with this email address.", "Choose Cancel plan."];
  const text = [...p.slice(0, 4), `1. Open Manage plan: ${PORTAL}\n2. ${steps[0]}\n3. ${steps[1]}`, ...p.slice(4)].join("\n\n");
  const tag = (x: string) => `<p style="margin:0 0 16px">${x}</p>`;
  const html = `<div style="font:16px/1.55 Arial,Helvetica,sans-serif;color:#1c2320;max-width:560px">${p.slice(0, 4).map(tag).join("")}` +
    `<ol style="margin:0 0 16px;padding-left:22px"><li>Open <a href="${PORTAL}" style="color:#0b7a4b">Manage plan</a></li><li>${steps[0]}</li><li>${steps[1]}</li></ol>${p.slice(4).map(tag).join("")}</div>`;
  return { subject: `Your ChessSplits trial ends on ${ends}`, text, html };
}

// Resend sends it (the domain is already verified there). The key can only send, and only from chesssplits.com.
// The same `once` value within 24 hours never sends a second email, even if Stripe repeats its message.
async function sendMail(to: string, m: { subject: string; text: string; html: string }, once: string) {
  const key = Deno.env.get("RESEND_API_KEY");
  if (!key) throw new Error("mail not configured");
  const r = await fetch("https://api.resend.com/emails", {
    method: "POST",
    headers: { Authorization: `Bearer ${key}`, "Content-Type": "application/json", "Idempotency-Key": once },
    body: JSON.stringify({ from: '"Marcus, ChessSplits" <marcus@chesssplits.com>', to: [to], ...m }),
    signal: AbortSignal.timeout(15000),
  });
  if (r.status === 409) return; // already sent, or being sent by a repeat of this message right now
  if (!r.ok) throw new Error(`mail ${r.status} ${(await r.text()).slice(0, 200)}`);
}

async function remindTrial(sub: Stripe.Subscription) {
  const end = sub.trial_end, start = sub.trial_start, item = sub.items?.data?.[0];
  if (sub.status !== "trialing" || !end || !start || !item) return "not on a trial";
  if (sub.cancel_at_period_end || sub.cancel_at || sub.canceled_at) return "already canceled";
  if (sub.metadata?.trial_reminder) return "already sent";
  if (end - start > 7.5 * DAY) return "Stripe reminds longer trials";
  if (end - Date.now() / 1000 < 1.5 * DAY) return "too late to be useful";
  const c = await stripe.customers.retrieve(typeof sub.customer === "string" ? sub.customer : sub.customer.id);
  if (c.deleted || !c.email) return "no email address";
  const m = reminderEmail(end, item.price.recurring?.interval ?? "month", item.price.unit_amount ?? 0, !!(sub.discounts?.length), zone(c.address));
  await sendMail(c.email, m, `trial-reminder-${sub.id}`);
  // remember it on the subscription; if only this step fails, don't report an error, or Stripe would retry and send twice
  try {
    await stripe.subscriptions.update(sub.id, { metadata: { trial_reminder: new Date().toISOString() } });
  } catch (e) {
    console.error("reminder sent but not recorded", sub.id, String(e));
  }
  return "sent";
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
      if (event.type === "customer.subscription.trial_will_end") {
        const reminder = await remindTrial(sub);
        console.log("trial reminder", sub.id, reminder);
        return new Response(JSON.stringify({ received: true, reminder }), { headers: { "Content-Type": "application/json" } });
      }
    }
  } catch (e) {
    console.error("webhook handling failed", event.type, String(e));
    return new Response("error", { status: 500 }); // Stripe retries on 5xx
  }
  return new Response(JSON.stringify({ received: true }), { headers: { "Content-Type": "application/json" } });
});

