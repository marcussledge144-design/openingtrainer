// Creator codes and the payout ledger: the commission math (supabase/functions/_shared/creators.ts) and the
// stripe-webhook paths that use it, against a fake Stripe and a fake database. Nothing real is called.
// Run: node tests/creators.mjs      (Node 23.2 or newer)
// The SQL side (statement, payouts, forfeits, lock-down) is checked against a real Postgres by tests/creator_sql.sh in CI.
import fs from "node:fs"; import { stripTypeScriptTypes } from "node:module"; import path from "node:path"; import { pathToFileURL } from "node:url"; import os from "node:os";

const root = path.resolve(import.meta.dirname, ".."), dir = fs.mkdtempSync(path.join(os.tmpdir(), "cs-creators-"));
let bad = 0;
const ck = (n, ok, info) => { console.log((ok ? "PASS " : "FAIL ") + n, ok ? "" : JSON.stringify(info)); if (!ok) bad++; };
const gen = (src, out) => { fs.writeFileSync(path.join(dir, out), stripTypeScriptTypes(src, { mode: "transform" })); return path.join(dir, out); };
const C = await import(pathToFileURL(gen(fs.readFileSync(path.join(root, "supabase/functions/_shared/creators.ts"), "utf8"), "creators.gen.mjs")));

