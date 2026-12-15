import loggame as L
from exp3 import run, R, fix2p
base=dict(L.BASE_CFG); base.update(fix2p); base.update(interest=0.75, rep=True)
for lab,mod,push in [("V5 as proposed, but fixed-rotation turn order",{"order":"rotate"},None),
                     ("V6 as proposed, Big always works wet ground",{},"always"),
                     ("V7 fixed rotation + Big always works wet ground",{"order":"rotate"},"always")]:
    L.PUSH['Big']=push or 'cash'
    cfg=dict(base); cfg.update(mod)
    r=run(R,cfg,{"bell":{"fell":5}})
    print("==",lab)
    for n in (2,4):
        print(f"  {n}p:"," | ".join(f"{k.split(' (')[0]} {m:4.0f}±{sd:3.0f} {w:4.0%} rep{rp:4.1f} push{pu:4.1f}" for k,(m,sd,w,rp,pu) in r[n].items()))
L.PUSH['Big']='cash'
