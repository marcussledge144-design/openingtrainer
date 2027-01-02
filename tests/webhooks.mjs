// Payment handlers (stripe-webhook, revenuecat-webhook) against a fake Stripe and a fake database: nothing real is called.
// Run: node tests/webhooks.mjs      (Node 23.2 or newer; writes two temporary files to the system temp folder)
import fs from "node:fs"; import {stripTypeScriptTypes} from "node:module"; import path from "node:path"; import {pathToFileURL} from "node:url"; import os from "node:os";
const dir=fs.mkdtempSync(path.join(os.tmpdir(),"cs-hooks-")),root=path.resolve(import.meta.dirname,".."); let handler,rows,subs; const U="11111111-1111-1111-1111-111111111111";
globalThis.Deno={env:{get:()=>"x"},serve:h=>{handler=h}};
globalThis.__Stripe=class{static createFetchHttpClient(){} static createSubtleCryptoProvider(){} webhooks={constructEventAsync:async b=>JSON.parse(b)};
  subscriptions={retrieve:async id=>{if(!subs[id])throw Object.assign(new Error("x"),{code:"resource_missing"});return subs[id]},update:async(id,x)=>{if(noRecord)throw new Error("down");Object.assign(subs[id].metadata,x.metadata)}};
  customers={retrieve:async()=>cust}};
const realFetch=globalThis.fetch;globalThis.fetch=async(u,o)=>{if(String(u)!=="https://api.resend.com/emails")return realFetch(u,o);if(mailDown)return new Response("mail down",{status:mailDown});const b=JSON.parse(o.body);sent.push({...b,to:b.to[0],once:o.headers["Idempotency-Key"],auth:o.headers.Authorization});return new Response('{"id":"x"}')}; let sent=[],cust={email:"m@example.com",address:{country:"US",state:"WA"}},mailDown=0,noRecord=false;
// profiles live in `rows`; the creator tables are empty here (tests/creators.mjs covers them)
globalThis.__db=()=>({rpc:async()=>({data:0,error:null}),from:t=>{const T=()=>t==="profiles"?rows:[];let up=null,f=[];const q={select:()=>q,update:x=>{up=x;return q},eq:(c,v)=>{f.push([c,v]);return q},is:(c,v)=>{f.push([c,v]);return q},upsert:async()=>({error:null}),maybeSingle:async()=>({data:T().find(r=>f.every(([c,v])=>r[c]===v))||null}),
  then:(ok)=>{T().filter(r=>f.every(([c,v])=>r[c]===v)).forEach(r=>Object.assign(r,up));ok({error:null})}};return q}});
fs.writeFileSync(path.join(dir,"creators.gen.mjs"),stripTypeScriptTypes(fs.readFileSync(path.join(root,"supabase/functions/_shared/creators.ts"),"utf8"),{mode:"transform"}));
async function load(n){let s=fs.readFileSync(path.join(root,"supabase/functions",n,"index.ts"),"utf8").replace(/^import Stripe.*$/m,"const Stripe=globalThis.__Stripe;").replace(/^import \{ createClient \}.*$/m,"const createClient=globalThis.__db;").replace(/"\.\.\/_shared\/creators\.ts"/,'"./creators.gen.mjs"');
  const p=path.join(dir,n+".gen.mjs");fs.writeFileSync(p,stripTypeScriptTypes(s,{mode:"transform"}));await import(pathToFileURL(p));return handler}
