const {Chess}=require('chess.js');const Engine=require('./sf');const O=require('./openings.js');const fs=require('fs');
(async()=>{
 const e=Engine('single');await e.init();
 const out=[];
 for(const o of O.filter(x=>['trompowsky','budapest'].includes(x.id)))for(let li=0;li<o.lines.length;li++){
  const l=o.lines[li];const c=new Chess();const toks=l.m.split(/\s+/);const plies=[];
  for(let i=0;i<toks.length;i++){
   const fen=c.fen();const mover=c.turn();
   const best=(await e.analyse(fen,13,1))[0];
   const mv=c.move(toks[i]);
   const after=(await e.analyse(c.fen(),13,1))[0];
   const played=-after.cp, bestcp=best.cp;
   plies.push({ply:i+1,san:toks[i],mover,best:bestcp,played,loss:bestcp-played,engine:best.move,uci:mv.from+mv.to});
  }
  const last=plies[plies.length-1];
  const worst=plies.reduce((a,b)=>b.loss>a.loss?b:a);
  // eval from white's view at end
  const endW=(toks.length%2===0)?-last.played*-1:0;
  out.push({id:o.id,line:l.n,side:o.side,plies,worst:{ply:worst.ply,san:worst.san,loss:worst.loss},end:last.mover==='w'?last.played:-last.played});
  console.log(o.id,'|',l.n,'| worst',worst.san,'@',worst.ply,'loss',worst.loss,'| end(white view)',out[out.length-1].end);
  fs.writeFileSync('engine_check.json',JSON.stringify(out));
 }
 e.quit();process.exit(0);
})();
