"""Strategy-driven simulator for the logging game (current rules, loads, $k).

Simplifications: no contract deadlines/bonds, no system-fit rule, used machines only,
market events as small random price swings, weather as monthly odds per ground type.
"""
import random, statistics, math

PRICE = {"sw": 3, "oak": 6, "map": 8, "wal": 16}
STUMP = {"sw": 1, "oak": 2, "map": 3, "wal": 6}
HARD = ("wal", "map", "oak")
WORKABLE = {
    "spring": {"upland": .45, "wet": .10, "frozen": 0}, "summer": {"upland": .90, "wet": .55, "frozen": 0},
    "fall": {"upland": .85, "wet": .45, "frozen": 0}, "winter": {"upland": .90, "wet": .80, "frozen": .75}}
SEASON_NAMES = ["spring", "summer", "fall", "winter"]
SALE_TYPES = [  # name, weight, vol range, mix, density, ground, deer chance
    ("pine", 14, (30, 45), {"sw": 1.0}, "H", "upland", 0),
    ("swamp", 5, (20, 30), {"sw": .8, "map": .2}, "H", "frozen", 0),
    ("mixed", 18, (12, 20), {"map": .4, "oak": .4, "sw": .2}, "M", "upland", .3),
    ("bottom", 9, (12, 18), {"oak": .5, "map": .3, "sw": .2}, "M", "wet", .3),
    ("sugar", 9, (8, 14), {"map": .8, "oak": .2}, "M", "upland", .5),
    ("walnut", 5, (5, 8), {"wal": .7, "oak": .3}, "L", "upland", .5),
]
PREMIUM = ("sugar", "walnut")
DENS = {"s": {"L": 0, "M": 0, "H": 0}, "m": {"L": -1, "M": 0, "H": 1}, "b": {"L": -3, "M": 0, "H": 3}}

# name: size, rates, price(used), resale, upkeep, fuel, low ground impact
MACH = {
    "saw": ("s", {"fell": 2, "buck": 2}, 3, 1, 2, 0, False),
    "sskid": ("s", {"ext": 2}, 6, 3, 1, 0, False),
    "mskid": ("m", {"ext": 6}, 15, 9, 2, 1, False),
    "sfwd": ("s", {"ext": 4}, 20, 14, 2, 1, True),
    "bfwd": ("b", {"ext": 8}, 54, 38, 4, 1, True),
    "bskid": ("b", {"ext": 10}, 37, 26, 3, 1, False),
    "bell": ("m", {"fell": 6}, 40, 28, 2, 1, False),
    "proc": ("b", {"fell": 6, "buck": 6}, 95, 66, 4, 1, False),
    "fb": ("b", {"fell": 10}, 80, 56, 4, 1, False),
    "slash": ("b", {"buck": 10}, 34, 24, 3, 1, False),
    "none": ("s", {}, 0, 0, 0, 0, False),
}
SLOT_OPTIONS = {"fell": ["saw", "bell", "fb", "proc"], "ext": ["sskid", "mskid", "sfwd", "bskid", "bfwd"], "buck": ["saw", "slash"]}

RULES = dict(start_cash=40, actions=3, seasons=8, stump_on_delivery=False, scout=3, quota=True, interest=0.75,
             noise=True, hw={2: 13, 3: 20, 4: 24}, sw={2: 70, 3: 85, 4: 100}, market=4, refresh=2,
             premium_rep=4, award=10, rep_loss=1, push_rate=0.5, quota_cut=(3, 15), fwd_free=True,
             mach=MACH, sale_types=None)


def new_sale(rng, types):
    name, _, (lo, hi), mix, dens, ground, deer = rng.choices(types, [t[1] for t in types])[0]
    vol = rng.randint(lo, hi)
    logs, rem = {}, vol
    items = list(mix.items())
    for i, (sp, f) in enumerate(items):
        n = rem if i == len(items) - 1 else min(rem, round(vol * f))
        if n > 0:
            logs[sp] = n
        rem -= n
    return dict(type=name, logs=logs, dens=dens, ground=ground, deer=rng.random() < deer,
                cost=sum(STUMP[s] * n for s, n in logs.items()))


