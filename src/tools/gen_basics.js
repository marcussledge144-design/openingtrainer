// Generates many verified practice positions for the Start here lessons.
const {Chess}=require('chess.js');const E=require('./sf.js');
const F='abcdefgh';
function rnd(n){return Math.floor(Math.random()*n)}
function sq(f,r){return F[f]+r}
function mirrorFen(fen){ // a<->h mirror, castling dropped, ep mirrored
  const p=fen.split(' ');const rows=p[0].split('/').map(r=>{let s='';for(const c of r)s+=/\d/.test(c)?'.'.repeat(+c):c;return s.split('').reverse().join('').replace(/\.+/g,m=>m.length)});
  let ep=p[3];if(ep!=='-')ep=F[7-F.indexOf(ep[0])]+ep[1];
  return [rows.join('/'),p[1],'-',ep,p[4],p[5]].join(' ')}
function build(pieces,turn='w'){ // pieces: {sq:'K'...}
  const b=[...Array(8)].map(()=>Array(8).fill('.'));
  for(const s in pieces){b[8-+s[1]][F.indexOf(s[0])]=pieces[s]}
  return b.map(r=>r.join('').replace(/\.+/g,m=>m.length)).join('/')+' '+turn+' - - 0 1'}
function ok(fen){const g=new Chess();if(!g.load(fen))return null;
  // opponent not in check (side not to move can't be in check)
  const p=fen.split(' ');const t=p[1]==='w'?'b':'w';const g2=new Chess();if(!g2.load([p[0],t,'-','-','0','1'].join(' ')))return null;if(g2.in_check())return null;
  if(g.game_over())return null;return g}
function kingsApart(a,b){return Math.max(Math.abs(F.indexOf(a[0])-F.indexOf(b[0])),Math.abs(a[1]-b[1]))>1}
function freeSquares(used){let s;do{s=sq(rnd(8),1+rnd(8))}while(used.includes(s));return s}
const out={};
// ---------- star rounds: random walks ----------
function lone(type,from){const f=F.indexOf(from[0]),r=+from[1],o=[];
  const add=(ff,rr)=>{if(ff>=0&&ff<8&&rr>=1&&rr<=8)o.push(sq(ff,rr))};
  const slide=d=>d.forEach(v=>{let ff=f+v[0],rr=r+v[1];while(ff>=0&&ff<8&&rr>=1&&rr<=8){o.push(sq(ff,rr));ff+=v[0];rr+=v[1]}});
  const S=[[1,0],[-1,0],[0,1],[0,-1]],D=[[1,1],[1,-1],[-1,1],[-1,-1]];
  if(type==='r')slide(S);else if(type==='b')slide(D);else if(type==='q')slide(S.concat(D));
  else if(type==='k')S.concat(D).forEach(v=>add(f+v[0],r+v[1]));
  else if(type==='n')[[1,2],[2,1],[-1,2],[-2,1],[1,-2],[2,-1],[-1,-2],[-2,-1]].forEach(v=>add(f+v[0],r+v[1]));
  return o}
function starRounds(type,starts,n,len){const rounds=[];let guard=0;
  while(rounds.length<n&&guard++<500){const from=starts[rounds.length%starts.length];let cur=from;const stars=[];
    for(let i=0;i<len;i++){const t=lone(type,cur).filter(s=>s!==from&&!stars.includes(s));if(!t.length)break;cur=t[rnd(t.length)];stars.push(cur)}
    if(stars.length===len)rounds.push({from,stars})}
  return rounds}
