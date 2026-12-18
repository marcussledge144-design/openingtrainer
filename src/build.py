"""Build ChessSplits: src/template.html + data files -> ../index.html (what GitHub Pages serves).
Run from anywhere:  python3 src/build.py
"""
import os
S=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(S)
def rd(p):return open(os.path.join(S,p),encoding='utf-8').read()
open(os.path.join(S,'basics_sets.js'),'w',encoding='utf-8').write('var BASICS_SETS='+rd('basics_sets.json')+';\n')
data=''.join(rd(f)+'\n' for f in ['openings.js','samples.js','explain.final.js','puzzles.js','basics.js','basics_sets.js','learn.js','curriculum.js'])
h=rd('template.html').replace('<!--CHESSJS-->','<script>'+rd('vendor/chess.js')+'</script>').replace('<!--DATA-->','<script>'+data+'</script>')
open(os.path.join(R,'index.html'),'w',encoding='utf-8').write(h)
print('built index.html',len(h),'bytes')