class Strategy:
    def __init__(self, name, plan=None, adaptive=False, pref="rate", borrow=10, backlog=1.5, push="keep4",
                 stop=5, scout_bias=0.0, sw_only=False, repay=True):
        self.__dict__.update(locals())
        del self.__dict__["self"]


class Player:
    def __init__(self, strat, R):
        self.s, self.R = strat, R
        self.M = R["mach"]
        self.slots = {"fell": "saw", "ext": "sskid", "buck": "saw"}
        self.plan = list(strat.plan or [])
        self.cash, self.loans, self.rep = R["start_cash"], 0, 5
        self.backlog, self.decked = [], {s: 0 for s in PRICE}
        self.harvested = self.spec = self.finished = 0
        self.pushed = 0

    def rate(self, dens="M"):
        tot = {"fell": 0, "ext": 0, "buck": 0}
        for slot, m in self.slots.items():
            if m in (None, "none"):
                continue
            size, rates = self.M[m][0], self.M[m][1]
            if m == "proc":
                tot["fell"] += max(1, rates["fell"] + DENS[size][dens])
                tot["buck"] = max(tot["buck"], rates["buck"])
                continue
            v = rates.get(slot, 0)
            if slot != "buck":
                v = max(1, v + DENS[size][dens])
            tot[slot] += v
        if self.slots["fell"] == "proc":
            tot["buck"] = max(tot["buck"], self.M["proc"][1]["buck"])
        return min(tot.values())

    def upkeep(self):
        return sum(self.M[m][4] for m in self.slots.values() if m)

    def fuel(self):
        return sum(self.M[m][5] for m in self.slots.values() if m)

    def resale(self):
        return sum(self.M[m][3] for m in self.slots.values() if m)

    def low_impact(self):
        return self.M[self.slots["ext"]][6]

    def credit(self):
        return self.cash + 10 * max(0, self.s.borrow - self.loans)

    def pay(self, amt):
        self.cash -= amt
        while self.cash < 0:
            self.cash += 10
            self.loans += 1

    def net(self):
        return self.cash + self.resale() - 10 * self.loans


def sale_score(p, s, rnd):
    vol = sum(s["logs"].values())
    gross = sum(PRICE[k] * n for k, n in s["logs"].items())
    margin = (gross - s["cost"]) / vol
    r = p.rate(s["dens"])
    if p.s.sw_only and s["logs"].get("sw", 0) < vol * 0.6:
        return -1
    if p.s.pref == "value":
        v = margin * 2 + r * margin * 0.5
    elif p.s.pref == "premium":
        v = margin * 3 + (6 if s["type"] in PREMIUM else 0)
    else:
        v = r * margin
    # wasted capacity on tiny sales for fast crews
    v *= min(1.0, vol / max(1, r * 3))
    if s["ground"] == "frozen":
        v *= 0.7
    if s["ground"] == "wet" and not p.low_impact():
        v *= 0.8
    return v


def eligible(p, s, R):
    return not (s["type"] in PREMIUM and p.rep < R["premium_rep"])


def adaptive_upgrade(p, rnd, R):
    if rnd >= p.s.stop:
        return None
    seasons_left = R["seasons"] - rnd
    months = seasons_left * 3 * 0.7
    cur = p.rate("M")
    best, bestgain = None, 0
    for slot, opts in SLOT_OPTIONS.items():
        for m in opts:
            if m == p.slots[slot]:
                continue
            old = p.slots[slot]
            p.slots[slot] = m
            if m == "proc":
                oldb = p.slots["buck"]
                p.slots["buck"] = "none"
            new = p.rate("M")
            p.slots[slot] = old
            if m == "proc":
                p.slots["buck"] = oldb
            price, resale = p.M[m][2], p.M[m][3]
            outlay = price - p.M[old][3]
            if outlay > p.credit():
                continue
            gain = (new - cur) * 3.3 * months - outlay + resale - (p.M[m][4] - p.M[old][4]) * seasons_left - (p.M[m][5] - p.M[old][5]) * months
            if gain > bestgain:
                best, bestgain = (slot, m), gain
    return best