// ---------------- the math ----------------
ck("tier: 30% to start", C.ratePct(0) === 30 && C.ratePct(49) === 30);
ck("tier: 35% once 50 members have a cleared payment", C.ratePct(50) === 35 && C.ratePct(249) === 35);
ck("tier: 40% from 250", C.ratePct(250) === 40 && C.ratePct(5000) === 40);
ck("tier: nonsense counts as zero", C.ratePct(NaN) === 30 && C.ratePct(-4) === 30 && C.ratePct(undefined) === 30);
ck("codes: capitals, 3 to 32 long", C.cleanCode(" maya10 ") === "MAYA10" && C.cleanCode("AB") === null && C.cleanCode("A B C") === null && C.cleanCode("X".repeat(33)) === null && C.cleanCode("CHESS_GM-1") === "CHESS_GM-1");
const U = "11111111-1111-4111-8111-111111111111";
ck("client ref: a bare account id", JSON.stringify(C.parseClientRef(U)) === JSON.stringify({ uid: U, code: null }));
ck("client ref: account id with a creator code", C.parseClientRef(U + "__maya10")?.code === "MAYA10" && C.parseClientRef(U + "__maya10")?.uid === U);
ck("client ref: junk after the id is refused", C.parseClientRef(U + "junk") === null && C.parseClientRef("u1") === null && C.parseClientRef(null) === null);
ck("client ref: a bad code keeps the account but drops the code", JSON.stringify(C.parseClientRef(U + "__a!")) === JSON.stringify({ uid: U, code: null }));
const jan1 = Date.parse("2027-01-01T12:00:00Z") / 1000;
ck("hold: 30 days after the payment", C.holdUntil(jan1) === "2027-01-31T12:00:00.000Z" && C.holdUntil(jan1, 0) === "2027-01-01T12:00:00.000Z");
let a = C.invoiceAmounts({ amount_paid: 400, currency: "usd", tax: 0 }, { currency: "usd", fee: 56 });
ck("amounts: $4 with Stripe's fee", a.gross_cents === 400 && a.fee_cents === 56 && a.note === null, a);
a = C.invoiceAmounts({ amount_paid: 432, currency: "usd", tax: 32 }, { currency: "usd", fee: 57 });
ck("amounts: sales tax is never commissioned", a.gross_cents === 400 && a.tax_cents === 32 && a.charged_cents === 432, a);
a = C.invoiceAmounts({ amount_paid: 432, currency: "usd", total_tax_amounts: [{ amount: 20 }, { amount: 12 }] }, null);
ck("amounts: tax from the tax list; no fee known says so", a.gross_cents === 400 && a.fee_cents === null && /fee/.test(a.note), a);
a = C.invoiceAmounts({ amount_paid: 400, currency: "eur", tax: 0 }, { currency: "usd", fee: 60, exchange_rate: 1.1 });
ck("amounts: euros converted at Stripe's rate", a.gross_cents === 440 && a.fee_cents === 60, a);
a = C.invoiceAmounts({ amount_paid: 400, currency: "eur" }, null);
ck("amounts: a foreign payment with no dollar amount waits for a look", a.gross_cents === null && /EUR/.test(a.note), a);
ck("commission: 30% of $4 is $1.20, of $35 is $10.50", C.commission(400, 56, "gross", 30).commission_cents === 120 && C.commission(3500, null, "gross", 30).commission_cents === 1050);
ck("commission: 35% and 40% of $4", C.commission(400, 56, "gross", 35).commission_cents === 140 && C.commission(400, 56, "gross", 40).commission_cents === 160);
ck("commission: a first payment 20% off ($3.20) earns 96 cents", C.commission(320, 40, "gross", 30).commission_cents === 96);
ck("commission: net of fees ($4 - 56c) earns $1.03", C.commission(400, 56, "net", 30).commission_cents === 103 && C.commission(400, 56, "net", 30).basis_cents === 344);
ck("commission: half a cent rounds up (35% of $3.33 is $1.17)", C.commission(333, 0, "gross", 35).commission_cents === 117);
ck("commission: net with no fee known is left for a look", C.commission(400, null, "net", 30) === null && C.commission(null, 5, "gross", 30) === null);
ck("refund: before payout the whole line is canceled, even a partial refund", C.refundAction({ status: "open", commission_cents: 120 }, 400, 100).action === "void");
ck("refund: nothing to do on a canceled or forfeited line", C.refundAction({ status: "void", commission_cents: 120 }, 400, 400).action === "none" && C.refundAction({ status: "forfeited", commission_cents: 120 }, 400, 400).action === "none");
let r = C.refundAction({ status: "paid", commission_cents: 120 }, 400, 400);
ck("refund: after payout the commission is taken back", r.action === "reverse" && r.cents === 120, r);
r = C.refundAction({ status: "paid", commission_cents: 120 }, 400, 200);
ck("refund: half refunded after payout takes back half", r.action === "reverse" && r.cents === 60, r);
r = C.refundAction({ status: "paid", commission_cents: 120 }, 400, 400, 60);
ck("refund: the rest of a later full refund, never twice", r.action === "reverse" && r.cents === 60 && C.refundAction({ status: "paid", commission_cents: 120 }, 400, 400, 120).action === "none", r);
ck("own purchase: same account", C.isSelfReferral({ user_id: U }, { uid: U }));
ck("own purchase: same email, any case", C.isSelfReferral({ email: "Maya@Example.com" }, { uid: "x", emails: [null, " maya@example.com"] }) && C.isSelfReferral({ paypal_email: "pay@maya.tv" }, { emails: ["PAY@maya.tv"] }));
ck("own purchase: a stranger is not", !C.isSelfReferral({ user_id: U, email: "maya@example.com" }, { uid: "other", emails: ["fan@example.com", null] }));
ck("promo ids: from ids and objects, no repeats", JSON.stringify(C.promoIds([{ promotion_code: "promo_A" }, "di_1", null], [{ promotion_code: { id: "promo_B" } }], { promotion_code: "promo_A" })) === '["promo_A","promo_B"]');
ck("payout: under $25 carries over", C.payoutDecision(2499, { status: "active", paypal_email: "p", tax_form_on_file: true }).why === "under the minimum, carries over");
ck("payout: needs a tax form, then a PayPal email", C.payoutDecision(2500, { status: "active", paypal_email: "p" }).pay === false && C.payoutDecision(2500, { status: "active", tax_form_on_file: true }).why === "no PayPal email");
ck("payout: $25 with everything on file is paid; forfeited never", C.payoutDecision(2500, { status: "active", paypal_email: "p", tax_form_on_file: true }).pay && !C.payoutDecision(9999, { status: "forfeited", paypal_email: "p", tax_form_on_file: true }).pay);

