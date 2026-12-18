// Builds a branded puzzle pack: the best moments of one player, from their own games.
// Usage: node gen_pack.js games.json out.json  (games: [{moves:"SAN ...", side:"w"|"b", label:"..."}])
const {Chess}=require('chess.js');const E=require('./sf.js');const fs=require('fs');
(async()=>{const games=JSON.parse(fs.readFileSync(process.argv[2]));const e=E();await e.init();const out=[];
 const score=x=>x.mate!=null?(x.mate>0?10000-x.mate*10:-10000-x.mate*10):x.cp;
 for(const G of games){const g=new Chess();const toks=G.moves.split(/\s+/).filter(Boolean);
  for(let i=0;i<toks.length;i++){const fen=g.fen();const mover=g.turn();
   if(mover===G.side&&i>0){const a=await e.analyse(fen,14,2);
    const t=new Chess(fen);const played=t.move(toks[i]);const best=a[0];
    if(played&&best.move===played.from+played.to+(played.promotion||'')){
     const s1=score(best),s2=a[1]?score(a[1]):-10000;
     if(s1>=150&&s1-s2>=200){const prev=new Chess();toks.slice(0,i-1).forEach(m=>prev.move(m));const pfen=prev.fen();const pm=prev.move(toks[i-1]);
      out.push([pfen,pm.from+pm.to+(pm.promotion||'')+' '+best.move,1200+Math.min(800,Math.round((s1-s2)/10)),(G.id||'g')+'_'+i,G.label])}}}
   g.move(toks[i])}}
 e.quit();fs.writeFileSync(process.argv[3],JSON.stringify(out));console.log('puzzles',out.length);process.exit(0)})();
