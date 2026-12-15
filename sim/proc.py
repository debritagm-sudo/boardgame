import loggame as L
from exp3 import run, R, fix2p
base=dict(L.BASE_CFG); base.update(fix2p); base.update(interest=0.75, rep=True, rep_gain='none', order='rotate')
L.STRATS["CTL (processor + fwd)"]=([("fell","proc"),("buck","none"),("ext","bfwd")],"rate")
def go(lab, full, rate, used, fwd=("bfwd",54)):
    L.PROC_FULL=full
    sc=dict(R); sc['bell']=(40,28,2,1)
    p,r,u,f=sc['proc']; sc['proc']=(used, round(used*0.7), u, f)
    rr=run(sc,base,{'bell':{'fell':6},'proc':{'fell':rate,'buck':rate}},ngames=1000)
    print(lab)
    for n in (4,2):
        print(' ',n,'p',' | '.join(f"{k.split(' (')[0]} {w:.0%} ({m:.0f})" for k,(m,sd,w,rp,pu) in rr[n].items()))
go("A. today: split effort, 6/6, used $95k",False,6,95)
go("B. no split, 6, used $95k",True,6,95)
go("C. no split, 8, used $95k",True,8,95)
go("D. no split, 8, used $70k",True,8,70)
go("E. no split, 7, used $70k",True,7,70)
