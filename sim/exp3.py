import loggame as L, random, statistics
from collections import defaultdict
L.STUMP.update({"sw":1,"oak":2,"map":3,"wal":6})
R={k:(p,r,u,(1 if f>0 else 0)) for k,(p,r,u,f) in L.REALISTIC.items()}
C={k:(p,r,u,(1 if f>0 else 0)) for k,(p,r,u,f) in L.COMPRESSED.items()}
fix2p={"hw_slots":{2:18,4:24},"sw_slots":{2:70,4:100},"quota_cut":3}
def run(sc,cfg,rates,ngames=1500,seed=11):
    L.RATE_OVERRIDE=rates; machines=L.make_machines(sc); rng=random.Random(seed); names=list(L.STRATS); out={}
    for n in (2,4):
        sc_=defaultdict(list); wins=defaultdict(float); repf=defaultdict(list); push=defaultdict(list)
        for g in range(ngames):
            pick=names if n==4 else rng.sample(names,2)
            res,ps=L.play([(k,*L.STRATS[k]) for k in pick],machines,cfg,rng)
            top=max(res.values()); w=[k for k,v in res.items() if v==top]
            for p in ps:
                sc_[p.name].append(res[p.name]); repf[p.name].append(p.rep); push[p.name].append(p.ledger.get('pushed_months',0))
            for k in w: wins[k]+=1/len(w)
        out[n]={k:(statistics.mean(sc_[k]),statistics.pstdev(sc_[k]),wins[k]/len(sc_[k]),statistics.mean(repf[k]),statistics.mean(push[k])) for k in names}
    return out
