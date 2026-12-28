"""Accessibility spot-check (overnight Dec 22): no downloaded audit tool, just the checks that matter most.

On the main screens in light and dark, phone and desktop: every <img> has alt, every button/link has a
name, every input/select/textarea has a label, and visible text meets WCAG AA contrast (4.5:1, or 3:1
for 18.66px bold / 24px text). Prints each problem once with a CSS path. Exit 1 on any problem.
Run: python tests/a11y.py [port] [--list]   (needs the test server and test.html from tests/mktest2.py)
"""
import os, sys, json
from playwright.sync_api import sync_playwright

PORT = next((a for a in sys.argv[1:] if a.isdigit()), os.environ.get("PORT", "8765"))
URL = "http://127.0.0.1:%s/test.html" % PORT

AUDIT = r"""(()=>{
function lum(c){var srgb=/^color\(srgb/.test(c);var m=c.replace(/^color\(srgb/,"").match(/[\d.]+/g);if(!m)return null;if(srgb)m=m.map(function(x,i){return i<3?x*255:x});var a=m.length>3?+m[3]:1;var v=m.slice(0,3).map(function(x){x=x/255;return x<=0.03928?x/12.92:Math.pow((x+0.055)/1.055,2.4)});return {l:0.2126*v[0]+0.7152*v[1]+0.0722*v[2],a:a,rgb:m.slice(0,3).map(Number)}}
function bgOf(el){var stack=[];while(el&&el.nodeType===1){var cs=getComputedStyle(el);if(cs.backgroundImage&&cs.backgroundImage!=="none")return null;var b=lum(cs.backgroundColor);if(b&&b.a>0){stack.push(b);if(b.a>=0.99)break}el=el.parentElement}
  var base={rgb:[255,255,255]};if(!stack.length)return lum("rgb(255,255,255)");var last=stack.pop();var rgb=last.rgb;
  while(stack.length){var t=stack.pop();rgb=rgb.map(function(c,i){return t.rgb[i]*t.a+c*(1-t.a)})}return lum("rgb("+rgb.join(",")+")")}
function path(el){var p=[];while(el&&el.nodeType===1&&p.length<4){var s=el.tagName.toLowerCase();if(el.id){p.unshift(s+"#"+el.id);break}if(el.classList.length)s+="."+[].slice.call(el.classList,0,2).join(".");p.unshift(s);el=el.parentElement}return p.join(">")}
function vis(el){if(!el.offsetParent&&getComputedStyle(el).position!=="fixed")return false;var r=el.getBoundingClientRect();return r.width>0&&r.height>0&&getComputedStyle(el).visibility!=="hidden"&&+getComputedStyle(el).opacity>0.1}
var out=[];
document.querySelectorAll("img").forEach(function(i){if(vis(i)&&!i.hasAttribute("alt"))out.push("img without alt: "+path(i))});
document.querySelectorAll("button,a[href],[role=button]").forEach(function(b){if(!vis(b))return;var n=(b.getAttribute("aria-label")||b.textContent||b.title||"").trim();if(!n&&!b.querySelector("img[alt]:not([alt=''])")&&!b.getAttribute("aria-labelledby"))out.push("control without a name: "+path(b))});
document.querySelectorAll("input:not([type=hidden]),select,textarea").forEach(function(f){if(!vis(f))return;var ok=f.getAttribute("aria-label")||f.getAttribute("aria-labelledby")||f.closest("label")||(f.id&&document.querySelector('label[for="'+f.id+'"]'))||f.title;if(!ok)out.push("field without a label: "+path(f)+(f.placeholder?" (placeholder only)":""))});
var seen={};var w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);var n;
while(n=w.nextNode()){var t=n.textContent.trim();if(t.length<2)continue;var el=n.parentElement;if(!el||seen[path(el)]||!vis(el))continue;if(el.closest("svg,.board,.pc,.prev,[aria-hidden=true]"))continue;
  var cs=getComputedStyle(el);var fg=lum(cs.color);var bg=bgOf(el);if(!fg||!bg)continue;
  var L1=Math.max(fg.l,bg.l),L2=Math.min(fg.l,bg.l),cr=(L1+0.05)/(L2+0.05);
  if(fg.a<1){continue}
  var size=parseFloat(cs.fontSize),bold=+cs.fontWeight>=700,big=size>=24||(bold&&size>=18.66);
  var need=big?3:4.5;if(el.closest("button:disabled,[disabled],[aria-disabled=true]"))continue;
  if(cr<need){seen[path(el)]=1;out.push("contrast "+cr.toFixed(2)+" < "+need+": "+path(el)+" \""+t.slice(0,40)+"\" "+cs.color)}}
return out})()"""