out.rook=starRounds('r',['a1','h1','d4'],5,4);
out.bishop=starRounds('b',['c1','f1','d4'],5,4);
out.queen=starRounds('q',['d1','a8','e4'],5,5);
out.king=starRounds('k',['e1','d4','h8'],5,4);
out.knight=starRounds('n',['b1','g1','e4'],5,4);
out.pawn=['a2','c2','e2','g2','h2'].map(f=>({from:f,stars:[f[0]+'4',f[0]+'6',f[0]+'8']}));
// ---------- simple tasks ----------
function variants(fens){const s=new Set();fens.forEach(f=>{s.add(f);const m=mirrorFen(f);if(ok(m))s.add(m)});return [...s]}
out.promote=[];for(const f of 'abcdefgh'){const bk=f<'e'?'g8':'b8';const fen=build({[f+'7']:'P',e1:'K',[bk]:'k'});if(ok(fen))out.promote.push({fen,accept:[f+'8=Q']})}
out.enpassant=[];for(let f=0;f<7;f++){const ws=sq(f+1,5),bs=sq(f,5);const fen=build({[ws]:'P',[bs]:'p',e1:'K',e8:'k'}).replace(' - - ',' - '+sq(f,6)+' ');const g=ok(fen);if(g&&g.moves().includes(F[f+1]+'x'+sq(f,6)))out.enpassant.push({fen,accept:[F[f+1]+'x'+sq(f,6)]})}
out.castle=[
 {fen:'r1bqk1nr/pppp1ppp/2n5/2b1p3/2B1P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 4 4',accept:['O-O']},
 {fen:'rnbqkb1r/pp2pppp/3p1n2/8/3NP3/2N5/PPP2PPP/R1BQKB1R w KQkq - 2 5',accept:null},
 {fen:'r1bqk2r/pppp1ppp/2n2n2/2b1p3/2B1P3/3P1N2/PPP2PPP/RNBQK2R w KQkq - 1 5',accept:['O-O']},
 {fen:'rn1qkbnr/ppp1pppp/8/3p1b2/3P1B2/2N5/PPPQPPPP/R3KBNR w KQkq - 4 4',accept:['O-O-O']},
 {fen:'r1bqkb1r/pppp1ppp/2n2n2/4p3/2B1P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 4 4',accept:['O-O']},
 {fen:'rnbqk2r/ppp1bppp/4pn2/3p4/2PP1B2/2N1P3/PP3PPP/R2QKBNR w KQkq - 1 5',accept:null}
].filter(x=>x.accept&&ok(x.fen));
// check escapes: random single-piece checks
out.check=[];let guard=0;
while(out.check.length<8&&guard++<5000){const wk=sq(rnd(8),1+rnd(3)),used=[wk];let bk=freeSquares(used);if(!kingsApart(wk,bk))continue;used.push(bk);
  const at=['q','r','b','n'][rnd(4)],as=freeSquares(used);const pcs={[wk]:'K',[bk]:'k',[as]:at};
  if(rnd(2)){const ws=freeSquares(used.concat(as));pcs[ws]=['R','B','N'][rnd(3)]}
  const fen=build(pcs);const g=new Chess();if(!g.load(fen)||!g.in_check()||g.game_over())continue;
  const p=fen.split(' ');const g2=new Chess();if(!g2.load([p[0],'b','-','-','0','1'].join(' '))||g2.in_check())continue;
  out.check.push({fen,accept:['*legal']})}
// mate in 1: random K+Q or K+R(+R) vs K, require mate exists and black not stalemated before
function mateGen(n,mk){const res=[];let gd=0;while(res.length<n&&gd++<200000){const pcs=mk();if(!pcs)continue;const fen=build(pcs);const g=ok(fen);if(!g)continue;
  const mates=g.moves().filter(m=>{const x=new Chess(fen);x.move(m);return x.in_checkmate()});if(mates.length<1||mates.length>2)continue;
  if(res.some(r=>r.fen===fen))continue;res.push({fen,accept:['*mate']})}return res}
