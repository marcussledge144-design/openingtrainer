// Creator commission math. Plain functions only: no Stripe, no database, no secrets.
// stripe-webhook uses them; tests/creators.mjs checks every rule here.
// Rules (docs/CREATOR-LEDGER.md): 30% of each payment from a referred member, 35% once a creator has 50 paying
// members, 40% at 250. A payment earns only after it clears a 30-day hold with no refund. Payouts from $25.

export type Basis = "gross" | "net";
export const DEFAULTS = { basis: "gross" as Basis, holdDays: 30, minPayoutCents: 2500 };
export const TIERS = [
  { members: 250, pct: 40 },
  { members: 50, pct: 35 },
  { members: 0, pct: 30 },
];

// `qualified` = referred members who already have at least one payment that cleared the hold without a refund.
// "After 50 paying members" means: once 50 have cleared, new payments earn 35%.
export function ratePct(qualified: number): number {
  const n = Number.isFinite(qualified) && qualified > 0 ? Math.floor(qualified) : 0;
  return TIERS.find((t) => n >= t.members)!.pct;
}

// Creator codes: capitals, digits, dash or underscore, 3 to 32 long (same alphabet the visit log keeps).
export function cleanCode(v: unknown): string | null {
  const s = String(v ?? "").trim().toUpperCase();
  return /^[A-Z0-9][A-Z0-9_-]{2,31}$/.test(s) ? s : null;
}

// The app sends `client_reference_id` = the account id, or `<account id>__<CODE>` when it has a creator code from
// the link (?code=). Stripe allows letters, digits, dash and underscore there, up to 200 characters.
const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
export function parseClientRef(ref: unknown): { uid: string; code: string | null } | null {
  const s = String(ref ?? "");
  const uid = s.slice(0, 36);
  if (!UUID.test(uid)) return null;
  const rest = s.slice(36);
  if (!rest) return { uid, code: null };
  if (!rest.startsWith("__")) return null;
  return { uid, code: cleanCode(rest.slice(2)) };
}

export function holdUntil(paidAtSec: number, holdDays = DEFAULTS.holdDays): string {
  return new Date((paidAtSec + holdDays * 86400) * 1000).toISOString();
}

// What a paid invoice is worth, in US cents, before sales tax. Stripe's fee comes from the charge's balance
// transaction (it includes the Managed Payments fee). A non-dollar invoice is converted at Stripe's own rate.
// Anything we can't work out comes back as null, and the line waits for Marcus to look at it.
export function invoiceAmounts(inv: any, bt: any) {
  const charged = Math.max(0, Number(inv?.amount_paid) || 0);
  const taxList = Array.isArray(inv?.total_tax_amounts) ? inv.total_tax_amounts : [];
  const tax = typeof inv?.tax === "number" ? inv.tax : taxList.reduce((s: number, t: any) => s + (Number(t?.amount) || 0), 0);
  const pre = Math.max(0, charged - Math.max(0, tax));
  const cur = String(inv?.currency ?? "usd").toLowerCase();
  const btUsd = bt && typeof bt === "object" && String(bt.currency).toLowerCase() === "usd";
  let gross: number | null = null, fee: number | null = null, note: string | null = null;
  if (cur === "usd") {
    gross = pre;
    fee = btUsd && typeof bt.fee === "number" ? bt.fee : null;
  } else if (btUsd && typeof bt.exchange_rate === "number" && bt.exchange_rate > 0) {
    gross = Math.round(pre * bt.exchange_rate);
    fee = typeof bt.fee === "number" ? bt.fee : null;
  } else {
    note = `paid in ${cur.toUpperCase()} with no dollar amount from Stripe`;
  }
  if (gross !== null && fee === null && !note) note = "Stripe fee not known";
  return { charged_cents: charged, charged_currency: cur, tax_cents: Math.max(0, tax), gross_cents: gross, fee_cents: fee, note };
}

// Commission on one payment. Gross = the price paid before tax; net = that minus Stripe's fee.
// Returns null when the amount it needs is missing (net with no fee known, or no dollar amount).
export function commission(gross: number | null, fee: number | null, basis: Basis, pct: number) {
  if (gross === null) return null;
  if (basis === "net" && fee === null) return null;
  const base = Math.max(0, basis === "net" ? gross - (fee as number) : gross);
  return { basis_cents: base, commission_cents: Math.round((base * pct) / 100) };
}

// A refund or a dispute on a payment that earned a commission.
// - Not paid out yet (status "open"): any refund, full or partial, cancels the whole line. The payment
//   didn't clear without a refund, so it earns nothing.
// - Already paid out: take back the refunded share from the creator's next balance (a negative line).
//   `alreadyBack` = cents taken back for this payment before, so repeated or partial refunds never double count.
export function refundAction(
  line: { status: string; commission_cents: number | null },
  chargeCents: number,
  refundedCents: number,
  alreadyBack = 0,
): { action: "void" } | { action: "reverse"; cents: number } | { action: "none" } {
  if (line.status === "open") return { action: "void" };
  if (line.status !== "paid" || !line.commission_cents || !(chargeCents > 0)) return { action: "none" };
  const share = Math.min(Math.max(refundedCents, 0), chargeCents) / chargeCents;
  const cents = Math.round(line.commission_cents * share) - Math.max(0, alreadyBack);
  return cents > 0 ? { action: "reverse", cents } : { action: "none" };
}

// Nothing on a creator's own purchases: same account, or the same email on either side.
export function isSelfReferral(
  creator: { user_id?: string | null; email?: string | null; paypal_email?: string | null },
  buyer: { uid?: string | null; emails?: (string | null | undefined)[] },
): boolean {
  if (creator.user_id && buyer.uid && creator.user_id === buyer.uid) return true;
  const norm = (e: unknown) => String(e ?? "").trim().toLowerCase();
  const mine = new Set([creator.email, creator.paypal_email].map(norm).filter(Boolean));
  return (buyer.emails ?? []).map(norm).some((e) => e && mine.has(e));
}

// Promotion code ids on a Checkout Session, subscription or invoice, whether Stripe sent ids or whole objects.
export function promoIds(...lists: any[]): string[] {
  const out: string[] = [];
  for (const l of lists) {
    for (const d of Array.isArray(l) ? l : l ? [l] : []) {
      if (!d || typeof d !== "object") continue;
      const p = d.promotion_code;
      const id = typeof p === "string" ? p : p?.id;
      if (id && !out.includes(id)) out.push(id);
    }
  }
  return out;
}

// What the statement on the 5th does with a balance (the SQL function creator_statement does the same).
export function payoutDecision(
  owedCents: number,
  c: { status: string; paypal_email?: string | null; tax_form_on_file?: boolean },
  minCents = DEFAULTS.minPayoutCents,
): { pay: boolean; why: string | null } {
  if (c.status === "forfeited") return { pay: false, why: "forfeited" };
  if (owedCents < minCents) return { pay: false, why: "under the minimum, carries over" };
  if (!c.tax_form_on_file) return { pay: false, why: "needs a W-9 or W-8BEN first" };
  if (!c.paypal_email) return { pay: false, why: "no PayPal email" };
  return { pay: true, why: null };
}
