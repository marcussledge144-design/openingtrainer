const fs=require('fs');const G=require('./famous_src.js');
const fam=JSON.parse(fs.readFileSync('fam_check.json','utf8'));
const meta={};G.forEach(g=>meta[g.id]=g);
const daily=[];
for(const r of fam){
  if(!r.ok)continue;
  const g=meta[r.game];
  const top=r.top.map(s=>{const m=s.match(/^(\S+) (-?\d+)$/);return {san:m[1],cp:+m[2]}});
  const bestcp=top[0].cp;
  const accept=top.filter(x=>x.cp>=bestcp-40&&x.cp>0).map(x=>x.san);
  if(!accept.some(a=>a.replace(/[+#]/g,'')===r.san.replace(/[+#]/g,'')))accept.unshift(r.san);
  daily.push({id:g.id+'-'+r.ply,fen:r.fen,turn:r.turn,best:r.san,accept,cp:Math.min(bestcp,9999),title:g.title,players:g.players,year:g.year,place:g.place,why:r.note});
}
// traps
const raw=[];['puzzles_raw.json','puzzles_raw2.json'].forEach(f=>{try{raw.push(...JSON.parse(fs.readFileSync(f,'utf8')))}catch(e){}});
const seen=new Set(),traps=[];
for(const p of raw){
  const key=p.fen.split(' ').slice(0,4).join(' ');if(seen.has(key))continue;seen.add(key);
  if(p.cp<200||!(/[x+#]/.test(p.best)||p.cp>=300))continue;
  traps.push({id:'t'+traps.length,fen:p.fen,turn:p.turn,best:p.best,accept:p.alts,cp:p.cp,name:p.name});
}
fs.writeFileSync('puzzles.js','var PUZ_DAILY='+JSON.stringify(daily)+';\nvar PUZ_TRAPS='+JSON.stringify(traps)+';\n');
console.log('daily',daily.length,'traps',traps.length);
