import loggame as L, ledger as LG
L.STUMP.update({"sw":1,"oak":2,"map":3,"wal":6})
def fuel_fix(sc):
    return {k:(p,r,u,(1 if f>0 else 0)) for k,(p,r,u,f) in sc.items()}
C=fuel_fix(L.COMPRESSED); R=fuel_fix(L.REALISTIC)
for lab,sc in (("COMPRESSED",C),("REALISTIC",R)):
    print("==",lab)
    LG.ledger(sc, n=4, games=400)