// ---------------- the webhook, with a fake Stripe and a fake database ----------------
let env = {}, handler, T, invs, charges, subs, failTable = null;
globalThis.Deno = { env: { get: (k) => env[k] ?? (k === "CREATOR_LEDGER" ? undefined : "x") }, serve: (h) => { handler = h } };
globalThis.__Stripe = class {
  static createFetchHttpClient() {} static createSubtleCryptoProvider() {}
  webhooks = { constructEventAsync: async (b) => JSON.parse(b) };
  subscriptions = { retrieve: async (id) => subs[id], update: async () => {} };
  invoices = { retrieve: async (id) => structuredClone(invs[id]) };
  charges = { retrieve: async (id) => structuredClone(charges[id]) };
  customers = { retrieve: async () => ({ email: "x@example.com" }) };
};
const UNIQUE = { creator_attributions: ["subscriber_id", "stripe_customer"], creator_ledger: ["dedupe_key"], creators: ["code", "stripe_promotion_code"] };
let nextId = 1;
globalThis.__db = () => ({
  rpc: async (name, args) => {
    if (name !== "creator_qualified_count") return { data: null, error: { message: "no such function" } };
    const now = Date.now(), who = new Set(T.creator_ledger.filter((l) => l.creator_id === args.p_creator && l.kind === "commission" && ["open", "paid"].includes(l.status) && Date.parse(l.hold_until) <= now).map((l) => l.subscriber_id));
    return { data: who.size, error: null };
  },
  from: (t) => {
    let op = "select", val = null, opts = {}; const f = [];
    const rowsOf = () => (T[t] ??= []);
    const match = (r) => f.every(([c, v]) => (v === null ? r[c] == null : r[c] === v));
    const run = () => {
      if (failTable === t) return { data: null, error: { message: "database down" } };
      const rows = rowsOf();
      if (op === "select") return { data: rows.filter(match).map((r) => ({ ...r })), error: null };
      if (op === "update") {
        for (const r of rows.filter(match)) {
          if (t === "creator_attributions" && val.creator_id && val.creator_id !== r.creator_id) return { error: { message: "creator attribution is locked" } };
          Object.assign(r, val);
        }
        return { error: null };
      }
      if (op === "upsert") {
        const key = opts.onConflict;
        if (rows.some((r) => r[key] === val[key])) return opts.ignoreDuplicates ? { error: null } : { error: { message: "dup" } };
        for (const u of UNIQUE[t] ?? []) if (val[u] != null && rows.some((r) => r[u] === val[u])) return { error: { message: `duplicate ${u}` } };
        rows.push({ id: nextId++, status: "open", ...val });
        return { error: null };
      }
    };
    const q = {
      select: () => q, eq: (c, v) => (f.push([c, v]), q), is: (c, v) => (f.push([c, v]), q),
      update: (x) => ((op = "update"), (val = x), q),
      upsert: async (x, o) => ((op = "upsert"), (val = x), (opts = o || {}), run()),
      maybeSingle: async () => { const r = run(); if (r.error) return r; if (r.data.length > 1) return { data: null, error: { message: "more than one row" } }; return { data: r.data[0] ?? null, error: null }; },
      then: (ok, no) => Promise.resolve(run()).then(ok, no),
    };
    return q;
  },
});
let src = fs.readFileSync(path.join(root, "supabase/functions/stripe-webhook/index.ts"), "utf8")
  .replace(/^import Stripe.*$/m, "const Stripe=globalThis.__Stripe;").replace(/^import \{ createClient \}.*$/m, "const createClient=globalThis.__db;")
  .replace(/"\.\.\/_shared\/creators\.ts"/, '"./creators.gen.mjs"');
await import(pathToFileURL(gen(src, "stripe-webhook.gen.mjs")));
const post = async (type, object) => { const res = await handler(new Request("http://x", { method: "POST", headers: { "stripe-signature": "s" }, body: JSON.stringify({ type, data: { object } }) })); return res.status; };

