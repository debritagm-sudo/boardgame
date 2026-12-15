import game2 as G
from t3 import mach
base={"mach":mach(True)}
for name,ch in [("Forwarders free (½ output, no reputation loss)",{"fwd_free":True}),
                ("Forwarders full output, lose reputation",{"fwd_free":False,"fwd_full":True}),
                ("Forwarders ½ output, lose reputation (C3)",{"fwd_free":False})]:
    R=dict(G.RULES); R.update(base); R.update(ch)
    o4,m4=G.tournament(R,games=1500,n=4); o2,m2=G.tournament(R,games=2000,n=2)
    print(f"{name}\n  4p spread {m4['spread']:.2f}: "+" ".join(f"{k.split()[0]} {w:.0%}" for k,(w,s) in sorted(o4.items(),key=lambda x:-x[1][0])))
    print(f"  2p spread {m2['spread']:.2f}: "+" ".join(f"{k.split()[0]} {w:.0%}" for k,(w,s) in sorted(o2.items(),key=lambda x:-x[1][0])))
