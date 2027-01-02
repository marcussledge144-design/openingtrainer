// Stripe tells us about payments here. Stripe signs every call; unsigned calls are rejected.
import Stripe from "npm:stripe@17.7.0";
import { createClient } from "npm:@supabase/supabase-js@2.120.1";
import { commission, DEFAULTS, holdUntil, invoiceAmounts, isSelfReferral, parseClientRef, promoIds, ratePct, refundAction } from "../_shared/creators.ts";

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

// ---- creator codes and the payout ledger (docs/CREATOR-LEDGER.md) ----
// Tables: creators, creator_attributions, creator_ledger, creator_payouts, creator_settings (service role only).
// CREATOR_LEDGER=off in the function's settings turns all of this off without a redeploy.
const ledgerOn = () => (Deno.env.get("CREATOR_LEDGER") ?? "on") !== "off";
const idOf = (x: any): string | null => (typeof x === "string" ? x : x?.id ?? null);

async function settings() {
  const { data, error } = await db.from("creator_settings").select("commission_basis,hold_days").maybeSingle();
  if (error) throw error;
  return {
    basis: data?.commission_basis === "net" ? "net" as const : DEFAULTS.basis,
    holdDays: Number.isInteger(data?.hold_days) ? data!.hold_days : DEFAULTS.holdDays,
  };
}

async function creatorBy(col: "code" | "stripe_promotion_code" | "id", val: string) {
  const { data, error } = await db.from("creators").select("id,code,status,user_id,email,paypal_email").eq(col, val).maybeSingle();
  if (error) throw error;
  return data;
}

// First touch, locked: the first creator recorded for an account keeps it for life (the table refuses changes).
// Promotion code first (what the buyer actually used), then checkout metadata, then the code from the link.
async function attribute(uid: string, customer: string | null, found: { promo: string[]; meta?: string | null; link?: string | null; promoSource?: string }, emails: (string | null | undefined)[]) {
  const tries: [string, "code" | "stripe_promotion_code", string][] = [
    ...found.promo.map((p) => [found.promoSource ?? "promo_code", "stripe_promotion_code", p] as [string, "stripe_promotion_code", string]),
    ...(found.meta ? [["checkout_metadata", "code", String(found.meta).trim().toUpperCase()] as [string, "code", string]] : []),
    ...(found.link ? [["link_code", "code", found.link] as [string, "code", string]] : []),
  ];
  for (const [source, col, val] of tries) {
    const c = await creatorBy(col, val);
    if (!c || c.status !== "active") continue; // paused or forfeited creators take no new members
    const { data: p } = await db.from("profiles").select("email").eq("id", uid).maybeSingle();
    const self = isSelfReferral(c, { uid, emails: [...emails, p?.email] });
    const { error } = await db.from("creator_attributions").upsert(
      { subscriber_id: uid, creator_id: c.id, code: c.code, source, stripe_customer: customer, self_referral: self },
      { onConflict: "subscriber_id", ignoreDuplicates: true },
    );
    if (error) throw error;
    break;
  }
  // an account that was already attributed (or just was) gets its Stripe customer filled in, so invoices find it
  if (customer) {
    const { error } = await db.from("creator_attributions").update({ stripe_customer: customer }).eq("subscriber_id", uid).is("stripe_customer", null);
    if (error) throw error;
  }
}

async function attributionFor(customer: string) {
  const a = await db.from("creator_attributions").select("subscriber_id,creator_id,self_referral").eq("stripe_customer", customer).maybeSingle();
  if (a.error) throw a.error;
  if (a.data) return a.data;
  const p = await db.from("profiles").select("id").eq("stripe_customer", customer).maybeSingle();
  if (p.error) throw p.error;
  if (!p.data) return null;
  const b = await db.from("creator_attributions").select("subscriber_id,creator_id,self_referral").eq("subscriber_id", p.data.id).maybeSingle();
  if (b.error) throw b.error;
  return b.data ? { ...b.data, uid: p.data.id } : { uid: p.data.id, creator_id: null, self_referral: false };
}

// A paid invoice from a referred member becomes one commission line, waiting out the hold.
async function onInvoicePaid(evInv: Stripe.Invoice): Promise<string> {
  const inv: any = await stripe.invoices.retrieve(evInv.id!, { expand: ["charge.balance_transaction", "discounts"] });
  if (!(inv.amount_paid > 0)) return "nothing paid";
  const customer = idOf(inv.customer);
  if (!customer) return "no customer";
  let a: any = await attributionFor(customer);
  if (!a?.creator_id) {
    // paid with a creator's promotion code before we saw the checkout (Stripe doesn't promise order)
    const promo = promoIds(inv.discounts, inv.discount);
    if (!promo.length) return "no creator";
    if (!a?.uid) {
      for (const p of promo) if ((await creatorBy("stripe_promotion_code", p))?.status === "active") throw new Error("creator invoice before its checkout; retry later");
      return "no creator";
    }
    await attribute(a.uid, customer, { promo, promoSource: "invoice_promo" }, [inv.customer_email]);
    a = await attributionFor(customer);
    if (!a?.creator_id) return "no creator";
  }
  if (a.self_referral) return "creator's own purchase";
  const c = await creatorBy("id", a.creator_id);
  if (!c || c.status === "forfeited") return "creator forfeited";
  const s = await settings();
  const charge = inv.charge && typeof inv.charge === "object" ? inv.charge : null;
  const bt = charge?.balance_transaction && typeof charge.balance_transaction === "object" ? charge.balance_transaction : null;
  const amt = invoiceAmounts(inv, bt);
  const { data: n, error: e1 } = await db.rpc("creator_qualified_count", { p_creator: c.id });
  if (e1) throw e1;
  const pct = ratePct(Number(n) || 0);
  const com = commission(amt.gross_cents, amt.fee_cents, s.basis, pct);
  const paidAt = inv.status_transitions?.paid_at ?? Math.floor(Date.now() / 1000);
  const { error } = await db.from("creator_ledger").upsert({
    dedupe_key: `inv:${inv.id}`, kind: "commission", creator_id: c.id, subscriber_id: a.subscriber_id ?? a.uid ?? null,
    stripe_customer: customer, stripe_invoice: inv.id, stripe_charge: idOf(inv.charge),
    charged_cents: amt.charged_cents, charged_currency: amt.charged_currency, tax_cents: amt.tax_cents,
    gross_cents: amt.gross_cents, fee_cents: amt.fee_cents, basis: s.basis, basis_cents: com?.basis_cents ?? null,
    rate_pct: pct, commission_cents: com?.commission_cents ?? null,
    paid_at: new Date(paidAt * 1000).toISOString(), hold_until: holdUntil(paidAt, s.holdDays),
    note: com ? null : amt.note ?? "amount needs a look",
  }, { onConflict: "dedupe_key", ignoreDuplicates: true });
  if (error) throw error;
  return com ? `recorded ${pct}%` : "recorded, needs a look";
}

