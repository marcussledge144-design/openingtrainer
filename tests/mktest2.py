"""Make test.html (index.html + window.__t / window.__p test hooks) in the repo root.
Run after src/build.py:  python3 tests/mktest2.py   then serve the repo root and open /test.html. test.html is git-ignored."""
import os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));IDX=os.path.join(R,'index.html');TEST=os.path.join(R,'test.html')
s=open(IDX,encoding='utf-8').read()
# tests seed Pro in localStorage without signing in; the app only allows that when this flag is set before it starts
MAIN='<script>\n(function(){\n"use strict";'
assert s.count(MAIN)==1, 'main script start not found'
s=s.replace(MAIN,'<script>window.__OT_TEST=1;</script>\n'+MAIN)
hook='window.__t={showTab:showTab,openTrainer:openTrainer,T:function(){return T},openTrialIntro:openTrialIntro,acctOpen:acctOpen,syncPush:syncPush,openOnboard:openOnboard,lockApp:lockApp,unlockApp:unlockApp,ex:explainWrong,eng:engEval,levels:levels,openLesson:openLesson,planGo:planGo,wkAdd:wkAdd,openDiag:openDiag,endgEvalEnd:endgEvalEnd,bProg:bProg,openDaily:function(){openDaily()},BZ:function(){return BZ},C:function(){return C},got:function(t){bGotOne(t)},grParse:grParse,GR:function(){return GR},ogr:function(i){openGameReview(i)},badge:grBadge};\n'
i=s.rindex('})();\n</script>')
open(TEST,'w',encoding='utf-8').write(s[:i]+hook+s[i:])
s=open(TEST,encoding='utf-8').read()
hook='window.__p={openDiag:openDiag,PL:function(){return PL},playOpen:playOpen,diagResult:diagResult,openSkills:openSkills,openThemed:openThemed,openArea:openArea,planMix:planMix,planToday:planToday,BZ:function(){return BZ},diagNext:diagNext,homeRender:function(){homeRender()},openBlunders:openBlunders,obSteps:function(){return obSteps()},levels:function(){return levels()},poolFor:function(L){return poolFor(L)},openNode:openNode,openCamp:openCamp,LPC:function(){return LPC},getJSON:getJSON,lessonPath:lessonPath,curLv:function(){return curLv()},campAll:campAll,starsAll:starsAll,ckTap:function(s){ckTap(s)},ckQuiz:function(a){ckQuiz(a)},basicsList:function(){basicsList()},onbAfter:function(){var f=ONB_AFTER;ONB_AFTER=null;state.pro=true;store.set("ot_pro",true);unlockApp();if(f)f()}};\n'
i=s.rindex('})();\n</script>')
open(TEST,'w',encoding='utf-8').write(s[:i]+hook+s[i:])