def play(strats, R, rng):
    R = dict(R)
    n = len(strats)
    types = R["sale_types"] or SALE_TYPES
    ps = [Player(s, R) for s in strats]
    market = [new_sale(rng, types) for _ in range(R["market"])]
    hw_cap, sw_cap = R["hw"][n], R["sw"][n]
    yard_hw = yard_sw = 0
    first = rng.randrange(n)
    mid_net = None
    for rnd in range(R["seasons"]):
        season = SEASON_NAMES[rnd % 4]
        order = [(first + rnd + i) % n for i in range(n)]
        price = dict(PRICE)
        if R["noise"]:
            for k in price:
                price[k] += rng.choice([-1, 0, 0, 0, 1]) if k != "wal" else rng.choice([-2, 0, 0, 2])
        market = market[R["refresh"]:] + [new_sale(rng, types) for _ in range(R["refresh"])]
        # ---- actions
        for _ in range(R["actions"]):
            for i in order:
                p = ps[i]
                up = None
                if p.s.adaptive:
                    up = adaptive_upgrade(p, rnd, R)
                elif p.plan and rnd < p.s.stop:
                    slot, m = p.plan[0]
                    if p.M[m][2] - p.M[p.slots[slot]][3] <= p.credit():
                        up = (slot, m)
                if up:
                    slot, m = up
                    old = p.slots[slot]
                    p.cash += p.M[old][3]
                    p.pay(p.M[m][2])
                    p.slots[slot] = m
                    if m == "proc" and p.slots["buck"] == "saw":
                        p.cash += p.M["saw"][3]
                        p.slots["buck"] = "none"
                    if p.plan and p.plan[0] == up:
                        p.plan.pop(0)
                    continue
                need = p.rate("M") * 3 * p.s.backlog
                vol = sum(sum(s["logs"].values()) for s in p.backlog)
                if vol < need and rnd < R["seasons"] - 1:
                    cands = [s for s in market if eligible(p, s, R)]
                    pay_now = lambda s: 0 if R["stump_on_delivery"] else s["cost"]
                    cands = [s for s in cands if pay_now(s) <= p.credit()]
                    best = max(cands, key=lambda s: sale_score(p, s, rnd)) if cands else None
                    scout = rng.random() < p.s.scout_bias
                    if best and sale_score(p, best, rnd) > 0 and not scout:
                        market.remove(best)
                        market.append(new_sale(rng, types))
                        p.pay(pay_now(best))
                        p.backlog.append(best)
                        continue
                    draws = [d for d in (new_sale(rng, types) for _ in range(R["scout"])) if eligible(p, d, R)]
                    draws = [d for d in draws if pay_now(d) <= p.credit()]
                    if draws:
                        best = max(draws, key=lambda s: sale_score(p, s, rnd))
                        if sale_score(p, best, rnd) > 0 or not p.backlog:
                            p.pay(pay_now(best))
                            p.backlog.append(best)
        # ---- production
        cut = R["quota_cut"]
        hw = max(0, hw_cap - (cut[0] if R["quota"] and yard_hw > hw_cap * .9 else 0))
        sw = max(0, sw_cap - (cut[1] if R["quota"] and yard_sw > sw_cap * .9 else 0))
        hw_used = sw_used = 0
        weather = [{g: rng.random() < WORKABLE[season][g] for g in ("upland", "wet", "frozen")} for _ in range(3)]
        for m in range(3):
            for i in order:
                p = ps[i]
                target, factor = None, 1.0
                for s in p.backlog:
                    if weather[m][s["ground"]] and not (season == "fall" and s["deer"] and m >= 1):
                        target = s
                        break
                if target is None and p.s.push != "never":
                    cand = [s for s in p.backlog if not (s["ground"] == "frozen" and season != "winter")
                            and not (season == "fall" and s["deer"] and m >= 1)]
                    free = p.low_impact() and R["fwd_free"]
                    fullfwd = p.low_impact() and R.get("fwd_full")
                    go = cand and (free or p.s.push == "always" or (p.s.push == "cash" and p.cash < 15)
                                   or (p.s.push == "keep4" and p.rep - R["rep_loss"] >= 4))
                    if go:
                        target, factor = cand[0], (1.0 if fullfwd else R["push_rate"])
                        if not free:
                            p.rep = max(0, p.rep - R["rep_loss"])
                        p.pushed += 1
                if target is None:
                    continue
                take = max(1, int(p.rate(target["dens"]) * factor))
                for sp in sorted(target["logs"], key=lambda k: -PRICE[k]):
                    k = min(take, target["logs"][sp])
                    target["logs"][sp] -= k
                    p.decked[sp] += k
                    p.harvested += k
                    if sp in ("map", "wal"):
                        p.spec += k
                    if R["stump_on_delivery"]:
                        p.pay(k * STUMP[sp])
                    take -= k
                target["logs"] = {k: v for k, v in target["logs"].items() if v > 0}
                if not target["logs"]:
                    p.backlog.remove(target)
                    p.finished += 1
                p.pay(p.fuel())
            for i in order:
                p = ps[i]
                for sp in sorted(HARD, key=lambda k: -price[k]):
                    k = min(p.decked[sp], max(0, hw - hw_used))
                    p.decked[sp] -= k
                    hw_used += k
                    p.cash += k * price[sp]
                k = min(p.decked["sw"], max(0, sw - sw_used))
                p.decked["sw"] -= k
                sw_used += k
                p.cash += k * price["sw"]
        yard_hw, yard_sw = hw_used, sw_used
        for p in ps:
            p.pay(p.upkeep() + p.loans * R["interest"])
            if p.s.repay:
                while p.loans and p.cash >= 20:
                    p.cash -= 10
                    p.loans -= 1
        if rnd == R["seasons"] // 2 - 1:
            mid_net = [p.net() for p in ps]
    score = [p.net() for p in ps]
    awards = rng.sample(["harvested", "spec", "rep", "debt", "finished", "iron"], 3)
    for a in awards:
        val = {"harvested": lambda p: p.harvested, "spec": lambda p: p.spec, "rep": lambda p: p.rep,
               "debt": lambda p: -p.loans, "finished": lambda p: p.finished, "iron": lambda p: p.resale()}[a]
        best = max(val(p) for p in ps)
        for i, p in enumerate(ps):
            if val(p) == best:
                score[i] += R["award"]
    return score, mid_net, ps


