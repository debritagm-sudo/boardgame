import loggame as L
from exp3 import run, R, fix2p
base=dict(L.BASE_CFG); base.update(fix2p); base.update(interest=0.75, rep=True)
for lab,mod in [("V0 +1 per finished sale (as proposed)",{}),
                ("V1 no reputation gains",{"rep_gain":"none"}),
                ("V2 +1 per clean season (no wet-ground work)",{"rep_gain":"clean"}),
                ("V3 as proposed, mill deliveries rotate",{"delivery_order":"rotate"}),
                ("V4 clean-season gains + deliveries rotate",{"rep_gain":"clean","delivery_order":"rotate"})]:
    cfg=dict(base); cfg.update(mod)
    r=run(R,cfg,{"bell":{"fell":5}})
    print("==",lab)
    for n in (2,4):
        print(f"  {n}p:"," | ".join(f"{k.split(' (')[0]} {m:4.0f}±{sd:3.0f} {w:4.0%} rep{rp:4.1f} push{pu:4.1f}" for k,(m,sd,w,rp,pu) in r[n].items()))
