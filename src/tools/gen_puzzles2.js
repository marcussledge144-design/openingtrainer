const {Chess}=require('chess.js');const Engine=require('./sf');const fs=require('fs');
const sw=require('./sweep.json'); // [eco,name,moves,eval]
(async()=>{
 const e=Engine('single');await e.init();
 const cand=sw.filter(r=>/Trap|Fried Liver|Blackburne|Legal|Fishing Pole|Halloween/i.test(r[1])||Math.abs(r[3])>=150);
 console.log('candidate lines',cand.length);
 const seen=new Set(),out=[];let n=0;
 for(const r of cand){
  const toks=r[2].split(' ');
  for(let k=Math.max(2,toks.length-4);k<toks.length;k++){
    const c=new Chess();for(let i=0;i<k;i++)c.move(toks[i]);
    const fen=c.fen(),key=fen.split(' ').slice(0,4).join(' ');
    if(seen.has(key))continue;seen.add(key);
    if(c.game_over())continue;
    n++;
    const a=await e.analyse(fen,12,3);
    if(!a.length)continue;
    const best=a[0],second=a[1]?a[1].cp:-9999;
    const gain=best.cp;
    if(gain>=130 && (best.cp-second>=90)){
      const mv=c.move({from:best.move.slice(0,2),to:best.move.slice(2,4),promotion:best.move[4]});
      c.undo();
      const alts=a.filter(x=>x.cp>=best.cp-40).map(x=>{const m=c.move({from:x.move.slice(0,2),to:x.move.slice(2,4),promotion:x.move[4]});c.undo();return m.san});
      out.push({fen,turn:c.turn(),best:mv.san,alts,cp:Math.min(best.cp,9999),name:r[1],line:toks.slice(0,k).join(' ')});
    }
  }
  if(n%100===0){fs.writeFileSync('puzzles_raw2.json',JSON.stringify(out));console.log(n,'positions',out.length,'puzzles')}
 }
 fs.writeFileSync('puzzles_raw2.json',JSON.stringify(out));console.log('done',n,'positions',out.length,'puzzles');
 e.quit();process.exit(0);
})();
