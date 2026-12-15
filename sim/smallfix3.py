from smallfix import go
go("V7. 2-player mills sized like 4-player per player (hardwood 12, softwood 50)", cfg={'hw_slots':{2:12,4:24},'sw_slots':{2:50,4:100}})
go("V8. V7 + 2-player timber market of 3", cfg={'hw_slots':{2:12,4:24},'sw_slots':{2:50,4:100},'market':{2:3,4:4}})
go("V9. V8 + hand crews 3/month", rates={'saw':{'fell':3,'buck':3}}, cfg={'hw_slots':{2:12,4:24},'sw_slots':{2:50,4:100},'market':{2:3,4:4}})
