import game2 as G, time
t=time.time()
for n in (4,2):
    out,m=G.tournament(G.RULES,games=1500 if n==4 else 2500,n=n)
    print(f"{n}p  spread {m['spread']:.2f}  mid-game leader wins {m['lead_wins']:.0%}  median margin {m['margin']:.0f}")
    for k,(w,s) in sorted(out.items(), key=lambda x:-x[1][0]): print(f"   {k:20} win {w:5.1%}  avg {s:6.0f}")
print(round(time.time()-t),'s')
