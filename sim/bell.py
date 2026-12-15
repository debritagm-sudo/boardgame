import loggame as L
from exp3 import run, R, fix2p
base=dict(L.BASE_CFG); base.update(fix2p); base.update(interest=0.75, rep=True, rep_gain='none', order='rotate')
for lab,used,fell in [("Current: used $24k, fells 5",24,5),("Used $40k (new $60k), fells 5",40,5),("Used $40k (new $60k), fells 6",40,6),("Used $50k (new $75k), fells 6",50,6)]:
    sc=dict(R); p,r,u,f=sc['bell']; sc['bell']=(used, round(used*0.7), u, f)
    rr=run(sc,base,{'bell':{'fell':fell}},ngames=1200)
    print(lab)
    for n in (4,2):
        print(' ',n,'p',' | '.join(f"{k.split(' (')[0]} {w:.0%} (avg {m:.0f})" for k,(m,sd,w,rp,pu) in rr[n].items()))