const CR = "cccccccc-cccc-4ccc-8ccc-cccccccccccc", V = "22222222-2222-4222-8222-222222222222", W = "33333333-3333-4333-8333-333333333333";
const MAYA = { id: "cr_maya", code: "MAYA10", status: "active", user_id: CR, email: "maya@example.com", paypal_email: "pay@maya.tv", stripe_promotion_code: "promo_maya" };
function fresh() {
  T = {
    creators: [structuredClone(MAYA), { id: "cr_paused", code: "NAP10", status: "paused", stripe_promotion_code: "promo_nap" }, { id: "cr_gone", code: "GONE10", status: "forfeited", stripe_promotion_code: "promo_gone" }],
    creator_attributions: [], creator_ledger: [], creator_settings: [{ commission_basis: "gross", hold_days: 30 }],
    profiles: [{ id: U, email: "fan@example.com", plan: null }, { id: V, email: "fan2@example.com", plan: null }, { id: CR, email: "maya@example.com", plan: null }, { id: W, email: "fan3@example.com", plan: null }],
  };
  subs = { sub_1: { id: "sub_1", status: "trialing", customer: "cus_1", current_period_end: 1800000000, items: { data: [{ price: { recurring: { interval: "month" } } }] }, discounts: [] } };
  invs = {}; charges = {}; env = {}; failTable = null;
}
const checkout = (ref, extra = {}, cus = "cus_1") => { subs.sub_1.customer = cus; return post("checkout.session.completed", { client_reference_id: ref, subscription: "sub_1", ...extra }); };
const paidAt = (daysAgo) => Math.floor(Date.now() / 1000) - daysAgo * 86400;
const invoice = (id, cus, cents, days = 0, x = {}) => { invs[id] = { id, customer: cus, amount_paid: cents, currency: "usd", tax: 0, status_transitions: { paid_at: paidAt(days) }, charge: { id: "ch_" + id, balance_transaction: { currency: "usd", fee: Math.round(cents * 0.064 + 30) } }, discounts: [], ...x }; charges["ch_" + id] = { id: "ch_" + id, amount: cents, amount_refunded: 0, invoice: id }; return post("invoice.paid", { id }); };
const lines = (k = "commission") => T.creator_ledger.filter((l) => l.kind === k);

fresh(); let s = await checkout(U, { discounts: [{ promotion_code: "promo_maya" }], customer_details: { email: "fan@example.com" } });
let at = T.creator_attributions[0];
ck("checkout: a creator's promotion code records who brought the member", s === 200 && T.creator_attributions.length === 1 && at.creator_id === "cr_maya" && at.source === "promo_code" && at.stripe_customer === "cus_1" && !at.self_referral, T.creator_attributions);
ck("checkout: Pro is still turned on", T.profiles[0].pro === true && T.profiles[0].stripe_customer === "cus_1", T.profiles[0]);
T.creators.push({ id: "cr_other", code: "OTHER1", status: "active", stripe_promotion_code: "promo_other" });
await checkout(U, { discounts: [{ promotion_code: "promo_other" }] });
ck("checkout: first touch is locked; a later code changes nothing", T.creator_attributions.length === 1 && T.creator_attributions[0].creator_id === "cr_maya", T.creator_attributions);

fresh(); await checkout(V + "__maya10", {}, "cus_2");
ck("checkout: the code from the link (?code=) is enough", T.creator_attributions[0]?.creator_id === "cr_maya" && T.creator_attributions[0]?.source === "link_code" && T.creator_attributions[0]?.stripe_customer === "cus_2", T.creator_attributions);
fresh(); await checkout(V, { metadata: { creator_code: "maya10" } }, "cus_2");
ck("checkout: a creator code in the checkout's metadata works too", T.creator_attributions[0]?.source === "checkout_metadata", T.creator_attributions);
fresh(); subs.sub_1.discounts = [{ promotion_code: "promo_maya" }]; await checkout(V + "__OTHER1", {}, "cus_2");
ck("checkout: the promotion code used beats the link code", T.creator_attributions[0]?.creator_id === "cr_maya" && T.creator_attributions[0]?.source === "promo_code", T.creator_attributions);
fresh(); await checkout(V + "__NAP10", { discounts: [{ promotion_code: "promo_gone" }] }, "cus_2");
ck("checkout: paused and forfeited creators take no new members", T.creator_attributions.length === 0, T.creator_attributions);
fresh(); await checkout(V + "__NOBODY", {}, "cus_2");
ck("checkout: an unknown code records nothing and Pro still turns on", T.creator_attributions.length === 0 && T.profiles[1].pro === true);
fresh(); await checkout(CR, { discounts: [{ promotion_code: "promo_maya" }] }, "cus_cr");
ck("checkout: a creator's own purchase is marked", T.creator_attributions[0]?.self_referral === true, T.creator_attributions);
s = await invoice("in_self", "cus_cr", 400, 0);
ck("invoice: nothing on a creator's own purchase", s === 200 && lines().length === 0, T.creator_ledger);
fresh(); await checkout(W, { discounts: [{ promotion_code: "promo_maya" }], customer_details: { email: "PAY@maya.tv" } }, "cus_3");
ck("checkout: paying with the creator's email counts as their own purchase", T.creator_attributions[0]?.self_referral === true, T.creator_attributions);
fresh(); failTable = "creators"; s = await checkout(U, { discounts: [{ promotion_code: "promo_maya" }] });
ck("checkout: if the creator tables fail, Pro still turns on and Stripe isn't asked to retry", s === 200 && T.profiles[0].pro === true && T.creator_attributions.length === 0);
fresh(); env.CREATOR_LEDGER = "off"; await checkout(U, { discounts: [{ promotion_code: "promo_maya" }] }); s = await invoice("in_off", "cus_1", 400);
ck("switch: CREATOR_LEDGER=off records nothing at all", s === 200 && T.creator_attributions.length === 0 && T.creator_ledger.length === 0);

