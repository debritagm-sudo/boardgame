from smallfix import go
go("V4. hand crews 3/month (small skidder stays 2)", rates={'saw':{'fell':3,'buck':3}})
go("V5. 2-player softwood mill capacity 70 -> 50 loads", cfg={'sw_slots':{2:50,4:100}})
go("V6. V4 + 2-player softwood 50", rates={'saw':{'fell':3,'buck':3}}, cfg={'sw_slots':{2:50,4:100}})
