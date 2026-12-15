import random, sys, loggame as L
from collections import defaultdict
def ledger(scale, cfg=None, n=4, games=400, seed=5):
    cfg=cfg or L.BASE_CFG
    machines=L.make_machines(scale); rng=random.Random(seed)
    agg=defaultdict(lambda: defaultdict(float)); names=list(L.STRATS)
    for g in range(games):
        pick = names if n==4 else rng.sample(names,2)
        res,players=L.play([(k,*L.STRATS[k]) for k in pick],machines,cfg,rng)
        for p in players:
            a=agg[p.name]; a['n']+=1
            a['score']+=res[p.name]
            for k,v in p.ledger.items(): a[k]+=v
            a['harvested']+=p.harvested; a['decked_left']+=sum(p.decked.values()); a['backlog_left']+=p.backlog_volume()
    for k,a in agg.items():
        c=a.pop('n'); print(f"{k:26}", " ".join(f"{x}={v/c:.0f}" for x,v in a.items()))
if __name__=='__main__':
    ledger(L.COMPRESSED)
