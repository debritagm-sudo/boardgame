import game2 as G
from t3 import mach
base={"mach":mach(True),"fwd_free":False}
def run(name,ch,sw=None):
    old=G.PRICE["sw"]
    if sw: G.PRICE["sw"]=sw
    R=dict(G.RULES); R.update(base); R.update(ch)
    o4,m4=G.tournament(R,games=1500,n=4); o2,m2=G.tournament(R,games=2000,n=2)
    G.PRICE["sw"]=old
    print(f"{name}\n  4p spread {m4['spread']:.2f} leader-wins {m4['lead_wins']:.0%}: "+" ".join(f"{k.split()[0]} {w:.0%}" for k,(w,s) in sorted(o4.items(),key=lambda x:-x[1][0])))
    print(f"  2p spread {m2['spread']:.2f}: "+" ".join(f"{k.split()[0]} {w:.0%}" for k,(w,s) in sorted(o2.items(),key=lambda x:-x[1][0])))
run("C3 + softwood pays $4k/load",{},4)
run("C3 + 2 actions",{"actions":2})
