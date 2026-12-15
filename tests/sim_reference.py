"""Asks the Python simulator (sim/game2.py) for its answers, so the tests can check
the browser game's rules engine against them.

    python3 tests/sim_reference.py <seed>

prints JSON: for random inputs made from the seed, what the simulator computes for
crew production, wet-ground output, upkeep, fuel, resale, automatic loans, final
scores and the computer players' sale values. tests/simulator.test.js runs this and
compares every number with web/js/engine.js and web/js/ai.js.
"""
import itertools, json, os, random, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sim"))
import game2 as G  # noqa: E402

seed = int(sys.argv[1]) if len(sys.argv) > 1 else 1
rng = random.Random(seed)
R = dict(G.RULES)
SLOT = {"fell": "fell", "ext": "extract", "buck": "buck"}


def crews():
    """Every crew both versions allow. A processor fills fell and buck (the simulator marks buck 'none')."""
    for fell, ext, buck in itertools.product(G.SLOT_OPTIONS["fell"], G.SLOT_OPTIONS["ext"], G.SLOT_OPTIONS["buck"]):
        if fell == "proc":
            if buck != "saw":
                continue
            buck = "none"
        yield {"fell": fell, "ext": ext, "buck": buck}


def player(slots, strat=G.STRATS[5]):
    p = G.Player(strat, R)
    p.slots = dict(slots)
    return p


out = {"seed": seed, "machines": {}, "crews": [], "pay": [], "scores": [], "saleScores": [],
       "rules": {"start_cash": R["start_cash"], "interest": R["interest"], "award": R["award"], "push_rate": R["push_rate"],
                 "premium_rep": R["premium_rep"]},
       "price": G.PRICE, "saleTypes": [list(t[:2]) + [list(t[2]), t[3], t[4], t[5], t[6]] for t in G.SALE_TYPES]}

for mid, (size, rates, price, resale, upkeep, fuel, low) in G.MACH.items():
    if mid != "none":
        out["machines"][mid] = {"size": size, "rates": rates, "price": price, "resale": resale, "upkeep": upkeep, "fuel": fuel, "lowImpact": low}

# Crew production on each density, and the output when working shut-down ground (take = max(1, int(rate * factor))).
for slots in crews():
    p = player(slots)
    out["crews"].append({
        "slots": {SLOT[k]: v for k, v in slots.items()},
        "rate": {d: p.rate(d) for d in "LMH"},
        "half": {d: max(1, int(p.rate(d) * R["push_rate"])) for d in "LMH"},
        "upkeep": p.upkeep(), "fuel": p.fuel(), "resale": p.resale(), "lowImpact": p.low_impact(),
    })

# Paying with too little cash takes $10k loan notes until cash is back to zero or more.
for _ in range(40):
    p = player({"fell": "saw", "ext": "sskid", "buck": "saw"})
    p.cash, p.loans = rng.randint(-5, 40), rng.randint(0, 4)
    amount = rng.randint(0, 60)
    case = {"cash": p.cash, "loans": p.loans, "amount": amount}
    p.pay(amount)
    case.update(cashAfter=p.cash, loansAfter=p.loans)
    out["pay"].append(case)

# Final scores: net worth (Player.net) plus +award for each award, every tied player scoring it.
# The award measures are the lambdas at the end of play() in sim/game2.py.
AWARD_KEYS = ["harvested", "spec", "rep", "debt", "finished", "iron"]
all_crews = list(crews())
for _ in range(60):
    n = rng.randint(2, 4)
    ps = []
    for _ in range(n):
        p = player(rng.choice(all_crews))
        p.cash, p.loans, p.rep = rng.randint(-10, 150), rng.randint(0, 5), rng.randint(0, 10)
        p.harvested, p.spec, p.finished = rng.randint(0, 120), rng.randint(0, 40), rng.randint(0, 8)
        ps.append(p)
    awards = rng.sample(AWARD_KEYS, 3)
    score = [p.net() for p in ps]
    for a in awards:
        val = {"harvested": lambda p: p.harvested, "spec": lambda p: p.spec, "rep": lambda p: p.rep,
               "debt": lambda p: -p.loans, "finished": lambda p: p.finished, "iron": lambda p: p.resale()}[a]
        best = max(val(p) for p in ps)
        for i, p in enumerate(ps):
            if val(p) == best:
                score[i] += R["award"]
    out["scores"].append({"awards": awards, "score": score, "players": [
        {"slots": {SLOT[k]: v for k, v in p.slots.items()}, "cash": p.cash, "loans": p.loans, "rep": p.rep,
         "harvested": p.harvested, "spec": p.spec, "finished": p.finished} for p in ps]})

# How each computer strategy values random sales (sale_score) with the simulator's fixed prices.
for _ in range(150):
    strat = rng.choice(G.STRATS)
    slots = rng.choice(all_crews)
    p = player(slots, strat)
    s = G.new_sale(rng, G.SALE_TYPES)
    out["saleScores"].append({"strategy": strat.name, "slots": {SLOT[k]: v for k, v in slots.items()}, "sale": s,
                              "score": G.sale_score(p, s, 0)})

json.dump(out, sys.stdout)