const post=(h,b)=>h(new Request("http://x",{method:"POST",headers:{authorization:"x","stripe-signature":"s"},body:JSON.stringify(b)}));
let bad=0;const ck=(n,ok,i)=>{console.log((ok?"PASS ":"FAIL ")+n,ok?"":JSON.stringify(i));if(!ok)bad++};
const sub=(st,iv="month")=>({id:"sub_1",status:st,customer:"cus_1",current_period_end:1800000000,items:{data:[{price:{recurring:{interval:iv}}}]}});
const st=await load("stripe-webhook"),co={type:"checkout.session.completed",data:{object:{client_reference_id:U,subscription:"sub_1"}}};
rows=[{id:U,pro:false,plan:null,pro_until:null,stripe_customer:null}];subs={sub_1:sub("trialing")};let r=await post(st,co);
ck("Stripe: a new member (no plan yet) gets Pro",r.status===200&&rows[0].pro&&rows[0].plan==="month"&&rows[0].stripe_customer==="cus_1"&&!!rows[0].pro_until,rows);
subs={sub_1:sub("active","year")};await post(st,{type:"customer.subscription.updated",data:{object:sub("active","year")}});ck("Stripe: switching to yearly is saved",rows[0].plan==="year"&&rows[0].pro,rows);
subs={sub_1:sub("canceled")};await post(st,{type:"customer.subscription.deleted",data:{object:sub("canceled")}});ck("Stripe: Pro turns off when the plan ends",rows[0].pro===false,rows);
subs={sub_1:sub("trialing")};await post(st,co);ck("Stripe: coming back turns Pro on again",rows[0].pro===true,rows);
r=await post(st,{type:"customer.subscription.updated",data:{object:{...sub("active"),id:"sub_9",customer:"cus_other"}}});ck("Stripe: an unknown customer changes nobody",r.status===200&&rows[0].stripe_customer==="cus_1",rows);
rows=[{id:U,pro:false,plan:null,pro_until:null,stripe_customer:null}];subs={sub_1:sub("trialing")};await post(st,{type:"checkout.session.completed",data:{object:{client_reference_id:U+"__MAYA10",subscription:"sub_1"}}});
ck("Stripe: an account id with a creator code after it still gets Pro",rows[0].pro===true&&rows[0].stripe_customer==="cus_1",rows);
rows=[{id:U,pro:false,plan:null,pro_until:null,stripe_customer:null}];await post(st,{type:"checkout.session.completed",data:{object:{client_reference_id:U+"junk",subscription:"sub_1"}}});
ck("Stripe: a mangled account id changes nobody",rows[0].pro===false,rows);
rows=[{id:U,pro:true,plan:"comp",pro_until:null,stripe_customer:null}];subs={sub_1:sub("trialing")};await post(st,co);subs={sub_1:sub("canceled")};await post(st,{type:"customer.subscription.deleted",data:{object:sub("canceled")}});
ck("Stripe: free Pro survives paying and canceling",rows[0].pro&&rows[0].plan==="comp"&&rows[0].pro_until===null&&rows[0].stripe_subscription==="sub_1",rows);
// trial reminder. The trial ends 3 days from now; "today" is pinned so the dates in the email can be checked word for word.
const realNow=Date.now,T0=Date.parse("2027-01-01T08:16:00Z"),E=Date.parse("2027-01-04T08:15:57Z")/1000;Date.now=()=>T0;
const tr=(x={},cents=400,iv="month")=>({...sub("trialing",iv),trial_start:E-7*86400,trial_end:E,cancel_at_period_end:false,cancel_at:null,canceled_at:null,discounts:[],metadata:{},items:{data:[{price:{unit_amount:cents,recurring:{interval:iv}}}]},...x});
const fire=async s=>{rows=[{id:U,pro:true,plan:"month",stripe_customer:"cus_1"}];subs={sub_1:s};sent=[];const r=await post(st,{type:"customer.subscription.trial_will_end",data:{object:s}});return {status:r.status,body:await r.text(),n:sent.length,m:sent[0]||{}}};
let q=await fire(tr());
ck("Reminder: monthly wording is exactly what Marcus approved",q.n===1&&q.m.to==="m@example.com"&&q.m.from==='"Marcus, ChessSplits" <marcus@chesssplits.com>'&&q.m.once==="trial-reminder-sub_1"&&/^Bearer ./.test(q.m.auth)&&q.m.subject==="Your ChessSplits trial ends on Monday, January 4"&&q.m.text===
`Hi,

Your free trial ends on Monday, January 4. Your card will then be charged $4, plus sales tax where it applies, and the same every month until you cancel.

Want to keep going? You don't need to do anything.

Not for you? Cancel by Sunday, January 3 and you won't be charged:

1. Open Manage plan: https://billing.stripe.com/p/login/6oU3cxezGgvx3N58Ai5ZC00
2. Sign in with this email address.
3. Choose Cancel plan.

You keep full access until the trial ends either way.

Any questions, just reply to this email.

Marcus, ChessSplits`,q);
q=await fire(subs.sub_1);ck("Reminder: a repeat of the same message sends nothing",q.n===0&&q.body.includes("already sent"),q);
q=await fire(tr({},3500,"year"));ck("Reminder: yearly wording",q.m.text?.includes("charged $35, plus sales tax where it applies, and the same once a year until you turn off renewal."),q);
q=await fire(tr({cancel_at_period_end:true}));ck("Reminder: not sent after canceling",q.n===0&&q.status===200,q);
q=await fire(tr({cancel_at:E,canceled_at:1}));ck("Reminder: not sent when an end date is set",q.n===0,q);
q=await fire(tr({trial_start:E-14*86400}));ck("Reminder: not sent for 14-day trials",q.n===0,q);
q=await fire(tr({status:"active"}));ck("Reminder: not sent once the trial is over",q.n===0,q);
q=await fire(tr({trial_end:T0/1000+3600}));ck("Reminder: not sent when it's too late to cancel by the day before",q.n===0,q);
q=await fire(tr({discounts:["di_1"]}));ck("Reminder: with a discount it doesn't claim the full price",q.m.text?.includes("$4 minus your discount"),q);
cust={email:"m@example.com",address:{country:"US",postal_code:"96815"}};q=await fire(tr());ck("Reminder: Hawaii gets its own, earlier dates",q.m.text?.includes("ends on Sunday, January 3")&&q.m.text.includes("Cancel by Saturday, January 2"),q);
cust={email:null};q=await fire(tr());ck("Reminder: no email address, no crash",q.n===0&&q.status===200,q);cust={email:"m@example.com"};
mailDown=503;q=await fire(tr());ck("Reminder: if mail is down, Stripe is told to try again and Pro stays on",q.status===500&&rows[0].pro===true&&!subs.sub_1.metadata.trial_reminder,q);
mailDown=403;q=await fire(tr());ck("Reminder: a rejected key shows up as an error, not as sent",q.status===500&&!subs.sub_1.metadata.trial_reminder,q);
mailDown=409;q=await fire(tr());ck("Reminder: Resend saying it already sent this one counts as done",q.status===200&&!!subs.sub_1.metadata.trial_reminder,q);mailDown=0;
noRecord=true;q=await fire(tr());ck("Reminder: sent but not recorded still counts as done, so it isn't sent twice",q.status===200&&q.n===1,q);noRecord=false;
Date.now=realNow;
const rc=await load("revenuecat-webhook"),ev=(type,ms)=>({event:{type,app_user_id:U,expiration_at_ms:Date.now()+ms,product_id:"pro_yearly",entitlement_ids:["chesssplits_pro"]}});
rows=[{id:U,pro:false,plan:null,pro_until:null,stripe_subscription:null}];await post(rc,ev("INITIAL_PURCHASE",1e9));ck("iPhone: buying turns Pro on",rows[0].pro&&rows[0].plan==="year",rows);
await post(rc,ev("EXPIRATION",-1000));ck("iPhone: Pro turns off when it expires",rows[0].pro===false,rows);
rows=[{id:U,pro:true,plan:"comp",pro_until:null,stripe_subscription:null}];await post(rc,ev("INITIAL_PURCHASE",1e9));await post(rc,ev("EXPIRATION",-1000));
ck("iPhone: free Pro survives buying and expiring",rows[0].pro&&rows[0].plan==="comp"&&rows[0].pro_until===null,rows);
// one Apple ID, two ChessSplits accounts: RevenueCat sends TRANSFER without a product or an end date
const V="22222222-2222-2222-2222-222222222222",far=new Date(Date.now()+1e9).toISOString(),old=new Date(Date.now()-1e6).toISOString(),mv={event:{type:"TRANSFER",transferred_from:[U],transferred_to:[V],store:"APP_STORE"}},P0={stripe_subscription:null};
rows=[{id:U,pro:true,plan:"year",pro_until:far,...P0},{id:V,pro:false,plan:null,pro_until:null,...P0}];r=await post(rc,mv);
ck("iPhone: a plan moved to another account moves Pro with it",r.status===200&&!rows[0].pro&&rows[1].pro&&rows[1].plan==="year"&&rows[1].pro_until===far,rows);
rows=[{id:U,pro:false,plan:"year",pro_until:old,...P0},{id:V,pro:true,plan:"month",pro_until:far,...P0}];await post(rc,mv);
ck("iPhone: a move that arrives after the new purchase doesn't turn Pro off",rows[1].pro&&rows[1].plan==="month"&&rows[1].pro_until===far&&!rows[0].pro,rows);
rows=[{id:U,pro:true,plan:"comp",pro_until:null,...P0},{id:V,pro:false,plan:null,pro_until:null,...P0}];await post(rc,mv);
ck("iPhone: free Pro never moves",rows[0].pro&&rows[0].plan==="comp"&&!rows[1].pro,rows);
rows=[{id:U,pro:true,plan:"month",pro_until:far,stripe_subscription:"sub_1"},{id:V,pro:false,plan:null,pro_until:null,...P0}];await post(rc,mv);
ck("iPhone: a web plan stays with its account",rows[0].pro&&!rows[1].pro,rows);
rows=[{id:U,pro:true,plan:"year",pro_until:far,...P0}];r=await post(rc,{event:{type:"TRANSFER",transferred_from:[U],transferred_to:["$RCAnonymousID:abc"]}});
ck("iPhone: a move to nobody we know changes nothing",r.status===200&&rows[0].pro,rows);
rows=[{id:U,pro:false,plan:"month",pro_until:old,stripe_subscription:"sub_old"}];await post(rc,ev("INITIAL_PURCHASE",1e9));await post(rc,ev("EXPIRATION",-1000));
ck("iPhone: an old web plan doesn't keep Pro on after the App Store plan ends",!rows[0].pro,rows);
rows=[{id:U,pro:true,plan:"month",pro_until:far,stripe_subscription:"sub_1"}];await post(rc,ev("INITIAL_PURCHASE",1e9));await post(rc,ev("EXPIRATION",-1000));
ck("iPhone: a running web plan keeps Pro on when the App Store one ends",rows[0].pro&&rows[0].stripe_subscription==="sub_1",rows);
fs.rmSync(dir,{recursive:true,force:true});process.exitCode=bad?1:0;
