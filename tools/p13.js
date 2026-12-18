/* ===================== Prompt 13: the Learn mountain ===================== */
/* 20 levels in 6 tiers (curriculum.js). Existing lessons keep their ids, so saved progress carries over. */
var LV2=null;
function buildLevels(){var idx={};
  (typeof BASICS!=="undefined"?BASICS:[]).forEach(function(c){c.lessons.forEach(function(l){idx[l.id]=l})});
  (typeof LEARN!=="undefined"?LEARN:[]).forEach(function(L){L.ch.forEach(function(c){c.lessons.forEach(function(l){idx[l.id]=l})})});
  LV2=LEVELS2.map(function(l){var T=TIERS[l.tier];
    return {lv:l.lv,tier:l.tier,name:l.name,topic:l.topic,sub:l.topic+". "+T.sub,ch:[{name:l.topic,lessons:l.lessons.map(function(s){
      if(!s.ref)return s;var o=Object.assign({},idx[s.ref]||{id:s.ref,title:s.ref,kind:"task"});
      Object.keys(s).forEach(function(k){if(k!=="ref")o[k]=s[k]});
      if(o.kind==="info"&&o.extra){o.kind="task";o.wasInfo=true}
      return o}).map(function(o){if(o.kind==="guard"){o=Object.assign({},o,{kind:"task",gset:o.set});delete o.set}if(o.kind==="route")o=Object.assign({},o,{kind:"stars"});return o})}]}})}
levels=function(){if(!LV2)buildLevels();return LV2};
function tierOf(lv){var L=levels()[lv-1];return L?L.tier:0}
function tierLevels(t){return levels().filter(function(L){return L.tier===t})}
function lvName(lv){var L=levels()[(lv||curLv())-1];return L?L.name:""}
/* rating -> level, spread evenly across each tier's band */
lvFromR=function(r){r=r||0;var t=0;while(t<TIERS.length-1&&r>=TIERS[t].max)t++;var T=TIERS[t],ls=tierLevels(t),hi=Math.min(T.max,T.min+600),f=clampN((r-T.min)/Math.max(1,hi-T.min),0,0.999);return ls[Math.floor(f*ls.length)].lv};
defaultLv=function(){var h=hiddenR();if(h)return lvFromR(h);var k=lvKey();return k==="advanced"?lvFromR(1400):k==="intermediate"?lvFromR(800):1};
prate=function(){var T=TIERS[tierOf(curLv())];return store.get("ot_prate",null)||hiddenR()||Math.round((T.min+Math.min(T.max,T.min+600))/2)||600};
/* one-time move from the old 5 levels to the new 20 */
(function(){if(store.get("ot_lvmap",null))return;var old=store.get("ot_lv",null),map={1:1,2:7,3:11,4:14,5:18};
  if(old&&map[old]){LVSEL=map[old];store.set("ot_lv",LVSEL)}
  var lp=store.get("ot_lvpass",{})||{},camp=store.get("ot_camp",{})||{};if(lp[1]){camp[0]=1;camp[1]=1}if(lp[2])camp[2]=1;if(lp[3])camp[3]=1;if(lp[4])camp[4]=1;store.set("ot_camp",camp);
  store.set("ot_lvmap",1)})();
if(LVSEL&&LVSEL>levels().length)LVSEL=null;

/* ---- stars per lesson ---- */
function starsAll(){return store.get("ot_stars",{})||{}}
function starsOf(id){return starsAll()[id]||0}
function starsSave(id,n){var s=starsAll();if(!(s[id]>=n)){s[id]=n;store.set("ot_stars",s)}}
function starHTML(n,sz){var h='<span class="stars" aria-label="'+n+' of 3 stars">';for(var i=0;i<3;i++)h+='<i class="'+(i<n?"on":"")+'" aria-hidden="true">★</i>';return h+'</span>'}

/* ---- camp checks and unlocking ---- */
function campAll(){return store.get("ot_camp",{})||{}}
function tierDoneCount(t){var p=bProg(),n=0,d=0;tierLevels(t).forEach(function(L){L.ch[0].lessons.forEach(function(l){n++;if(p[l.id])d++})});return [d,n]}
function tierUnlocked(t){if(t===0)return true;if(campAll()[t-1])return true;var r=curRating();if(r&&r>=TIERS[t].min)return true;if(tierOf(curLv())>=t)return true;return tierDoneCount(t)[0]>0}

