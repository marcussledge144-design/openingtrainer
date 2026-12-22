"""Build ChessSplits: src/template.html + data files -> ../index.html (what GitHub Pages serves).
Run from anywhere:  python3 src/build.py
"""
import os
S=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(S)
def rd(p):return open(os.path.join(S,p),encoding='utf-8').read()
open(os.path.join(S,'basics_sets.js'),'w',encoding='utf-8').write('var BASICS_SETS='+rd('basics_sets.json')+';\n')
data=''.join(rd(f)+'\n' for f in ['openings.js','samples.js','explain.final.js','puzzles.js','basics.js','basics_sets.js','learn.js','curriculum.js'])
import hashlib,glob
_oh=hashlib.sha1()
for _p in sorted(glob.glob(os.path.join(R,'openings','*.json'))):_oh.update(open(_p,'rb').read().replace(b'\r\n',b'\n'))  # same hash on Windows and Linux checkouts
opv=_oh.hexdigest()[:8]  # cache-buster for openings/*.json (Prompt 19)
h=rd('template.html').replace('__OPV__',opv).replace('<!--CHESSJS-->','<script>'+rd('vendor/chess.js')+'</script>').replace('<!--DATA-->','<script>'+data+'</script>')
open(os.path.join(R,'index.html'),'w',encoding='utf-8').write(h)
print('built index.html',len(h),'bytes')
import importlib.util as _iu
_sp=_iu.spec_from_file_location('pages',os.path.join(os.path.dirname(os.path.abspath(__file__)),'pages.py'));_pm=_iu.module_from_spec(_sp);_sp.loader.exec_module(_pm);_pm.main()  # static pages + sitemap