SETUP = ("localStorage.clear();sessionStorage.clear();localStorage.setItem('ot_setup',JSON.stringify({style:'classic',level:'beginner',sound:false,theme:'%s'}));"
         "localStorage.setItem('ot_pro','true');localStorage.setItem('ot_trialseen','1');localStorage.setItem('ot_tour','1')")

SCREENS = [("home", "document.querySelector('#homeBtn').hidden||document.querySelector('#homeBtn').click()"),
           ("learn", "document.querySelector('#tbar [data-nav=basics]').click()"),
           ("puzzles", "document.querySelector('#tbar [data-nav=puzzles]').click()"),
           ("practice", "document.querySelector('#tbar [data-nav=openings]').click()"),
           ("more", "document.querySelector('#tbar [data-nav=more]').click()"),
           ("review", "document.querySelector('#moreBody [data-more=leaks]').click()"),
           ("goal", "document.querySelector('#homeBtn').click();document.querySelector('#tbar [data-nav=more]').click();document.querySelector('#moreBody [data-more=goal]').click()"),
           ("settings", "document.querySelector('#gearBtn').click()"),
           ("rated", "document.querySelector('#setup').hidden=true;document.querySelector('#homeBtn').click();document.querySelector('#tbar [data-nav=puzzles]').click();[...document.querySelectorAll('#tab-puzzles button')].find(b=>/Start rated/.test(b.textContent)).click()"),
           ("lesson", "document.querySelector('#homeBtn').click();document.querySelector('#goBtn').click();setTimeout(()=>{var b=[...document.querySelectorAll('#lintro button')].find(b=>/Start/.test(b.textContent));b&&b.click()},200)"),
           ("opening", "document.querySelector('#homeBtn').click();__t.openTrainer('italian')"),
           ("opening list", "document.querySelector('#olList').offsetParent||document.querySelector('#olPick').click()"),
           ("opening wrong move", "__ol.go(0,'mem');setTimeout(()=>{['h2','h4'].forEach(q=>document.querySelector('#board .sq[data-sq='+q+']').click())},350)"),
           ("opening mistake", "__ol.go(__ol.ls().findIndex(l=>l.k==='slip'))"),
           ("opening end", "__ol.speed(0);__ol.act('hint');__ol.act('hint');setTimeout(()=>__ol.play(),60)"),
           ("tour", "__t.showTab('home');document.querySelector('#setup').hidden=true;document.querySelector('#homeBtn').hidden||document.querySelector('#homeBtn').click();__nav.tour(false)")]

problems = {}
with sync_playwright() as pw:
    br = pw.chromium.launch()
    for vw, vh in [(390, 844), (1280, 800)]:
        for theme in ["light", "dark"]:
            pg = br.new_page(viewport={"width": vw, "height": vh})
            pg.goto(URL); pg.wait_for_timeout(700); pg.evaluate(SETUP % theme); pg.reload(); pg.wait_for_timeout(1400)
            for name, js in SCREENS:
                try:
                    pg.evaluate(js); pg.wait_for_timeout(500)
                    for p in pg.evaluate(AUDIT):
                        problems.setdefault(p, set()).add("%s/%s/%d" % (name, theme, vw))
                except Exception as e:
                    problems.setdefault("could not open %s: %s" % (name, str(e)[:80]), set()).add("%s/%d" % (theme, vw))
            pg.close()
    for f in ["privacy", "terms", "cookies", "refunds", "contact", "accessibility", "404"]:
        for theme in ["light", "dark"]:
            pg = br.new_page(viewport={"width": 390, "height": 844}, color_scheme=theme)
            pg.goto("http://127.0.0.1:%s/%s.html" % (PORT, f)); pg.wait_for_timeout(300)
            for p in pg.evaluate(AUDIT):
                problems.setdefault(p, set()).add("%s.html/%s" % (f, theme))
            pg.close()
    br.close()

for p in sorted(problems):
    print(p, "  [" + ", ".join(sorted(problems[p])[:4]) + (" ..." if len(problems[p]) > 4 else "") + "]")
print("PROBLEMS:", len(problems))
sys.exit(1 if problems else 0)