/* ---- pools: generated boards, top-ups, mini-game sets ---- */
var CK={squares:1,checks:1,hunt:1,drill:1,quiz:1};
function rnd(a){return a[Math.floor(Math.random()*a.length)]}
function sqName(f,r){return "abcdefgh"[f]+(r+1)}
function pieceSteps(p,f,r){var o=[],D={n:[[1,2],[2,1],[-1,2],[-2,1],[1,-2],[2,-1],[-1,-2],[-2,-1]],k:[[1,0],[-1,0],[0,1],[0,-1],[1,1],[1,-1],[-1,1],[-1,-1]],r:[[1,0],[-1,0],[0,1],[0,-1]],b:[[1,1],[1,-1],[-1,1],[-1,-1]]};
  var dirs=p==="q"?D.r.concat(D.b):D[p]||[];var slide=p==="q"||p==="r"||p==="b";
  dirs.forEach(function(d){var x=f+d[0],y=r+d[1];while(x>=0&&x<8&&y>=0&&y<8){o.push([x,y]);if(!slide)break;x+=d[0];y+=d[1]}});return o}
function genStars(p){if(p==="p"){var f=Math.floor(Math.random()*8);return {from:sqName(f,1),stars:[sqName(f,3),sqName(f,5),sqName(f,7)]}}
  var f=Math.floor(Math.random()*8),r=Math.floor(Math.random()*8),from=sqName(f,r),st=[],seen={};seen[from]=1;
  while(st.length<3){var opts=pieceSteps(p,f,r).filter(function(x){return !seen[sqName(x[0],x[1])]});if(!opts.length)break;var s=rnd(opts);
    if(Math.random()<0.6||!st.length){f=s[0];r=s[1];var n=sqName(f,r);seen[n]=1;st.push(n)}else{f=s[0];r=s[1];seen[sqName(f,r)]=1}}
  return {from:from,stars:st}}
function knightDist(a,b){var Q=[[a,0]],seen={};seen[a]=1;while(Q.length){var c=Q.shift();if(c[0]===b)return c[1];var f="abcdefgh".indexOf(c[0][0]),r=+c[0][1]-1;
  pieceSteps("n",f,r).forEach(function(x){var n=sqName(x[0],x[1]);if(!seen[n]){seen[n]=1;Q.push([n,c[1]+1])}})}return 9}
function genRoute(lo,hi){for(var k=0;k<200;k++){var a=sqName(Math.floor(Math.random()*8),Math.floor(Math.random()*8)),b=sqName(Math.floor(Math.random()*8),Math.floor(Math.random()*8)),d=knightDist(a,b);if(d>=lo&&d<=hi)return {from:a,stars:[b],par:d}}return {from:"b1",stars:["c3"],par:1}}
var poolFor13=poolFor;poolFor=function(L){
  if(L.kind==="squares"){var out=[];for(var i=0;i<L.need+4;i++)out.push({sq:sqName(Math.floor(Math.random()*8),Math.floor(Math.random()*8))});return out}
  if(L.kind==="stars"&&L.id.indexOf("g_route")===0){var o=[];for(var j=0;j<L.need+4;j++)o.push(genRoute(L.lo||2,L.hi||3));return o}
  if(L.gset)return shuffle((GAMES[L.gset]||[]).map(function(x){return {fen:x[0],accept:x[1],prompt:"Save the piece that's under attack.",done:"It's safe now."}}));
  if(CK[L.kind])return shuffle((GAMES[L.set]||[]).map(function(x){return {fen:x[0],data:x[1]}}));
  if(L.wasInfo){return L.extra&&LPC[lessonPath(L.extra)]?poolFor13({id:L.extra,theme:"x"}):[]}
  var p=poolFor13(L);
  if(L.kind==="stars"&&L.piece){while(p.length<(L.need||8)+2)p.push(genStars(L.piece))}
  if(L.extra&&LPC[lessonPath(L.extra)]){var ex=poolFor13({id:L.extra,theme:"x"});p=p.concat(ex.slice(0,Math.max(0,(L.need||8)+6-p.length)))}
  return p};
/* lessons now live on 20 levels: open by level, fix the crumb, track stars */
var openLesson13=openLesson;openLesson=function(ci,li){var L=curCh()[ci]&&curCh()[ci].lessons[li];if(!L)return;
  if(L.extra&&!LPC[lessonPath(L.extra)]){showTab("basics");bMsgList("Loading puzzles…");getJSON(lessonPath(L.extra)).then(function(){bMsgList("");openLesson(ci,li)}).catch(function(){bMsgList("");LPC[lessonPath(L.extra)]=[];openLesson(ci,li)});return}
  openLesson13(ci,li);
  if(BZ&&BZ.l===L||BZ&&BZ.l&&BZ.l.id===L.id){BZ.crumb=lvName()+" · lesson "+(li+1)+" of "+curCh()[ci].lessons.length;BZ.mc=0;BZ.t0=null;try{bHead()}catch(e){}}};
function openNode(lv,li){LVSEL=lv;store.set("ot_lv",lv);showTab("basics");openLesson(0,li)}