// invoices
fresh(); await checkout(U, { discounts: [{ promotion_code: "promo_maya" }] });
s = await invoice("in_trial", "cus_1", 0);
ck("invoice: the free trial's $0 invoice earns nothing", s === 200 && lines().length === 0);
s = await invoice("in_1", "cus_1", 320, 0);
let L = lines()[0];
ck("invoice: the first payment (20% off) earns 30%, waiting out the hold", s === 200 && L && L.commission_cents === 96 && L.rate_pct === 30 && L.basis === "gross" && L.status === "open" && L.subscriber_id === U && L.stripe_charge === "ch_in_1" && Date.parse(L.hold_until) - Date.parse(L.paid_at) === 30 * 864e5, L);
await invoice("in_1", "cus_1", 320, 0);
ck("invoice: the same invoice twice is one line", lines().length === 1);
await post("invoice.payment_succeeded", { id: "in_1" });
ck("invoice: invoice.payment_succeeded for the same invoice is still one line", lines().length === 1);
s = await invoice("in_x", "cus_stranger", 400);
ck("invoice: a member nobody referred earns nothing", s === 200 && lines().length === 1);
T.creator_settings[0].commission_basis = "net"; await invoice("in_2", "cus_1", 400, 0); L = lines().find((l) => l.stripe_invoice === "in_2");
ck("invoice: with the flag on 'net', commission is on what's left after Stripe's fee", L.basis === "net" && L.fee_cents === 56 && L.basis_cents === 344 && L.commission_cents === 103, L);
invs.in_3 = null; await invoice("in_3", "cus_1", 400, 0, { charge: "ch_plain" }); L = lines().find((l) => l.stripe_invoice === "in_3");
ck("invoice: net with no fee known is recorded but left for a look (never paid blind)", L && L.commission_cents === null && /fee/.test(L.note), L);
T.creator_settings[0].commission_basis = "gross";
T.creators[0].status = "paused"; await invoice("in_4", "cus_1", 400);
ck("invoice: a paused creator still earns on members they already brought", lines().some((l) => l.stripe_invoice === "in_4"));
T.creators[0].status = "forfeited"; await invoice("in_5", "cus_1", 400);
ck("invoice: a forfeited creator earns nothing more", !lines().some((l) => l.stripe_invoice === "in_5"));

// tiers: count members whose payment already cleared the hold
fresh(); await checkout(U, { discounts: [{ promotion_code: "promo_maya" }] });
const seed = (n, days, status = "open") => { for (let i = 0; i < n; i++) T.creator_ledger.push({ id: nextId++, dedupe_key: "seed" + nextId, kind: "commission", creator_id: "cr_maya", subscriber_id: "m" + i + ":" + days, status, hold_until: new Date(Date.now() - (days - 30) * 864e5).toISOString() }); };
seed(49, 31); await invoice("in_t1", "cus_1", 400);
ck("tier: 49 cleared members still earns 30%", lines().find((l) => l.stripe_invoice === "in_t1").rate_pct === 30);
seed(40, 10); await invoice("in_t2", "cus_1", 400);
ck("tier: members still inside the hold don't count yet", lines().find((l) => l.stripe_invoice === "in_t2").rate_pct === 30);
seed(1, 45, "paid"); await invoice("in_t3", "cus_1", 400);
ck("tier: the 50th cleared member lifts new payments to 35%", lines().find((l) => l.stripe_invoice === "in_t3").commission_cents === 140);
seed(5, 40, "void"); seed(5, 40, "forfeited"); await invoice("in_t4", "cus_1", 400);
ck("tier: refunded or forfeited payments don't count", lines().find((l) => l.stripe_invoice === "in_t4").rate_pct === 35);
seed(200, 60); await invoice("in_t5", "cus_1", 3500);
ck("tier: 250 cleared members earn 40% ($14 on a $35 year)", lines().find((l) => l.stripe_invoice === "in_t5").commission_cents === 1400);

