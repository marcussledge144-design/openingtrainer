const {Chess}=require('chess.js');const {BASICS}=require('./basics.js');const E=require('./sf.js');
(async()=>{const e=E();await e.init();
for(const ch of BASICS)for(const l of ch.lessons){if(l.kind!=='task')continue;
 const g=new Chess();if(!g.load(l.fen)){console.log('BAD FEN',l.id);continue}
 const moves=g.moves();const [best]=await e.analyse(l.fen,16,1);
 const bg=new Chess(l.fen);const bm=bg.move({from:best.move.slice(0,2),to:best.move.slice(2,4),promotion:best.move[4]||'q'});
 let info='';
 if(l.accept[0]==='*mate'){const mates=moves.filter(m=>{const x=new Chess(l.fen);x.move(m);return x.in_checkmate()});info='mates='+mates.join(',')}
 else if(l.accept[0]==='*legal'||l.accept[0]==='*best'){info='legal='+moves.join(',')}
 else{const ok=l.accept.filter(a=>moves.includes(a));info='accept legal: '+ok.join(',')+(ok.length!==l.accept.length?'  !! some not legal':'')}
 // eval of each accepted
 console.log(l.id.padEnd(10),'best',bm.san,(best.mate!=null?'mate '+best.mate:best.cp),'|',info);
 if(!['*mate','*legal','*best'].includes(l.accept[0])){for(const a of l.accept){if(!moves.includes(a))continue;const x=new Chess(l.fen);x.move(a);const [r]=await e.analyse(x.fen(),14,1);console.log('     ',a,'-> opp view',r.mate!=null?'mate '+r.mate:r.cp)}}
}
e.quit();process.exit(0)})();
