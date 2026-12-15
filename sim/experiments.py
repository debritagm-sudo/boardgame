import loggame as L, copy, json
L.STUMP.update({"sw":1,"oak":2,"map":3,"wal":6})
def fuel_fix(sc): return {k:(p,r,u,(1 if f>0 else 0)) for k,(p,r,u,f) in sc.items()}
C=fuel_fix(L.COMPRESSED); R=fuel_fix(L.REALISTIC)
def resale(sc,frac): return {k:(p,max(r,round(p*frac)),u,f) for k,(p,r,u,f) in sc.items()}
BIG_RATES={"fb":{"fell":14},"bskid":{"ext":14},"slash":{"buck":14},"bfwd":{"ext":11},"proc":{"fell":9,"buck":9},
           "bell":{"fell":5},"mskid":{"ext":6}}
scen=[]
def S(name, scale, cfg_mod=None, rates=None): scen.append((name,scale,cfg_mod or {},rates or {}))
S("A compressed prices", C)
S("B realistic prices", R)
S("C realistic + cheap equipment financing", R, {"interest":0.5})
S("D realistic + machines hold value (80%)", resale(R,0.8))
S("E realistic + bigger production gap", R, None, BIG_RATES)
S("F realistic + bigger gap + cheap financing", R, {"interest":0.5}, BIG_RATES)
S("G realistic + bigger gap + hold value", resale(R,0.8), None, BIG_RATES)
results={}
for name,sc,mod,rates in scen:
    cfg=dict(L.BASE_CFG); cfg.update(mod); L.RATE_OVERRIDE=rates
    r=L.run(sc,cfg,ngames=1500,seed=11)
    results[name]=r
    print("==",name)
    for n in (2,4):
        print(f"  {n}p:", " | ".join(f"{k.split(' (')[0]} {m:5.0f} ({w:4.0%})" for k,(m,sd,w) in r[n].items()))
json.dump({k:{str(n):v for n,v in r.items()} for k,r in results.items()},open('results.json','w'))
