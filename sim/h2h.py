import loggame as L, random, itertools, statistics
from exp3 import R, fix2p
from collections import defaultdict
def setup(**kw):
    base=dict(L.BASE_CFG); base.update(fix2p); base.update(interest=0.75, rep=True, rep_gain='none', order='rotate'); base.update(kw.get('cfg',{}))
    L.PROC_FULL=True
    L.STRATS["CTL (processor + fwd)"]=([("fell","proc"),("buck","none"),("ext","bfwd")],"rate")
    sc=dict(R); sc['bell']=(40,28,2,1); sc.update(kw.get('sc',{}))
    L.RATE_OVERRIDE={'bell':{'fell':6},'proc':{'fell':6,'buck':6}}
    L.RATE_OVERRIDE.update(kw.get('rates',{}))
    return base, L.make_machines(sc)
def h2h(base,M,games=300,seed=3):
    names=list(L.STRATS); rng=random.Random(seed); out={}
    for a,b in itertools.combinations(names,2):
        w=0; led=defaultdict(float)
        for g in range(games):
            res,ps=L.play([(k,*L.STRATS[k]) for k in (a,b)],M,base,rng)
            if res[a]>res[b]: w+=1
            elif res[a]==res[b]: w+=.5
            for p in ps:
                if p.name==a:
                    for k,v in p.ledger.items(): led[k]+=v/games
        out[(a,b)]=(w/games,dict(led))
    return out
if __name__=="__main__":
    base,M=setup()
    r=h2h(base,M)
    for (a,b),(w,led) in r.items():
        if a.startswith('Small') or b.startswith('Small'):
            print(f"{a.split(' (')[0]} vs {b.split(' (')[0]}: {a.split(' (')[0]} wins {w:.0%}", {k:round(v) for k,v in led.items()} if a.startswith('Small') else '')
