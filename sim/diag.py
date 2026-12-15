import random, loggame as L
from collections import defaultdict
# monkeypatch tracking
acc=defaultdict(lambda: defaultdict(float))
orig_pay=L.Player.pay
def run(scale, n=4, games=300):
    machines=L.make_machines(scale); rng=random.Random(5)
    agg=defaultdict(lambda: defaultdict(float))
    for g in range(games):
        strats=[(k,*L.STRATS[k]) for k in L.STRATS]
        res,players=L.play(strats,machines,L.BASE_CFG,rng)
        for p in players:
            a=agg[p.name]
            a['score']+=res[p.name]/games; a['harvested']+=p.harvested/games
            a['left_in_backlog']+=p.backlog_volume()/games
            a['backlog_stump_wasted']+=sum(s['cost']*sum(s['logs'].values())/max(1,sum(s['logs'].values())) for s in p.backlog)/games
            a['decked_left']+=sum(p.decked.values())/games
            a['loans']+=p.loans/games; a['cash']+=p.cash/games; a['resale']+=p.resale_value()/games
    for k,a in agg.items():
        print(k, {x:round(v,1) for x,v in a.items()})
run(L.COMPRESSED)
import loggame as L2
print('--- idle check, rate x2')
L.RATE_MULT=2
run(L.COMPRESSED)
