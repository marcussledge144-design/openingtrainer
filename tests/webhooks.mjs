// Payment handlers (stripe-webhook, revenuecat-webhook) against a fake Stripe and a fake database: nothing real is called.
// Run: node tests/webhooks.mjs      (Node 23.2 or newer; writes two temporary files to the system temp folder)
import fs from "node:fs"; import {stripTypeScriptTypes} from "node:module"; import path from "node:path"; import {pathToFileURL} from "node:url"; import os from "node:os";
const dir=fs.mkdtempSync(path.join(os.tmpdir(),"cs-hooks-")),root=path.resolve(import.meta.dirname,".."); let handler,rows,subs; const U="11111111-1111-1111-1111-111111111111";
globalThis.Deno={env:{get:()=>"x"},serve:h=>{handler=h}};
globalThis.__Stripe=class{static createFetchHttpClient(){} static createSubtleCryptoProvider(){} webhooks={constructEventAsync:async b=>JSON.parse(b)};
  subscriptions={retrieve:async id=>{if(!subs[id])throw Object.assign(new Error("x"),{code:"resource_missing"});return subs[id]}}};
globalThis.__db=()=>({from:()=>{let up=null,f=[];const q={select:()=>q,update:x=>{up=x;return q},eq:(c,v)=>{f.push([c,v]);return q},maybeSingle:async()=>({data:rows.find(r=>f.every(([c,v])=>r[c]===v))||null}),
  then:(ok)=>{rows.filter(r=>f.every(([c,v])=>r[c]===v)).forEach(r=>Object.assign(r,up));ok({error:null})}};return q}});
async function load(n){let s=fs.readFileSync(path.join(root,"supabase/functions",n,"index.ts"),"utf8").replace(/^import Stripe.*$/m,"const Stripe=globalThis.__Stripe;").replace(/^import \{ createClient \}.*$/m,"const createClient=globalThis.__db;");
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
rows=[{id:U,pro:true,plan:"comp",pro_until:null,stripe_customer:null}];subs={sub_1:sub("trialing")};await post(st,co);subs={sub_1:sub("canceled")};await post(st,{type:"customer.subscription.deleted",data:{object:sub("canceled")}});
ck("Stripe: free Pro survives paying and canceling",rows[0].pro&&rows[0].plan==="comp"&&rows[0].pro_until===null&&rows[0].stripe_subscription==="sub_1",rows);
const rc=await load("revenuecat-webhook"),ev=(type,ms)=>({event:{type,app_user_id:U,expiration_at_ms:Date.now()+ms,product_id:"pro_yearly",entitlement_ids:["chesssplits_pro"]}});
rows=[{id:U,pro:false,plan:null,pro_until:null,stripe_subscription:null}];await post(rc,ev("INITIAL_PURCHASE",1e9));ck("iPhone: buying turns Pro on",rows[0].pro&&rows[0].plan==="year",rows);
await post(rc,ev("EXPIRATION",-1000));ck("iPhone: Pro turns off when it expires",rows[0].pro===false,rows);
rows=[{id:U,pro:true,plan:"comp",pro_until:null,stripe_subscription:null}];await post(rc,ev("INITIAL_PURCHASE",1e9));await post(rc,ev("EXPIRATION",-1000));
ck("iPhone: free Pro survives buying and expiring",rows[0].pro&&rows[0].plan==="comp"&&rows[0].pro_until===null,rows);
fs.rmSync(dir,{recursive:true,force:true});process.exitCode=bad?1:0;
