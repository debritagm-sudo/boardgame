import game2 as G, copy, json
def M(**ch):
    m=dict(G.MACH)
    for k,(i,v) in ch.items():
        t=list(m[k]); 
        if i==1: t[1]=dict(t[1],**v)
        else: t[i]=v
        m[k]=tuple(t)
    return m
def walnut_types(p):
    return [t for t in G.SALE_TYPES]
EXPS=[
 ("Baseline (current rules)",{}),
 ("Start cash $25k",{"start_cash":25}),
 ("Start cash $60k",{"start_cash":60}),
 ("2 actions per season",{"actions":2}),
 ("3-year game (12 seasons)",{"seasons":12}),
 ("Stumpage paid on delivery",{"stump_on_delivery":True}),
 ("Scout draws 2",{"scout":2}),
 ("No mill quotas",{"quota":False}),
 ("Interest $1k per loan",{"interest":1.0}),
 ("Interest $0.5k per loan",{"interest":0.5}),
 ("No market price swings",{"noise":False}),
 ("Forwarders lose reputation too",{"fwd_free":False}),
 ("Hand crew upkeep $1k",{"mach":M(saw=(4,1))}),
 ("Big machines upkeep +$2k",{"mach":M(fb=(4,6),bskid=(4,5),bfwd=(4,6),proc=(4,6),slash=(4,5))}),
 ("Big machines -5 on low density",{"_dens_low_big":-5}),
 ("Working wet ground: 1/3 output",{"push_rate":0.34}),
 ("Awards worth $25k",{"award":25}),
]