// A refund or dispute: cancel the line if it isn't paid out yet, otherwise take the refunded share back.
async function onRefund(chargeId: string, key: string, fullAmount: boolean): Promise<string> {
  const ch: any = await stripe.charges.retrieve(chargeId);
  const cols = "id,status,commission_cents,creator_id,subscriber_id,stripe_customer,stripe_invoice";
  let q = await db.from("creator_ledger").select(cols).eq("kind", "commission").eq("stripe_charge", ch.id).maybeSingle();
  if (q.error) throw q.error;
  if (!q.data && idOf(ch.invoice)) {
    q = await db.from("creator_ledger").select(cols).eq("kind", "commission").eq("stripe_invoice", idOf(ch.invoice)!).maybeSingle();
    if (q.error) throw q.error;
  }
  const line: any = q.data;
  if (!line) return "not a creator payment";
  const back = await db.from("creator_ledger").select("commission_cents").eq("reverses", line.id);
  if (back.error) throw back.error;
  const already = -((back.data ?? []) as any[]).reduce((s, r) => s + (r.commission_cents ?? 0), 0);
  const act = refundAction(line, ch.amount, fullAmount ? ch.amount : ch.amount_refunded, already);
  if (act.action === "void") {
    const { error } = await db.from("creator_ledger").update({ status: "void", void_reason: fullAmount ? "disputed" : "refunded", voided_at: new Date().toISOString() })
      .eq("id", line.id).eq("status", "open");
    if (error) throw error;
    return "commission canceled";
  }
  if (act.action === "reverse") {
    const now = new Date().toISOString();
    const { error } = await db.from("creator_ledger").upsert({
      dedupe_key: key, kind: "reversal", reverses: line.id, creator_id: line.creator_id, subscriber_id: line.subscriber_id,
      stripe_customer: line.stripe_customer, stripe_invoice: line.stripe_invoice, stripe_charge: ch.id,
      commission_cents: -act.cents, paid_at: now, hold_until: now, note: fullAmount ? "disputed after payout" : "refunded after payout",
    }, { onConflict: "dedupe_key", ignoreDuplicates: true });
    if (error) throw error;
    return `took back ${act.cents} cents`;
  }
  return "nothing to change";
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
      const ref = parseClientRef(s.client_reference_id); // "<account id>" or "<account id>__<CREATOR CODE>"
      if (ref && s.subscription) {
        const sub = await stripe.subscriptions.retrieve(typeof s.subscription === "string" ? s.subscription : s.subscription.id, { expand: ["discounts"] });
        const f = subFields(sub);
        await save("id", ref.uid, f);
        // Pro is saved first; a creator-ledger problem is logged and never holds up Pro or makes Stripe retry
        if (ledgerOn()) {
          try {
            const sess: any = s;
            await attribute(ref.uid, f.stripe_customer, {
              promo: promoIds(sess.discounts, (sub as any).discounts, (sub as any).discount),
              meta: sess.metadata?.creator_code ?? null, link: ref.code,
            }, [sess.customer_details?.email, sess.customer_email]);
          } catch (e) {
            console.error("creator attribution failed", ref.uid, (e as any)?.message ?? JSON.stringify(e));
          }
        }
      }
    } else if (event.type === "invoice.paid" || event.type === "invoice.payment_succeeded") {
      if (ledgerOn()) console.log("creator ledger", event.type, await onInvoicePaid(event.data.object as Stripe.Invoice));
    } else if (event.type === "charge.refunded") {
      if (ledgerOn()) {
        const ch = event.data.object as Stripe.Charge;
        console.log("creator ledger refund", ch.id, await onRefund(ch.id, `rev:${ch.id}:${ch.amount_refunded}`, false));
      }
    } else if (event.type === "charge.dispute.created") {
      if (ledgerOn()) {
        const d = event.data.object as Stripe.Dispute;
        console.log("creator ledger dispute", d.id, await onRefund(idOf(d.charge)!, `dsp:${d.id}`, true));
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
    console.error("webhook handling failed", event.type, (e as any)?.message ?? String(e));
    return new Response("error", { status: 500 }); // Stripe retries on 5xx
  }
  return new Response(JSON.stringify({ received: true }), { headers: { "Content-Type": "application/json" } });
});

