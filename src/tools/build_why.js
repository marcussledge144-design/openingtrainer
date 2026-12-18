// Validate WHY against the lines, enrich generic notes, and write explain.final.js
const fs=require('fs');const {Chess}=require('chess.js');
const src=fs.readFileSync('explain.js','utf8');const O=require('./openings.js');
const WHY=new Function(src+';return WHY;')();
let missing=0,total=0,generic=0,out={};
const names={N:'knight',B:'bishop',R:'rook',Q:'queen',K:'king'};
for(const o of O)o.lines.forEach((l,li)=>{
  const key=o.id+':'+li,w=WHY[key];if(!w){console.log('NO NOTES',key);missing++;return}
  const toks=l.m.split(/\s+/);const c=new Chess();const res={};
  toks.forEach((t,i)=>{
    const mv=c.move(t);const ply=i+1;let n=w[ply];
    if(n){
      total++;
      if(/^(Black |White )?[Dd]evelops?\.?$/.test(n)||/^Develops\.$/.test(n)){
        const p=mv.piece.toUpperCase();
        n=p==='N'?"Develops the knight toward the centre, where it controls more squares.":p==='B'?"Brings the bishop out onto an open diagonal so it can start working.":p==='Q'?"Brings the queen into play.":"Develops a piece. In the opening, get your pieces out before you start attacking.";generic++;
      }
      else if(/^(Black |White )?castles\.$/i.test(n)){n="Castling tucks the king away and brings a rook toward the centre. Do it early.";generic++}
      else if(/^Take more space\.$/.test(n)||/^Gains space\.$/.test(n)){n="Gains space and takes squares away from the opponent's pieces.";generic++}
      else if(/^Take the centre\.$/.test(n)){n="Takes the centre and opens lines for the bishop and queen.";generic++}
      else if(/^Black takes the centre\.$/.test(n)){n="Black takes a share of the centre.";generic++}
      res[ply]=n;
    }
  });
  for(const k of Object.keys(w)) if(+k>toks.length){console.log('PLY OUT OF RANGE',key,k)}
  out[key]=res;
});
const cov=Object.keys(out).map(k=>k+' '+Object.keys(out[k]).length);
console.log('lines with notes',Object.keys(out).length,'| notes',total,'| auto-enriched',generic,'| missing',missing);
fs.writeFileSync('explain.final.js','var WHY='+JSON.stringify(out)+';\n');
// proofread dump
let d='';for(const o of O)o.lines.forEach((l,li)=>{const key=o.id+':'+li;const c=new Chess();d+='\n## '+o.name+' / '+l.n+'\n';l.m.split(/\s+/).forEach((t,i)=>{c.move(t);const n=out[key]&&out[key][i+1];d+=(i%2?'      ':(Math.floor(i/2)+1)+'. ')+t+(n?'  — '+n:'')+'\n'})});
fs.writeFileSync('why_proof.txt',d);