/* ---- the mini-games ---- */
function emptyGame(){var G={board:function(){var b=[];for(var r=0;r<8;r++){b.push([null,null,null,null,null,null,null,null])}return b},moves:function(){return []},get:function(){return null},fen:function(){return ""}};return G}
function ckDraw(){var o={sel:BZ.sel,last:BZ.last,flip:!!BZ.flip,err:BZ.err,best:BZ.found||[],hint:BZ.hint};$("#bboard").innerHTML=boardHTML(BZ.game,o);try{bPlayRender()}catch(e){}}
function ckButtons(){var k=BZ.l.kind;$("#bBtns").innerHTML=k==="quiz"?'<button class="btn" type="button" data-qa="1">Yes, the king catches it</button><button class="btn" type="button" data-qa="0">No, the pawn queens</button>'
  :k==="squares"?'':'<button class="btn" id="ckHint" type="button">Hint</button><button class="btn" id="bRedo" type="button">Start over</button>'}
function ckTimer(){var L=BZ.l;if(!L.timed)return "";if(!BZ.t0)BZ.t0=Date.now();var left=Math.max(0,L.timed-Math.round((Date.now()-BZ.t0)/1000));return ' <span class="ck-time num" aria-label="'+left+' seconds left">'+left+'s</span>'}
function ckStart(){var L=BZ.l,c=BZ.cur;BZ.sel=null;BZ.hint=null;BZ.last=null;BZ.err=null;BZ.found=[];BZ.fails=0;BZ.missed=false;BZ.done=false;BZ.busy=false;BZ.dm=0;
  if(L.kind==="squares"){BZ.game=emptyGame();BZ.flip=false;bMsg('<b>Tap '+c.sq+'</b>'+ckTimer())}
  else{BZ.game=new Chess(c.fen);BZ.flip=L.kind!=="quiz"&&BZ.game.turn()==="b";BZ.me=BZ.game.turn();
    if(L.kind==="hunt")bMsg('<b>Tap every enemy piece nobody is guarding.</b> '+c.data.length+' to find.');
    if(L.kind==="checks")bMsg('<b>Find every check.</b> There '+(c.data.length===1?'is 1':'are '+c.data.length)+'. Play one at a time.');
    if(L.kind==="drill")bMsg('<b>Checkmate the king.</b> You play White. Try to do it in '+L.par+' moves or fewer.');
    if(L.kind==="quiz"){var tm=BZ.game.turn()==="b"?"Black to move":"White to move";bMsg('<b>Can the black king catch the pawn?</b> '+tm+'.')}}
  ckButtons();bHead();ckDraw()}
var bNextItem13=bNextItem;bNextItem=function(){if(BZ&&BZ.l&&CK[BZ.l.kind]&&!BZ.review&&!BZ.check){if(!BZ.queue.length)BZ.queue=poolFor(BZ.l);BZ.cur=BZ.queue.shift();if(!BZ.cur){bMsg("Nothing to practice here yet.");return}ckStart();return}bNextItem13()};
var bDraw13=bDraw;bDraw=function(){if(BZ&&BZ.l&&CK[BZ.l.kind]&&!BZ.review&&!BZ.check){ckDraw();return}bDraw13.apply(this,arguments)};
function ckWrong(sq,msg){BZ.missed=true;BZ.fails++;BZ.err=[sq];ckDraw();setTimeout(function(){BZ.err=null;if(BZ.l&&CK[BZ.l.kind])ckDraw()},700);bMsg(msg,"no")}
function ckWin(text){BZ.done=true;BZ.sel=null;ckDraw();bGotOne(text)}
function ckTap(sq){var L=BZ.l,c=BZ.cur,g=BZ.game;if(BZ.done||BZ.busy)return;
  if(L.kind==="squares"){if(sq===c.sq){BZ.found=[sq];ckWin('<b>Yes, '+sq+'.</b>')}else ckWrong(sq,'That one is <b>'+sq+'</b>. Find <b>'+c.sq+'</b>.'+ckTimer());return}
  if(L.kind==="hunt"){var p=g.get(sq);if(!p||p.color===BZ.me)return;if(BZ.found.indexOf(sq)>=0)return;
    if(c.data.indexOf(sq)>=0){BZ.found.push(sq);if(BZ.found.length===c.data.length)ckWin('<b>All found.</b> '+c.data.length+' free piece'+(c.data.length>1?'s':'')+'.');else{ckDraw();bMsg('Free piece on <b>'+sq+'</b>. '+(c.data.length-BZ.found.length)+' more.',"ok")}}
    else ckWrong(sq,'The piece on <b>'+sq+'</b> is guarded, so it isn\'t free. Look for pieces with no defender at all.');return}
  if(L.kind==="checks"||L.kind==="drill"){var pc=g.get(sq);
    if(BZ.sel&&BZ.sel!==sq){var mv0=g.moves({square:BZ.sel,verbose:true}).filter(function(m){return m.to===sq})[0];
      if(mv0){promoPick(g,mv0,function(mv){var m=g.move({from:mv.from,to:mv.to,promotion:mv.promotion||"q"});BZ.sel=null;if(L.kind==="checks")ckCheck(m);else ckDrill(m)});return}}
    if(pc&&pc.color===g.turn()&&g.turn()===BZ.me){BZ.sel=BZ.sel===sq?null:sq}else BZ.sel=null;ckDraw()}}
