import loggame as L
from exp3 import run
from h2h import setup
def go(lab, sc={}, rates={}, cfg={}):
    base,M=setup(sc=sc,rates=rates,cfg=cfg)
    rr=run(dict(L.REALISTIC, **{k:v for k,v in {}.items()}) if False else None,base,None) if False else None
    # run() builds machines from a scale; rebuild that scale here
    from exp3 import R
    s=dict(R); s['bell']=(40,28,2,1); s.update(sc)
    rr=run(s,base,L.RATE_OVERRIDE,ngames=1000)
    print(lab)
    for n in (4,2):
        print(' ',n,'p',' | '.join(f"{k.split(' (')[0]} {w:.0%} ({m:.0f})" for k,(m,sd,w,rp,pu) in rr[n].items()))
if __name__=="__main__":
  go("R. current rules")
  go("V1. hand crews and small skidder 3 loads/month", rates={'saw':{'fell':3,'buck':3},'sskid':{'ext':3}})
  go("V2. hand crew upkeep $1k", sc={'saw':(3,1,1,0)})
  go("V3. both", rates={'saw':{'fell':3,'buck':3},'sskid':{'ext':3}}, sc={'saw':(3,1,1,0)})
