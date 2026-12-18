import json,math
d=json.load(open('shapes_raw4.json'))
A=["free","fork","pin","mate","def","calc","end","open"]
def rates(v):
    mid=v['x_mid']
    return {"free":v.get('free',0)/max(1,v['x_free']),"mate":v.get('mate',0)/max(1,v['x_mate']),"fork":v.get('fork',0)/mid,"pin":v.get('pin',0)/mid,"def":v.get('def',0)/mid,"calc":v.get('calc',0)/mid,"end":v.get('end',0)/max(1,v['x_end']),"open":v.get('open',0)/max(1,v['x_open']),"tot":v['mist']/v['moves']}
B=sorted(int(k) for k in d if d[k].get('games',0)>=800);R={b:rates(d[str(b)]) for b in B}
gm={a:sum(math.log(R[b][a]) for b in B)/len(B) for a in A+["tot"]}
Z={b:{a:(math.log(R[b][a])-gm[a])-(math.log(R[b]['tot'])-gm['tot']) for a in A} for b in B}
S=250
out={}
for i,b in enumerate(B):
    nb=[B[j] for j in (i-1,i,i+1) if 0<=j<len(B)];w=[0.25 if x!=b else 0.5 for x in nb]
    out[b]={a:int(round(max(-S,min(S,-S*sum(wi*Z[x][a] for wi,x in zip(w,nb))/sum(w))))) for a in A}
meta={"source":"Lichess games, June 2025 (CC0, Hugging Face Lichess/standard-chess-games): 5 of 65 files, computer-analyzed games at 3+0 or slower",
      "method":"Every move that dropped win chances by 20+ points was sorted into one of the 8 areas and counted per chance. Each value is how much more or less often players at that band make that kind of mistake than their overall mistake rate predicts, scaled so 1.5x as often = about -100. Negative = relatively weak.",
      "games":{b:d[str(b)]['games'] for b in B},"bands":out}
json.dump(meta,open('puzzles/typical-shape.json','w'),separators=(",",":"))
print("band "+" ".join(f"{a:>5}" for a in A))
for b in B: print(f"{b*100:>4} "+" ".join(f"{out[b][a]:5d}" for a in A))
