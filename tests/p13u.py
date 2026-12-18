import json
from playwright.sync_api import sync_playwright
errs=[];out={}
SEED="""try{if(!sessionStorage.getItem('seeded')){localStorage.clear();localStorage.setItem('ot_setup',JSON.stringify({style:'classic',level:'beginner',sound:false,theme:'THEME'}));localStorage.setItem('ot_pro','true');localStorage.setItem('ot_mins','15');localStorage.setItem('ot_trialseen','1');
localStorage.setItem('ot_lv','3');localStorage.setItem('ot_lvpass',JSON.stringify({1:1}));localStorage.setItem('ot_basics',JSON.stringify({rook:1,bishop:1,fork:1,queen:1,knight:1}));sessionStorage.setItem('seeded','1')}}catch(e){}"""
def play(pg,lv,li,name):
  pg.evaluate(f"__p.openNode({lv},{li})");pg.wait_for_timeout(900)
  if pg.locator('#lintro [data-li=go]').is_visible():pg.click('#lintro [data-li=go]');pg.wait_for_timeout(300)
  return pg.evaluate("({title:document.querySelector('#bTitle').textContent,msg:document.querySelector('#bMsg').innerText.slice(0,120),kind:(window.__t.BZ&&__t.BZ().l.kind)})")
with sync_playwright() as p:
  b=p.chromium.launch()
  for w,th in [(390,'light'),(1280,'dark')]:
    ctx=b.new_context(viewport={'width':w,'height':860},color_scheme=th)
    pg=ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script(SEED.replace('THEME',th))
    pg.goto('http://localhost:8765/test.html');pg.wait_for_timeout(1500)
    pg.evaluate("__t.showTab('home')");pg.wait_for_timeout(500);pg.screenshot(path=f'tests/out/p13_home_{w}.png')
    pg.evaluate("__t.showTab('basics')");pg.wait_for_timeout(700);pg.screenshot(path=f'tests/out/p13_map_{w}.png')
    pg.screenshot(path=f'tests/out/p13_mapfull_{w}.png',full_page=True)
    if w==390:
      L=pg.evaluate("__p.levels().map(l=>l.ch[0].lessons.map((s,i)=>[l.lv,i,s.id,s.kind,s.set||s.gset||'',s.timed||0]))")
      games={}
      for lvl in L:
        for (lv,i,id,k,st,tm) in lvl:
          if k in('squares','checks','hunt','drill','quiz') or id.startswith('g_') or tm: games.setdefault((k or 'puz')+(':t' if tm else ''),(lv,i,id))
      out['games']=games
      for k,(lv,i,id) in games.items():
        r=play(pg,lv,i,id);pg.screenshot(path=f'tests/out/p13_g_{id}.png');out['g_'+id]=r
      # play a squares game to the end by answering correctly
      lv,i,id=games.get('squares:t') or games['squares']
      play(pg,lv,i,id);n=0
      while n<20:
        st=pg.evaluate("(()=>{var B=__t.BZ();return {sq:B.cur&&B.cur.sq,done:B.doneAll}})()")
        if st['done']:break
        pg.click(f".sq[data-sq='{st['sq']}']");pg.wait_for_timeout(250)
        if pg.locator('#bNextItem').count():pg.click('#bNextItem');pg.wait_for_timeout(200)
        n+=1
      out['sqdone']=pg.evaluate("({stars:__p.starsAll(),msg:document.querySelector('#bMsg').innerText.slice(0,160)})")
      pg.screenshot(path='tests/out/p13_sqdone.png')
      # hunt: tap the answers
      lv,i,id=games['hunt'];play(pg,lv,i,id)
      d=pg.evaluate("__t.BZ().cur.data");[pg.click(f".sq[data-sq='{s}']") for s in d];pg.wait_for_timeout(300)
      out['hunt']=pg.evaluate("document.querySelector('#bMsg').innerText.slice(0,100)")
      # checks
      lv,i,id=games['checks'];play(pg,lv,i,id)
      out['checks']=pg.evaluate("""(()=>{var c=__t.BZ().cur;var g=new Chess(c.fen);return c.data.map(s=>{var m=g.move(s);g.undo();return [m.from,m.to]})})()""")
      for fr,to in out['checks']:
        pg.click(f".sq[data-sq='{fr}']");pg.wait_for_timeout(100);pg.click(f".sq[data-sq='{to}']");pg.wait_for_timeout(250)
        if pg.locator('.promo button, #promo button').count():pg.locator('.promo button, #promo button').first.click()
      out['checksmsg']=pg.evaluate("document.querySelector('#bMsg').innerText.slice(0,120)")
      # quiz
      lv,i,id=games['quiz'];play(pg,lv,i,id)
      a=pg.evaluate("__t.BZ().cur.data");pg.click(f"[data-qa='{1 if a else 0}']");pg.wait_for_timeout(300)
      out['quiz']=pg.evaluate("document.querySelector('#bMsg').innerText.slice(0,200)");pg.screenshot(path='tests/out/p13_quiz.png')
      # drill: one move + engine reply
      lv,i,id=games['drill'];play(pg,lv,i,id)
      mv=pg.evaluate("(()=>{var g=new Chess(__t.BZ().cur.fen);var m=g.moves({verbose:true}).filter(m=>m.piece!=='k')[0];return [m.from,m.to]})()")
      pg.click(f".sq[data-sq='{mv[0]}']");pg.wait_for_timeout(100);pg.click(f".sq[data-sq='{mv[1]}']");pg.wait_for_timeout(3500)
      out['drill']=pg.evaluate("({msg:document.querySelector('#bMsg').innerText.slice(0,120),dm:__t.BZ().dm,fen:__t.BZ().game.fen()})")
      # camp check: answer all correctly via solution moves
      pg.evaluate("__p.openCamp(3)");pg.wait_for_timeout(2500)
      out['camp_open']=pg.evaluate("({t:document.querySelector('#bTitle').textContent,n:__t.BZ().need})")
      pg.screenshot(path='tests/out/p13_camp.png')
      pg.evaluate("(()=>{var B=__t.BZ();B.first=B.need;B.right=B.need;window.__campDone()})()");pg.wait_for_timeout(500)
      out['camp_done']=pg.evaluate("({msg:document.querySelector('#bMsg').innerText.slice(0,200),camp:__p.campAll(),lv:__p.curLv(),btns:document.querySelector('#bBtns').innerText})")
      pg.screenshot(path='tests/out/p13_tierup.png')
      pg.click('#tuGo');pg.wait_for_timeout(600);pg.screenshot(path='tests/out/p13_after.png')
    ctx.close()
  b.close()
print(json.dumps(out,indent=1));print('ERR',errs[:8])
