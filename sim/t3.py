import game2 as G
from t2 import M
BIGUP=dict(fb=(4,6),bskid=(4,5),bfwd=(4,6),proc=(4,6),slash=(4,5))
def mach(hand=False):
    d=dict(BIGUP)
    if hand: d['saw']=(4,1)
    return M(**d)
EXPS=[
 ("C1. Big upkeep +$2k, forwarders lose rep",{"mach":mach(),"fwd_free":False}),
 ("C2. C1 + interest $1k",{"mach":mach(),"fwd_free":False,"interest":1.0}),
 ("C3. C1 + hand crew upkeep $1k",{"mach":mach(True),"fwd_free":False}),
 ("C4. C2 + hand crew upkeep $1k",{"mach":mach(True),"fwd_free":False,"interest":1.0}),
 ("C5. C4 + 2 actions",{"mach":mach(True),"fwd_free":False,"interest":1.0,"actions":2}),
]
if __name__=="__main__":
 for name,ch in EXPS:
     R=dict(G.RULES); R.update(ch)
     o4,m4=G.tournament(R,games=1500,n=4); o2,m2=G.tournament(R,games=2000,n=2)
     print(f"{name}\n  4p spread {m4['spread']:.2f} leader-wins {m4['lead_wins']:.0%}: "+" ".join(f"{k.split()[0]} {w:.0%}" for k,(w,s) in sorted(o4.items(),key=lambda x:-x[1][0])))
     print(f"  2p spread {m2['spread']:.2f}: "+" ".join(f"{k.split()[0]} {w:.0%}" for k,(w,s) in sorted(o2.items(),key=lambda x:-x[1][0])))