// refunds and disputes
fresh(); await checkout(U, { discounts: [{ promotion_code: "promo_maya" }] }); await invoice("in_r", "cus_1", 400, 3);
charges.ch_in_r.amount_refunded = 100; s = await post("charge.refunded", { id: "ch_in_r", amount_refunded: 100 });
L = lines()[0];
ck("refund: a refund inside the hold cancels the commission", s === 200 && L.status === "void" && L.void_reason === "refunded", L);
await invoice("in_p", "cus_1", 400, 40); L = lines().find((l) => l.stripe_invoice === "in_p"); L.status = "paid"; L.payout_id = 1;
charges.ch_in_p.amount_refunded = 200; await post("charge.refunded", { id: "ch_in_p", amount_refunded: 200 });
let R = lines("reversal");
ck("refund: half refunded after payout takes back half from the next balance", R.length === 1 && R[0].commission_cents === -60 && R[0].reverses === L.id && R[0].status === "open" && Date.parse(R[0].hold_until) <= Date.now(), R);
await post("charge.refunded", { id: "ch_in_p", amount_refunded: 200 });
ck("refund: the same refund message twice takes back once", lines("reversal").length === 1);
charges.ch_in_p.amount_refunded = 400; await post("charge.refunded", { id: "ch_in_p", amount_refunded: 400 });
R = lines("reversal");
ck("refund: the rest refunded later takes back only the rest", R.length === 2 && R.reduce((t, x) => t + x.commission_cents, 0) === -120, R);
await post("charge.dispute.created", { id: "dp_1", charge: "ch_in_p" });
ck("dispute: after a full refund there's nothing more to take", lines("reversal").length === 2);
await invoice("in_d", "cus_1", 400, 5); s = await post("charge.dispute.created", { id: "dp_2", charge: "ch_in_d" });
ck("dispute: a dispute inside the hold cancels the commission", s === 200 && lines().find((l) => l.stripe_invoice === "in_d").status === "void" && lines().find((l) => l.stripe_invoice === "in_d").void_reason === "disputed");
charges.ch_zzz = { id: "ch_zzz", amount: 400, amount_refunded: 400, invoice: "in_zzz" }; s = await post("charge.refunded", { id: "ch_zzz", amount_refunded: 400 });
ck("refund: a payment with no creator changes nothing", s === 200 && T.creator_ledger.length === 5);
charges.ch_old = { id: "ch_old", amount: 400, amount_refunded: 400, invoice: "in_p2" }; await invoice("in_p2", "cus_1", 400, 2); lines().find((l) => l.stripe_invoice === "in_p2").stripe_charge = null;
await post("charge.refunded", { id: "ch_old", amount_refunded: 400 });
ck("refund: found by invoice when the charge id wasn't known", lines().find((l) => l.stripe_invoice === "in_p2").status === "void");

// ordering: the invoice can arrive before the checkout message
fresh(); T.profiles[0].stripe_customer = "cus_1";
s = await invoice("in_early", "cus_1", 320, 0, { discounts: [{ promotion_code: "promo_maya" }] });
ck("order: invoice with a creator's code for a known member attributes and records it", s === 200 && T.creator_attributions[0]?.source === "invoice_promo" && lines().length === 1, { a: T.creator_attributions, l: T.creator_ledger });
fresh(); s = await invoice("in_early2", "cus_new", 320, 0, { discounts: [{ promotion_code: "promo_maya" }] });
ck("order: a creator's code from an account we haven't linked yet asks Stripe to retry", s === 500 && lines().length === 0);
s = await invoice("in_early3", "cus_new", 320, 0, { discounts: [{ promotion_code: "promo_unknown" }] });
ck("order: a promotion code that isn't a creator's never makes Stripe retry", s === 200);
fresh(); await checkout(U, { discounts: [{ promotion_code: "promo_maya" }] }); failTable = "creator_ledger"; s = await invoice("in_fail", "cus_1", 400);
ck("invoice: if the ledger can't be written, Stripe is asked to retry", s === 500);

fs.rmSync(dir, { recursive: true, force: true });
console.log(bad ? `${bad} FAILED` : "all creator checks passed");
process.exitCode = bad ? 1 : 0;