out.m_queen=mateGen(8,()=>{const bk=sq(rnd(8),8);const wk=sq(F.indexOf(bk[0])+(rnd(3)-1),6);if(!/^[a-h]6$/.test(wk))return null;const q=freeSquares([bk,wk]);return {[bk]:'k',[wk]:'K',[q]:'Q'}});
out.m_rooks=mateGen(8,()=>{const bk=sq(rnd(8),8);const r1=sq(rnd(8),7),r2=freeSquares([bk,r1].concat(['a7','b7','c7','d7','e7','f7','g7','h7']));const wk=sq(rnd(8),1);if([bk,r1,r2].includes(wk))return null;return {[bk]:'k',[r1]:'R',[r2]:'R',[wk]:'K'}});
out.m_back=[];['6k1/5ppp/8/8/8/8/5PPP/4R1K1 w - - 0 1','5k2/4ppp1/8/8/8/8/5PPP/R5K1 w - - 0 1','7k/6pp/8/8/8/8/5PPP/3Q2K1 w - - 0 1','2k5/ppp5/8/8/8/8/5PPP/4R1K1 w - - 0 1','1k6/ppp5/8/8/8/8/5PPP/3R2K1 w - - 0 1'].forEach(f=>variants([f]).forEach(v=>{const g=ok(v);if(g&&g.moves().some(m=>{const x=new Chess(v);x.move(m);return x.in_checkmate()}))out.m_back.push({fen:v,accept:['*mate']})}));
out.m_smother=[];['6rk/6pp/8/6N1/8/8/8/6K1 w - - 0 1','5rk1/5ppp/8/8/8/8/8/6K1 w - - 0 1'].slice(0,1).forEach(f=>variants([f]).forEach(v=>{if(ok(v))out.m_smother.push({fen:v,accept:['*mate']})}));
out.m_smother.push(...variants(['5r1k/6pp/8/4N3/8/8/8/6K1 w - - 0 1']).filter(ok).map(fen=>({fen,accept:['*mate']})).filter(x=>{const g=new Chess(x.fen);return g.moves().some(m=>{const y=new Chess(x.fen);y.move(m);return y.in_checkmate()})}));
module.exports={out,build,ok,freeSquares,kingsApart,rnd,sq,F,variants};
if(require.main===module){(async()=>{
  const e=E();await e.init();
  async function best(fen,d=12){const [b]=await e.analyse(fen,d,1);const g=new Chess(fen);const m=g.move({from:b.move.slice(0,2),to:b.move.slice(2,4),promotion:b.move[4]||'q'});return {san:m&&m.san,cp:b.mate!=null?(b.mate>0?10000:-10000):b.cp}}
  // hanging pieces: random, verified capture is best and wins >= 250
  out.free=[];let g0=0;
  while(out.free.length<10&&g0++<3000){const wk=sq(rnd(8),1+rnd(2)),bk=sq(rnd(8),7+rnd(2));if(!kingsApart(wk,bk))continue;const used=[wk,bk];
    const W=['R','B','N','Q'][rnd(4)],ws=freeSquares(used);used.push(ws);const B=['q','r','b','n'][rnd(4)],bs=freeSquares(used);used.push(bs);
    const pcs={[wk]:'K',[bk]:'k',[ws]:W,[bs]:B,[sq(rnd(8),2)]:'P'};const fen=build(pcs);const g=ok(fen);if(!g)continue;
    const caps=g.moves({verbose:true}).filter(m=>m.to===bs);if(caps.length!==1)continue;
    const b=await best(fen);if(b.san!==caps[0].san||b.cp<250)continue;out.free.push({fen,accept:[caps[0].san]})}
  // forks: knight check + attack on Q or R, verified
  out.fork=[];g0=0;
  while(out.fork.length<8&&g0++<20000){const bk=sq(rnd(8),5+rnd(4)),wk=sq(rnd(8),1);const used=[bk,wk];const bq=freeSquares(used);used.push(bq);const tq=['q','r'][rnd(2)];
    const ns=freeSquares(used);const pcs={[bk]:'k',[wk]:'K',[bq]:tq,[ns]:'N',[sq(rnd(8),2)]:'P'};const fen=build(pcs);const g=ok(fen);if(!g)continue;
    const forks=g.moves({verbose:true}).filter(m=>m.piece==='n'&&m.san.includes('+')&&lone('n',m.to).includes(bq));if(forks.length!==1)continue;
    const b=await best(fen);if(b.san!==forks[0].san||b.cp<300)continue;out.fork.push({fen,accept:[forks[0].san]})}
  // skewers: rook/bishop/queen check with piece behind, verified
  out.skewer=[];g0=0;
  while(out.skewer.length<8&&g0++<20000){const bk=sq(1+rnd(6),2+rnd(5)),wk=sq(rnd(8),1);if(!kingsApart(bk,wk))continue;const used=[bk,wk];const W=['R','B','Q'][rnd(3)];const ws=freeSquares(used);used.push(ws);const bq=freeSquares(used);
    const pcs={[bk]:'k',[wk]:'K',[ws]:W,[bq]:'q'};const fen=build(pcs);const g=ok(fen);if(!g)continue;
    const b=await best(fen,14);if(b.cp<300||!b.san||!b.san.includes('+'))continue;
    const x=new Chess(fen);x.move(b.san);const mv=x.moves({verbose:true});if(mv.some(m=>m.captured))continue; // king can't just take
    out.skewer.push({fen,accept:[b.san]})}
  // develop: after various openings, accept minor-piece developing moves within 60cp of best
  const devs=['rnbqkbnr/pppp1ppp/8/4p3/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2','rnbqkbnr/ppp1pppp/8/3p4/3P4/8/PPP1PPPP/RNBQKBNR w KQkq - 0 2','rnbqkbnr/pp1ppppp/8/2p5/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2','rnbqkbnr/pppp1ppp/4p3/8/3PP3/8/PPP2PPP/RNBQKBNR b KQkq - 0 2'.replace(' b ',' w '),'r1bqkbnr/pppp1ppp/2n5/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R w KQkq - 2 3','rnbqkb1r/pppppppp/5n2/8/3P4/8/PPP1PPPP/RNBQKBNR w KQkq - 1 2','rnbqkbnr/pp1ppppp/2p5/8/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2'];
  out.develop=[];for(const fen of devs){const g=ok(fen);if(!g)continue;const [top]=await e.analyse(fen,13,1);const acc=[];
    for(const m of g.moves({verbose:true})){if(!['n','b'].includes(m.piece)||m.from[1]!=='1')continue;const x=new Chess(fen);x.move(m.san);const [r]=await e.analyse(x.fen(),12,1);const loss=top.cp-(-r.cp);if(loss<=60)acc.push(m.san)}
    if(acc.length)out.develop.push({fen,accept:acc})}
  // first moves
  out.first=[{fen:'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1',accept:['e4','d4','Nf3','c4']}];
  // pins (handmade, verified with engine that accepted move is within 60cp of best)
  const pins=[['r1bqkbnr/pppp1ppp/2n5/4p3/4P3/2N5/PPPP1PPP/R1BQKBNR w KQkq - 2 3','Bb5'],['rnbqkb1r/ppp1pppp/5n2/3p4/3P4/2N5/PPP1PPPP/R1BQKBNR w KQkq - 2 3','Bg5'],['r1bqkbnr/pppp1ppp/2n5/4p3/3PP3/5N2/PPP2PPP/RNBQKB1R b KQkq - 0 3'.replace(' b ',' w '),'Bb5'],['rnbqkb1r/pppp1ppp/4pn2/8/2PP4/2N5/PP2PPPP/R1BQKBNR b KQkq - 2 3','Bb4']];
  out.pin=[];for(const [fen,mv] of pins){const g=new Chess();if(!g.load(fen)||!g.moves().includes(mv))continue;const [top]=await e.analyse(fen,13,1);const x=new Chess(fen);x.move(mv);const [r]=await e.analyse(x.fen(),12,1);if(top.cp-(-r.cp)<=60)out.pin.push({fen,accept:[mv]})}
  e.quit();
  const summary={};for(const k in out)summary[k]=out[k].length;console.log(JSON.stringify(summary));
  require('fs').writeFileSync('basics_sets.json',JSON.stringify(out));process.exit(0);
})()}