function ckCheck(m){var g=BZ.game,c=BZ.cur,san=m.san;g.undo();
  if(!/[+#]/.test(san)){BZ.last=null;ckWrong(m.to,'<b>'+esc(san)+'</b> isn\'t a check. Look for moves that attack the king.');return}
  if(BZ.found.indexOf(san)>=0){ckDraw();bMsg('You already found <b>'+esc(san)+'</b>.');return}
  BZ.found.push(san);BZ.last={from:m.from,to:m.to};
  if(BZ.found.length>=c.data.length){ckWin('<b>Every check found:</b> '+BZ.found.map(esc).join(", ")+'.');return}
  ckDraw();bMsg('<b>'+esc(san)+'</b> is check. '+(c.data.length-BZ.found.length)+' more to find.',"ok")}
function ckDrill(m){var g=BZ.game,L=BZ.l;BZ.dm++;BZ.last={from:m.from,to:m.to};
  if(g.in_checkmate()){ckWin('<b>Checkmate in '+BZ.dm+' moves.</b>'+(BZ.dm<=L.par?' That\'s a clean finish.':' Next time, try to box the king in faster.'));if(BZ.dm>L.par)BZ.slow=1;return}
  if(g.in_stalemate()||g.in_draw()){ckDraw();BZ.missed=true;bMsg('<b>Stalemate.</b> The king has no moves but isn\'t in check, so it\'s a draw. Leave it a square to move to. Starting this one again.',"no");BZ.busy=true;setTimeout(function(){BZ.busy=false;ckStart()},2200);return}
  if(BZ.dm>=L.limit){ckDraw();BZ.missed=true;bMsg('That took more than '+L.limit+' moves. Let\'s try that position again.',"no");BZ.busy=true;setTimeout(function(){BZ.busy=false;ckStart()},1800);return}
  BZ.busy=true;ckDraw();bMsg('Move '+BZ.dm+'. The king is looking for a way out…');
  engEval(g.fen(),6,1).then(function(r){BZ.busy=false;if(!BZ.l||BZ.l!==L)return;var u=r&&r[0]&&r[0].move;var mv=u?g.move({from:u.slice(0,2),to:u.slice(2,4),promotion:u[4]||"q"}):g.moves({verbose:true})[0]&&g.move(g.moves()[0]);
    if(mv&&mv.captured){BZ.last={from:mv.from,to:mv.to};ckDraw();BZ.missed=true;bMsg('The king took your '+PNAME[mv.captured]+'. Keep your pieces guarded or away from the king. Starting this one again.',"no");BZ.busy=true;setTimeout(function(){BZ.busy=false;ckStart()},2200);return}
    BZ.last=mv?{from:mv.from,to:mv.to}:null;ckDraw();bMsg('Move '+(BZ.dm+1)+'. Your turn.')}).catch(function(){BZ.busy=false})}
function ckQuiz(ans){var c=BZ.cur,g=BZ.game;if(BZ.done)return;var b=g.board(),pf,pr,kf,kr;for(var r=0;r<8;r++)for(var f=0;f<8;f++){var p=b[r][f];if(!p)continue;if(p.type==="p"){pf=f;pr=7-r}if(p.type==="k"&&p.color==="b"){kf=f;kr=7-r}}
  var n=7-pr,d=Math.max(Math.abs(kf-pf),7-kr),why='The pawn needs <b>'+n+'</b> move'+(n>1?'s':'')+' to queen. The king needs <b>'+d+'</b> to reach the queening square'+(g.turn()==="w"?'. White moves first, so the king gets one move less.':'. The king moves first.')+(c.data?' So the king catches it.':' So the pawn queens.');
  if(!!ans===!!c.data){BZ.found=[];ckWin('<b>Right.</b> <span class="why">'+why+'</span>')}else{BZ.missed=true;BZ.queue.push(c);bMsg('<b>Not quite.</b> <span class="why">'+why+' This one comes back.</span>',"no");$("#bBtns").innerHTML='<button class="btn primary" id="bNextItem">Next</button>'}}
$("#bboard").addEventListener("click",function(e){if(!BZ||!BZ.l||!CK[BZ.l.kind]||BZ.review||BZ.check)return;e.stopImmediatePropagation();var s=e.target.closest(".sq");if(s)ckTap(s.dataset.sq)},true);
document.addEventListener("click",function(e){var q=e.target.closest&&e.target.closest("[data-qa]");if(q){ckQuiz(q.dataset.qa==="1");return}
  var h=e.target.closest&&e.target.closest("#ckHint");if(!h||!BZ||!BZ.cur)return;var L=BZ.l,c=BZ.cur;BZ.missed=true;
  if(L.kind==="hunt"){var left=c.data.filter(function(s){return BZ.found.indexOf(s)<0});BZ.hint=left[0];ckDraw();bMsg('Look at the piece on <b>'+left[0]+'</b>. Is anything guarding it?')}
  else if(L.kind==="checks"){var g=new Chess(c.fen),left2=c.data.filter(function(s){return BZ.found.indexOf(s)<0}),m=g.move(left2[0]);if(m){BZ.hint=m.from;ckDraw();bMsg('Try the piece on <b>'+m.from+'</b>.')}}
  else if(L.kind==="drill"){bMsg(BZ.l.set==="kq"?'Use the queen to shrink the king\'s box, a knight\'s move away from it. Don\'t get too close, or it\'s stalemate.':'Put your rook on a line between the two kings to cut the enemy king off, then bring your king closer.')}});
setInterval(function(){if(BZ&&BZ.l&&BZ.l.timed&&BZ.t0&&!BZ.doneAll&&!$("#bLesson").hidden){var el=$("#bCrumb .ck-clock");var left=Math.max(0,BZ.l.timed-Math.round((Date.now()-BZ.t0)/1000));if(el)el.textContent=left+"s";else{var c=$("#bCrumb");if(c)c.insertAdjacentHTML("beforeend",'<span class="ck-clock num" aria-hidden="true">'+left+'s</span>')}}},500);
/* timed lessons start the clock with the first item */
var bHead13=bHead;bHead=function(){bHead13.apply(this,arguments);if(BZ&&BZ.l&&BZ.l.timed&&!BZ.t0&&!BZ.review)BZ.t0=Date.now()};

/* knight routes: more moves than needed costs the star */
var bGotOne13=bGotOne;bGotOne=function(text){
  if(BZ&&BZ.l&&BZ.l.kind==="stars"&&BZ.cur&&BZ.cur.par&&BZ.moves>BZ.cur.par){BZ.missed=true;text+=' <span class="why">The shortest route was '+BZ.cur.par+' moves. This one comes back.</span>'}
  if(BZ&&!BZ.review&&!BZ.check&&BZ.missed)BZ.mc=(BZ.mc||0)+1;
  var wasDone=BZ&&BZ.doneAll;bGotOne13(text);
  if(BZ&&BZ.doneAll&&!wasDone&&!BZ.review&&!BZ.check&&BZ.l&&BZ.l.id&&levels().some(function(Lv){return Lv.ch[0].lessons.some(function(l){return l.id===BZ.l.id})})){
    var mc=BZ.mc||0,n=mc===0?3:mc<=2?2:1;if(BZ.l.timed&&BZ.t0&&(Date.now()-BZ.t0)>BZ.l.timed*1000)n=Math.min(n,2);if(BZ.slow)n=Math.min(n,2);
    starsSave(BZ.l.id,n);var m=$("#bMsg");if(m)m.insertAdjacentHTML("afterbegin",'<span class="ls-stars">'+starHTML(n)+'<span>'+(n===3?'Perfect: no mistakes, no hints.':n===2?'Nice. A clean run gets all three stars.':'Done. Replay it any time for more stars.')+'</span></span>')}};

/* ---- camp checks: one mixed test per tier ---- */
function campItems(t){var per=[];tierLevels(t).forEach(function(Lv){Lv.ch[0].lessons.forEach(function(L){if(!rlOk(L)||CK[L.kind])return;var pl=shuffle(poolFor(L)).filter(function(x){return x.fen||x.puz});if(pl.length)per.push(pl.slice(0,3).map(function(x){x=Object.assign({},x);x.title=L.title;x.lid=L.id;return x}))})});
  per=shuffle(per);var out=[],round=0;while(out.length<12&&per.some(function(a){return a.length>round})){per.forEach(function(a){if(out.length<12&&a[round])out.push(a[round])});round++}return shuffle(out)}
function openCamp(t){var need=[];tierLevels(t).forEach(function(Lv){Lv.ch[0].lessons.forEach(function(L){if(L.theme&&!LPC[lessonPath(L.id)])need.push(getJSON(lessonPath(L.id)).catch(function(){}));if(L.extra&&!LPC[lessonPath(L.extra)])need.push(getJSON(lessonPath(L.extra)).catch(function(){}))})});
  showTab("basics");if(need.length){bMsgList("Loading the camp check…");Promise.all(need).then(function(){bMsgList("");openCamp(t)});return}
  var items=campItems(t);if(!items.length){bMsgList("No positions for this camp check yet.");return}var T=TIERS[t];
  BZ={l:{kind:"task",title:T.name+" camp check"},review:true,check:true,camp:t,lv:curLv(),first:0,right:0,need:items.length,queue:items,crumb:T.name+" camp check",sel:null,hint:null,last:null,fails:0,done:false};
  $("#bBack").textContent="← All lessons";$("#bList").hidden=true;$("#bLesson").hidden=false;try{window.scrollTo(0,0)}catch(e){}
  $("#bTitle").textContent=T.name+" camp check";
  $("#bText").innerHTML=esc(items.length+" positions mixed from every lesson in "+T.name+". Get "+passMark(items.length)+" right on the first try to pass"+(t<TIERS.length-1?" and unlock "+TIERS[t+1].name:"")+".");$("#bTip").hidden=false;
  BZ0=Date.now();bNextItem()}
function passMark(n){return Math.ceil(n*0.8)}
function rlOk(L){return window.__lc.rlOk(L)}
window.__campDone=function(){
  var n=BZ.need,f=BZ.first,ok=f>=passMark(n),t=BZ.camp,T=TIERS[t],next=TIERS[t+1];
  if(ok){var c=campAll(),first=!c[t];c[t]=1;store.set("ot_camp",c);if(next&&tierOf(curLv())<=t){LVSEL=tierLevels(t+1)[0].lv;store.set("ot_lv",LVSEL)}
    bMsg(tierUpHTML(t,f,n),"ok");$("#bBtns").innerHTML=(next?'<button class="btn primary" id="tuGo" type="button">Start '+esc(next.name)+'</button>':'')+'<button class="btn" id="tuShare" type="button" data-tier="'+t+'">Share my badge</button>';if(first)setTimeout(function(){sfx&&sfx("mate")},200)}
  else{bMsg('<b><span class="num">'+f+'</span> of <span class="num">'+n+'</span> right on the first try.</b> You need <span class="num">'+passMark(n)+'</span> to pass.<span class="why">The ideas you missed come back in Today\'s 10. Try the camp check again tomorrow: practice spread over days sticks.</span>',"");
    $("#bBtns").innerHTML='<button class="btn primary" id="lcBack" type="button">Back to the mountain</button>'}};
function badgeSVG(t,earned){var mk=(document.querySelector(".logo-mark")||{}).outerHTML||"";var dots="";for(var i=0;i<6;i++)dots+='<i class="'+(i<=t?"on":"")+'"></i>';
  return '<span class="tbadge'+(earned?" earned":"")+'" aria-hidden="true"><span class="tb-ring">'+mk+'</span><span class="tb-dots">'+dots+'</span></span>'}
function tierUpHTML(t,f,n){var T=TIERS[t],next=TIERS[t+1];
  return '<div class="tierup">'+badgeSVG(t,true)+'<div><b>'+esc(T.name)+' badge earned.</b><span class="why"><span class="num">'+f+'</span> of <span class="num">'+n+'</span> right on the first try.'+(next?' '+esc(next.name)+' is open. Your finished lessons keep coming back in Today\'s 10.':' You reached the summit.')+'</span></div></div>'}
document.addEventListener("click",function(e){var t=e.target.closest&&e.target.closest("#tuGo,#tuShare,[data-node],[data-camp],[data-tierx],[data-testout]");if(!t)return;
  if(t.id==="tuGo"){basicsList();try{window.scrollTo(0,0)}catch(x){}return}
  if(t.id==="tuShare"){shareTier(+t.dataset.tier);return}
  if(t.dataset.node){var a=t.dataset.node.split(",").map(Number);openNode(a[0],a[1]);return}
  if(t.dataset.camp){openCamp(+t.dataset.camp);return}
  if(t.dataset.testout){openCamp(+t.dataset.testout);return}
  if(t.dataset.tierx){var k=+t.dataset.tierx,o=store.get("ot_mtopen",{})||{};o[k]=!o[k];store.set("ot_mtopen",o);basicsList()}});
/* shareable card for TikTok: 1080x1920 PNG */
function shareTier(t){var T=TIERS[t],cv=document.createElement("canvas");cv.width=1080;cv.height=1920;var x=cv.getContext("2d"),cs=getComputedStyle(document.documentElement);
  function v(n,d){return (cs.getPropertyValue(n)||d).trim()||d}
  x.fillStyle="#101418";x.fillRect(0,0,1080,1920);x.fillStyle="#6ee7a8";x.beginPath();x.arc(540,760,250,0,Math.PI*2);x.lineWidth=18;x.strokeStyle="#6ee7a8";x.stroke();
  x.fillStyle="#eef1ee";x.font="600 64px Rubik, sans-serif";x.textAlign="center";x.fillText("I reached",540,330);x.font="700 120px Rubik, sans-serif";x.fillText(T.name,540,470);
  for(var i=0;i<6;i++){x.beginPath();x.arc(540-125+i*50,1080,14,0,Math.PI*2);x.fillStyle=i<=t?"#6ee7a8":"#2c343a";x.fill()}
  var r=curRating();x.fillStyle="#9aa7a1";x.font="400 52px Rubik, sans-serif";if(r)x.fillText("Rating "+Math.round(r),540,1240);x.fillStyle="#eef1ee";x.font="600 58px Rubik, sans-serif";x.fillText("ChessSplits",540,1640);x.fillStyle="#9aa7a1";x.font="400 44px Rubik, sans-serif";x.fillText("Anyone can learn chess",540,1720);
  var mk=document.querySelector(".logo-mark");function done(){cv.toBlob(function(b){if(!b)return;var f=new File([b],"chesssplits-"+T.id+".png",{type:"image/png"});
    if(navigator.canShare&&navigator.canShare({files:[f]})){navigator.share({files:[f],title:"I reached "+T.name+" on ChessSplits"}).catch(function(){})}
    else{var a=document.createElement("a");a.href=URL.createObjectURL(b);a.download=f.name;document.body.appendChild(a);a.click();setTimeout(function(){URL.revokeObjectURL(a.href);a.remove()},500)}},"image/png")}
  if(!mk){done();return}var svg=new XMLSerializer().serializeToString(mk).replace(/currentColor/g,"#eef1ee"),img=new Image();
  img.onload=function(){x.drawImage(img,540-140,760-140,280,280);done()};img.onerror=done;img.src="data:image/svg+xml;charset=utf-8,"+encodeURIComponent(svg.indexOf("xmlns")<0?svg.replace("<svg",'<svg xmlns="http://www.w3.org/2000/svg"'):svg)}

/* ---- the map ---- */
function mapHTML(){var p=bProg(),cur=curLv(),curT=tierOf(cur),open=store.get("ot_mtopen",{})||{},nx=bFirstOpen(),camp=campAll(),h='<ol class="mtn" aria-label="Your path, from the summit down to the trailhead">';
  for(var t=TIERS.length-1;t>=0;t--){var T=TIERS[t],un=tierUnlocked(t),dc=tierDoneCount(t),ex=t===curT||!!open[t],state=camp[t]?"earned":un?"open":"locked";
    h+='<li class="mt-tier '+state+(t===curT?" here":"")+'" id="mtTier'+t+'"><button class="mt-th" type="button" data-tierx="'+t+'" aria-expanded="'+ex+'">'+badgeSVG(t,!!camp[t])+'<span class="mt-tn"><b>'+esc(T.name)+'</b><small>'+(t===TIERS.length-1?T.min+"+":T.min+"–"+T.max)+' · '+dc[0]+' of '+dc[1]+' lessons'+(camp[t]?' · badge earned':un?'':' · locked')+'</small></span>'+(un?ic("chev"):ic("lock"))+'</button>';
    if(ex){h+='<ol class="mt-body">';
      if(!un)h+='<li class="mt-lock"><p>Pass the '+esc(TIERS[t-1].name)+' camp check to open '+esc(T.name)+', or test out now if you already know this.</p><button class="btn" type="button" data-testout="'+(t-1)+'">Test out: '+esc(TIERS[t-1].name)+' camp check</button></li>';
      else{h+='<li class="mt-node camp'+(camp[t]?" done":"")+'"><button type="button" data-camp="'+t+'"><span class="mt-dot" aria-hidden="true">'+(camp[t]?ic("check"):'')+'</span><span class="mt-l"><b>'+esc(T.name)+' camp check</b><small>'+(camp[t]?'Passed':'12 mixed positions. Pass to earn the badge.')+'</small></span></button></li>';
        var Ls=tierLevels(t).slice().reverse();Ls.forEach(function(Lv){var ls=Lv.ch[0].lessons;h+='<li class="mt-lv"><h4>'+esc(Lv.name)+' <small>'+esc(Lv.topic)+'</small></h4><ol class="mt-nodes">';
          for(var i=ls.length-1;i>=0;i--){var l=ls[i],done=!!p[l.id],isNx=Lv.lv===cur&&nx&&nx[1]===i,ahead=!done&&!isNx&&Lv.lv>=cur,st=starsOf(l.id),kind=CK[l.kind]||l.id.indexOf("g_")===0?'<span class="mt-kind">'+(l.kind==="drill"?"Endgame drill":l.timed?"Timed":"Mini-game")+'</span>':(l.timed?'<span class="mt-kind">Timed</span>':'');
            h+='<li class="mt-node'+(done?" done":"")+(isNx?" next":"")+(ahead?" ahead":"")+'"'+(isNx?' aria-current="step"':'')+'><button type="button" data-node="'+Lv.lv+','+i+'"><span class="mt-dot" aria-hidden="true">'+(done?ic("check"):'')+'</span><span class="mt-l"><b>'+esc(l.title)+'</b>'+kind+'<span class="sr-only">'+(done?", done, "+(st||1)+" of 3 stars":isNx?", next up":", not started")+'</span></span>'+(done?starHTML(st||1):isNx?'<span class="mt-go">Start</span>':'')+'</button></li>'}
          h+='</ol></li>'})}
      h+='</ol>'}
    h+='</li>'}
  return h+'</ol>'}
var basicsList13=basicsList;basicsList=function(){basicsList13();
  var tabs=$("#lvTabs");if(tabs)tabs.hidden=true;var cur=curLv(),Lv=levels()[cur-1],T=TIERS[Lv.tier];
  $("#lvSub").innerHTML='<b style="color:var(--text)">'+esc(Lv.name)+'</b> · '+esc(Lv.topic);
  var ch=$("#bChapters"),cont=$("#bContinue");if(!ch||!cont)return;
  var h2=ch.previousElementSibling;if(h2&&h2.tagName==="H2"){h2.textContent="Your climb";cont.parentNode.insertBefore(h2,cont.nextSibling);h2.parentNode.insertBefore(ch,h2.nextSibling)}
  ch.innerHTML=mapHTML();
  var nx=bFirstOpen(),camp=campAll(),lastLv=tierLevels(Lv.tier).slice(-1)[0].lv===cur;
  if(nx)cont.innerHTML='<button class="btn primary" id="bCont" style="width:100%;justify-content:flex-start">Continue: '+esc(curCh()[nx[0]].lessons[nx[1]].title)+'</button>';
  else if(lastLv&&!camp[Lv.tier])cont.innerHTML='<button class="btn primary" type="button" data-camp="'+Lv.tier+'" style="width:100%">Take the '+esc(T.name)+' camp check</button>';
  else if(cur<levels().length)cont.innerHTML='<button class="btn primary" type="button" data-node="'+(cur+1)+',0" style="width:100%">Start '+esc(levels()[cur].name)+'</button>';
  else cont.innerHTML='<p style="color:var(--accent);margin:0">You reached the summit. Every lesson is done.</p>';
  setTimeout(function(){var n=document.querySelector(".mt-node.next")||document.querySelector(".mt-tier.here");if(n&&!$("#tab-basics").hidden&&!$("#bList").hidden){try{var r=n.getBoundingClientRect();if(r.top>innerHeight*0.8||r.top<0)n.scrollIntoView({block:"center"})}catch(x){}}},60)};
/* the old level tabs are gone; keep their click handler from changing levels by accident */
basicsHomeCard=function(){var el=$("#startHereSub");if(!el)return;var cur=curLv(),Lv=levels()[cur-1],p=bProg(),n=0,d=0;Lv.ch[0].lessons.forEach(function(l){n++;if(p[l.id])d++});
  var nx=bFirstOpen();el.textContent=Lv.name+(nx?" · next: "+curCh()[nx[0]].lessons[nx[1]].title:" · every lesson done");$("#learnV").innerHTML='<span class="num">'+d+'/'+n+'</span>';$("#learnV").className="v"};
/* Home: tier name next to your rating */
var homeRender13=homeRender;homeRender=function(){homeRender13.apply(this,arguments);var me=document.querySelector(".rg-me small");if(me&&!me.querySelector(".tier-nm"))me.insertAdjacentHTML("afterbegin",'<span class="tier-nm">'+esc(lvName())+'</span> · ')};
/* skills test: recommend a starting tier */
var openSkills13=openSkills;openSkills=function(from){openSkills13(from);var d=diagLast(),el=$("#skillsBody");if(!d||!el||el.querySelector(".sk-start"))return;var lv=lvFromR(d.overall),Lv=levels()[lv-1];
  var list=el.querySelector(".sk-list");if(list)list.insertAdjacentHTML("beforebegin",'<div class="sk-start"><p>Recommended starting point in Learn: <b>'+esc(Lv.name)+'</b> ('+esc(Lv.topic)+').</p><button class="btn" type="button" data-node="'+lv+',0">Start at '+esc(Lv.name)+'</button></div>')};
