import json,sys
from playwright.sync_api import sync_playwright
errs=[];out={}
with sync_playwright() as p:
  b=p.chromium.launch()
  for w,dark in [(390,False),(1280,True)]:
    ctx=b.new_context(viewport={'width':w,'height':900},color_scheme='dark' if dark else 'light')
    pg=ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
    # simulate old progress: old level 3, lvpass 1-2, some lessons done
    pg.add_init_script("try{if(!sessionStorage.getItem('seeded')){localStorage.clear();localStorage.setItem('ot_lv','3');localStorage.setItem('ot_lvpass',JSON.stringify({1:1,2:1}));localStorage.setItem('ot_basics',JSON.stringify({rook:1,bishop:1,fork:1}));sessionStorage.setItem('seeded','1')}}catch(e){}")
    pg.goto('http://localhost:8765/test.html');pg.wait_for_timeout(1200)
    pg.evaluate("__p.onbAfter&&__p.onbAfter()");pg.wait_for_timeout(300)
    r=pg.evaluate("""()=>{var L=__p.levels();var bad=[];L.forEach(l=>{var ls=l.ch[0].lessons;if(ls.length<6)bad.push(l.name+' has '+ls.length)});
      return {n:L.length,lessons:L.reduce((a,l)=>a+l.ch[0].lessons.length,0),bad:bad,cur:__p.curLv(),camp:__p.campAll(),lv:localStorage.getItem('ot_lv')}}""")
    out['migr'+str(w)]=r
    pg.evaluate("__t.showTab('basics')");pg.wait_for_timeout(500)
    pg.screenshot(path=f'tests/out/p13_map_{w}.png')
    out['nodes'+str(w)]=pg.evaluate("document.querySelectorAll('.mt-node').length")
    # every lesson: pool size >= need
    short=pg.evaluate("""async()=>{var L=__p.levels(),out=[];for(const l of L){for(const s of l.ch[0].lessons){
       for(const id of [s.theme?s.id:null,s.extra].filter(Boolean)){try{await __p.getJSON(__p.lessonPath(id))}catch(e){}}
       var pl=__p.poolFor(s);var need=s.need||8;if(s.kind!=='info'&&pl.length<need)out.push(s.id+':'+s.kind+':'+pl.length+'/'+need)}}return out}""")
    out['short'+str(w)]=short
    ctx.close()
  b.close()
print(json.dumps(out,indent=1));print('ERR',errs[:8])
