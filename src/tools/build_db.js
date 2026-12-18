const fs=require('fs');const {Chess}=require('chess.js');
const rows=[];let bad=0;
for(const f of ['a','b','c','d','e']){
  const L=fs.readFileSync('co/'+f+'.tsv','utf8').trim().split('\n').slice(1);
  for(const ln of L){
    const [eco,name,pgn]=ln.split('\t');
    const toks=pgn.replace(/\d+\.(\.\.)?/g,' ').trim().split(/\s+/);
    const c=new Chess();let ok=true;
    for(const t of toks){if(!c.move(t)){ok=false;break}}
    if(!ok){bad++;console.log('bad',eco,name);continue}
    rows.push([eco,name,toks.join(' ')]);
  }
}
fs.writeFileSync('openings-db.json',JSON.stringify(rows));
console.log(rows.length,'rows',bad,'bad',fs.statSync('openings-db.json').size,'bytes');
const fam={};rows.forEach(r=>{const k=r[1].split(':')[0];fam[k]=(fam[k]||0)+1});
console.log(Object.keys(fam).length,'families');
console.log(Object.entries(fam).sort((a,b)=>b[1]-a[1]).slice(0,12).join(' | '));