STRATS = [
    Strategy("Small hand crew", plan=[("ext", "mskid")], pref="value", borrow=2, push="never"),
    Strategy("Walnut hunter", plan=[], pref="premium", borrow=2, push="never", scout_bias=0.5, backlog=2.0),
    Strategy("Mid (Bell)", plan=[("buck", "slash"), ("fell", "bell"), ("ext", "mskid")], borrow=10),
    Strategy("Cut-to-length", plan=[("fell", "proc"), ("ext", "bfwd")], borrow=20),
    Strategy("Big buncher", plan=[("buck", "slash"), ("ext", "bskid"), ("fell", "fb")], borrow=20, push="cash"),
    Strategy("Adaptive", adaptive=True, borrow=10),
    Strategy("Conservative", adaptive=True, borrow=0, push="never", stop=4),
    Strategy("Leveraged rush", plan=[("fell", "fb"), ("ext", "bskid"), ("buck", "slash")], borrow=30, push="always", repay=False),
    Strategy("Softwood specialist", plan=[("fell", "proc"), ("ext", "bfwd")], borrow=20, sw_only=True),
]


def tournament(R, strats=STRATS, games=1500, n=4, seed=7):
    rng = random.Random(seed)
    stats = {s.name: dict(g=0, w=0.0, score=[]) for s in strats}
    lead_wins = 0
    margins = []
    for _ in range(games):
        pick = rng.sample(strats, n)
        score, mid, ps = play(pick, R, rng)
        top = max(score)
        winners = [i for i, v in enumerate(score) if v == top]
        for i, s in enumerate(pick):
            st = stats[s.name]
            st["g"] += 1
            st["score"].append(score[i])
            if i in winners:
                st["w"] += 1 / len(winners)
        if mid and max(range(n), key=lambda i: mid[i]) in winners:
            lead_wins += 1
        srt = sorted(score, reverse=True)
        margins.append(srt[0] - srt[1])
    out = {k: (v["w"] / v["g"], statistics.mean(v["score"])) for k, v in stats.items()}
    fair = 1 / n
    spread = statistics.pstdev([w for w, _ in out.values()]) / fair
    return out, dict(spread=spread, lead_wins=lead_wins / games, margin=statistics.median(margins))
