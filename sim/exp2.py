import loggame as L
L.STUMP.update({"sw":1,"oak":2,"map":3,"wal":6})
R={k:(p,r,u,(1 if f>0 else 0)) for k,(p,r,u,f) in L.REALISTIC.items()}
C={k:(p,r,u,(1 if f>0 else 0)) for k,(p,r,u,f) in L.COMPRESSED.items()}
fix2p={"hw_slots":{2:18,4:24},"sw_slots":{2:70,4:100},"quota_cut":3}
for name,sc,mod,rates in [
  ("A2 compressed, 2p mill fix",C,fix2p,{}),
  ("B2 realistic, 2p mill fix",R,fix2p,{}),
  ("H realistic, 2p mill fix, Bell 5 + mid interest 0.75",R,dict(fix2p,interest=0.75),{"bell":{"fell":5}}),
]:
    cfg=dict(L.BASE_CFG); cfg.update(mod); L.RATE_OVERRIDE=rates
    r=L.run(sc,cfg,ngames=1500,seed=11)
    print("==",name)
    for n in (2,4):
        print(f"  {n}p:", " | ".join(f"{k.split(' (')[0]} {m:5.0f}±{sd:3.0f} ({w:4.0%})" for k,(m,sd,w) in r[n].items()))
