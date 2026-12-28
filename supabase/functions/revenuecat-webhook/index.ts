// RevenueCat tells us about iPhone (App Store) subscriptions here, the way Stripe does for the web.
// RevenueCat can't sign its calls, so it sends a shared secret in the Authorization header. Marcus sets the
// same value in two places: RevenueCat > Integrations > Webhooks > Authorization header, and the Supabase
// secret REVENUECAT_WEBHOOK_AUTH. Calls without it are rejected; with no secret set, nothing is accepted.
// The iPhone app logs in to RevenueCat with the Supabase user id, so app_user_id is profiles.id.
import { createClient } from "npm:@supabase/supabase-js@2.120.1";

const auth = Deno.env.get("REVENUECAT_WEBHOOK_AUTH") ?? "";
const db = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!);
const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
const ENTITLEMENT = "chesssplits_pro"; // the entitlement identifier in the RevenueCat dashboard

function same(a: string, b: string) { // constant-time compare
  if (a.length !== b.length) return false;
  let d = 0; for (let i = 0; i < a.length; i++) d |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return d === 0;
}

Deno.serve(async (req) => {
  if (req.method !== "POST") return new Response("method not allowed", { status: 405 });
  if (!auth) return new Response("not configured", { status: 500 });
  const got = (req.headers.get("authorization") ?? "").replace(/^Bearer\s+/i, "");
  if (!same(got, auth)) return new Response("unauthorized", { status: 401 });
  let ev: any;
  try { ev = (await req.json())?.event; } catch { return new Response("bad json", { status: 400 }); }
  if (!ev || !ev.type) return new Response("no event", { status: 400 });
  if (ev.type === "TEST") return new Response("ok");
  if (ev.entitlement_ids && !ev.entitlement_ids.includes(ENTITLEMENT)) return new Response("ignored: other entitlement");
  // the Supabase user: app_user_id, or one of its aliases (anonymous ids start with $RCAnonymousID)
  const ids = [ev.app_user_id, ev.original_app_user_id, ...(ev.aliases ?? []), ...(ev.transferred_to ?? [])].filter((x: unknown) => typeof x === "string" && UUID.test(x as string));
  if (!ids.length) return new Response("ignored: no account id");
  const uid = ids[0] as string;
  const until = typeof ev.expiration_at_ms === "number" ? new Date(ev.expiration_at_ms) : null;
  const active = ev.type !== "EXPIRATION" && !!until && until.getTime() > Date.now();
  const plan = /year|annual/i.test(ev.product_id ?? "") ? "year" : "month";
  const { data: prof, error: e1 } = await db.from("profiles").select("id,stripe_subscription,pro,plan").eq("id", uid).maybeSingle();
  if (e1) return new Response("db read failed", { status: 500 });
  if (!prof) return new Response("ignored: unknown account");
  // free Pro that Marcus gives away (plan "comp") never ends, whatever happens in the App Store
  if (prof.plan === "comp") return new Response("kept: complimentary");
  // someone who also pays through Stripe keeps Pro when the Apple one ends; Stripe's webhook owns that
  if (!active && prof.stripe_subscription && prof.pro) return new Response("kept: stripe subscription");
  const fields = active
    ? { pro: true, plan, pro_until: until!.toISOString(), updated_at: new Date().toISOString() }
    : { pro: false, pro_until: until ? until.toISOString() : null, updated_at: new Date().toISOString() };
  const { error } = await db.from("profiles").update(fields).eq("id", uid);
  if (error) return new Response("db write failed", { status: 500 });
  return new Response("ok");
});
