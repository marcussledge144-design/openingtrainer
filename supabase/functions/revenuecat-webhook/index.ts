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

// The same Apple ID used on a second ChessSplits account: RevenueCat moves the subscription there and sends TRANSFER, which has
// no product or end date. Move what we know from the old account to the new one. If the old account isn't on Pro, change nothing:
// the purchase or renewal event sets it, and the app asks RevenueCat itself.
async function transfer(ev: any) {
  const pick = (a: unknown) => (Array.isArray(a) ? a : []).filter((x) => typeof x === "string" && UUID.test(x)) as string[];
  const to = pick(ev.transferred_to)[0], from = pick(ev.transferred_from).filter((x) => x !== to);
  if (!to || !from.length) return new Response("ignored: no accounts to move between");
  const read = (id: string) => db.from("profiles").select("id,stripe_subscription,pro,plan,pro_until").eq("id", id).maybeSingle();
  const { data: dst, error } = await read(to);
  if (error) return new Response("db read failed", { status: 500 });
  const now = new Date().toISOString();
  for (const id of from) {
    const { data: src, error: e1 } = await read(id);
    if (e1) return new Response("db read failed", { status: 500 });
    if (!src || !src.pro || src.plan === "comp" || src.stripe_subscription || !src.pro_until || Date.parse(src.pro_until) <= Date.now()) continue;
    if (dst && !dst.pro) { // new account first, so a failure in between never leaves the person without Pro
      const { error: e2 } = await db.from("profiles").update({ pro: true, plan: src.plan, pro_until: src.pro_until, stripe_subscription: null, updated_at: now }).eq("id", to);
      if (e2) return new Response("db write failed", { status: 500 });
      dst.pro = true;
    }
    const { error: e3 } = await db.from("profiles").update({ pro: false, updated_at: now }).eq("id", id);
    if (e3) return new Response("db write failed", { status: 500 });
  }
  return new Response("ok");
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
  if (ev.type === "TRANSFER") return await transfer(ev);
  // the Supabase user: app_user_id, or one of its aliases (anonymous ids start with $RCAnonymousID)
  const ids = [ev.app_user_id, ev.original_app_user_id, ...(ev.aliases ?? [])].filter((x: unknown) => typeof x === "string" && UUID.test(x as string));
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
    // Pro was off, so any Stripe plan on this account is over: forget it, or it would keep Pro on after the App Store one ends
    ? { pro: true, plan, pro_until: until!.toISOString(), updated_at: new Date().toISOString(), ...(prof.pro ? {} : { stripe_subscription: null }) }
    : { pro: false, pro_until: until ? until.toISOString() : null, updated_at: new Date().toISOString() };
  const { error } = await db.from("profiles").update(fields).eq("id", uid);
  if (error) return new Response("db write failed", { status: 500 });
  return new Response("ok");
});
