from smallfix import go
for hw,sw in [(15,70),(15,60),(14,60),(16,60)]:
    go(f"2-player mills: hardwood {hw}, softwood {sw}", cfg={'hw_slots':{2:hw,4:24},'sw_slots':{2:sw,4:100}})
