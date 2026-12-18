// Deletes the signed-in user's account and data, and cancels their Stripe subscription.
// Checks the user's own sign-in token itself (so browser preflight requests work).
import Stripe from "npm:stripe@17.7.0";
import { createClient } from "npm:@supabase/supabase-js@2.120.1";

const cors = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Headers": "authorization, apikey, content-type",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
};
const admin = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!);
const sk = Deno.env.get("STRIPE_SECRET_KEY");
const stripe = sk ? new Stripe(sk, { httpClient: Stripe.createFetchHttpClient() }) : null;

function json(b: unknown, status = 200) {
  return new Response(JSON.stringify(b), { status, headers: { ...cors, "Content-Type": "application/json" } });
}

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: cors });
  if (req.method !== "POST") return json({ error: "method not allowed" }, 405);
  const token = (req.headers.get("Authorization") ?? "").replace(/^Bearer\s+/i, "");
  const { data, error } = await admin.auth.getUser(token);
  if (error || !data?.user) return json({ error: "not signed in" }, 401);
  const uid = data.user.id;

  const { data: prof } = await admin.from("profiles").select("stripe_subscription,pro").eq("id", uid).maybeSingle();
  if (prof?.stripe_subscription && prof.pro) {
    if (!stripe) return json({ error: "billing not configured" }, 500);
    try {
      await stripe.subscriptions.cancel(prof.stripe_subscription);
    } catch (e) {
      const code = (e as any)?.code;
      if (code !== "resource_missing") return json({ error: "could not cancel subscription" }, 502);
    }
  }
  const del = await admin.auth.admin.deleteUser(uid); // profile and progress rows cascade
  if (del.error) return json({ error: "could not delete" }, 500);
  return json({ deleted: true });
});

