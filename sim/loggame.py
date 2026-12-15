"""Rough simulator for the Northeast logging game (first-pass numbers).

Simplifications: no reputation effects, no contract deadlines/bonds, no events
beyond small random price noise, equipment always available, bots follow fixed
upgrade plans. Purpose: compare price scales, not to model the final game.
"""
import random, statistics, sys

SEASONS = ["spring", "summer", "fall", "winter"] * 2  # 8 rounds

# chance a month is workable, by season and ground type
WORKABLE = {
    "spring": {"upland": 0.45, "wet": 0.10, "frozen": 0.0},
    "summer": {"upland": 0.90, "wet": 0.55, "frozen": 0.0},
    "fall":   {"upland": 0.85, "wet": 0.45, "frozen": 0.0},
    "winter": {"upland": 0.90, "wet": 0.80, "frozen": 0.75},  # frozen fails = January thaw
}

PRICE = {"sw": 3, "oak": 6, "map": 8, "wal": 16}
STUMP = {"sw": 1, "oak": 3, "map": 4, "wal": 8}
HARDWOOD = ("oak", "map", "wal")

# sale templates: (name, weight, volume range, mix, density, ground, deer restricted chance)
SALE_TYPES = [
    ("pine plantation", 3, (30, 45), {"sw": 1.0}, "H", "upland", 0.0),
    ("swamp softwood", 1, (20, 30), {"sw": 0.8, "map": 0.2}, "H", "frozen", 0.0),
    ("mixed hardwood", 4, (12, 20), {"map": .4, "oak": .4, "sw": .2}, "M", "upland", 0.3),
    ("bottomland hardwood", 2, (12, 18), {"oak": .5, "map": .3, "sw": .2}, "M", "wet", 0.3),
    ("maple sugarbush", 2, (8, 14), {"map": .8, "oak": .2}, "M", "upland", 0.5),
    ("walnut job", 1, (5, 8), {"wal": .7, "oak": .3}, "L", "upland", 0.5),
]

DENS = {"s": {"L": 0, "M": 0, "H": 0}, "m": {"L": -1, "M": 0, "H": 1}, "b": {"L": -3, "M": 0, "H": 3}}


RATE_MULT = 1.0
PROC_FULL = False
RATE_OVERRIDE = {}

def make_machines(scale):
    """scale: dict name -> (price, resale, upkeep, fuel). rates/size fixed."""
    base = {
        "saw":   ("s", {"fell": 2, "buck": 2}),
        "sskid": ("s", {"ext": 2}),
        "mskid": ("m", {"ext": 6}),
        "sfwd":  ("s", {"ext": 4}),
        "bfwd":  ("b", {"ext": 8}),
        "bskid": ("b", {"ext": 10}),
        "bell":  ("m", {"fell": 4}),
        "proc":  ("b", {"fell": 6, "buck": 6}),
        "fb":    ("b", {"fell": 10}),
        "slash": ("b", {"buck": 10}),
        "none":  ("s", {}),
    }
    out = {}
    for k, (size, rates) in base.items():
        p, r, u, f = scale.get(k, (0, 0, 0, 0))
        rates = {pp: v * RATE_MULT for pp, v in RATE_OVERRIDE.get(k, rates).items()}
        out[k] = dict(size=size, rates=dict(rates), price=p, resale=r, upkeep=u, fuel=f)
    return out


def new_sale(rng):
    w = [t[1] for t in SALE_TYPES]
    name, _, (lo, hi), mix, dens, ground, deer = rng.choices(SALE_TYPES, w)[0]
    vol = rng.randint(lo, hi)
    logs = {}
    rem = vol
    items = list(mix.items())
    for i, (sp, f) in enumerate(items):
        n = rem if i == len(items) - 1 else round(vol * f)
        n = min(n, rem)
        if n > 0:
            logs[sp] = n
        rem -= n
    cost = sum(STUMP[s] * n for s, n in logs.items())
    return dict(name=name, logs=logs, dens=dens, ground=ground,
                deer=rng.random() < deer, cost=cost)


class Player:
    def __init__(self, name, plan, prefer, machines, cash):
        self.name, self.plan, self.prefer = name, list(plan), prefer
        self.M = machines
        # slots: fell, ext, buck ; starter = saw(fell), sskid, saw(buck)
        self.slots = {"fell": "saw", "ext": "sskid", "buck": "saw"}
        self.cash = cash
        self.loans = 0
        self.backlog = []   # sales held, first = active
        self.decked = {s: 0 for s in PRICE}
        self.harvested = 0
        self.spec = 0
        self.ledger = {}
        self.rep = 5
        self.push = PUSH.get(name.split(' (')[0], 'never')

    def book(self, cat, amt):
        self.ledger[cat] = self.ledger.get(cat, 0) + amt

    def rate(self, sale):
        d = sale["dens"]
        tot = {"fell": 0, "ext": 0, "buck": 0}
        f, e, b = self.slots["fell"], self.slots["ext"], self.slots["buck"]
        # processor in fell slot splits: covers buck too if buck slot weak
        for slot, m in self.slots.items():
            if m is None or m == "none":
                continue
            mm = self.M[m]
            if m == "proc" and PROC_FULL:
                tot["fell"] += max(1, mm["rates"]["fell"] + DENS["b"][d])
                tot["buck"] = max(tot["buck"], mm["rates"]["buck"])
                continue
            if m == "proc":
                share_f = 0.67 if b else 0.5
                tot["fell"] += max(1, mm["rates"]["fell"] * share_f + DENS["b"][d] * share_f)
                tot["buck"] += mm["rates"]["buck"] * (1 - share_f)
                continue
            v = mm["rates"][slot if slot != "ext" else "ext"]
            if slot != "buck":
                v = max(1, v + DENS[mm["size"]][d])
            tot[slot] += v
        if PROC_FULL and self.slots["fell"] == "proc":
            tot["buck"] = max(tot["buck"], self.M["proc"]["rates"]["buck"])
        return min(tot.values())

    def upkeep(self):
        return sum(self.M[m]["upkeep"] for m in self.slots.values() if m)

    def fuel(self):
        return sum(self.M[m]["fuel"] for m in self.slots.values() if m)

    def resale_value(self):
        return sum(self.M[m]["resale"] for m in self.slots.values() if m)

    def backlog_volume(self):
        return sum(sum(s["logs"].values()) for s in self.backlog)

    def pay(self, amt, loan_rate_unit):
        self.cash -= amt
        while self.cash < 0:
            self.cash += 10
            self.loans += 1

    def score(self):
        return self.cash + self.resale_value() - 10 * self.loans


PUSH = {'Small': 'never', 'Mid': 'keep4', 'CTL': 'keep4', 'Big': 'cash'}
PREMIUM = ('walnut job', 'maple sugarbush')


def eligible(p, s, cfg):
    return not (cfg.get('rep') and s['name'] in PREMIUM and p.rep < cfg.get('premium_rep', 4))


def sale_value(p, sale):
    """expected profit per month a bot assigns to a sale (for picking)."""
    vol = sum(sale["logs"].values())
    gross = sum((PRICE[s]) * n for s, n in sale["logs"].items())
    margin = (gross - sale["cost"]) / vol
    r = p.rate(sale)
    v = r * margin
    if p.prefer == "value":
        v = margin * 2 + r * margin * 0.5
    if sale["ground"] == "frozen":
        v *= 0.7
    if sale["ground"] == "wet":
        v *= 0.8
    return v


def play(strategies, machines, cfg, rng):
    n = len(strategies)
    players = [Player(nm, plan, pref, machines, cfg["start_cash"]) for nm, plan, pref in strategies]
    mk = cfg["market"] if not isinstance(cfg["market"], dict) else cfg["market"][n]
    cfg = dict(cfg, market=mk)
    deck_market = [new_sale(rng) for _ in range(cfg["market"])]
    hw_slots_base = cfg["hw_slots"][n]
    sw_slots_base = cfg["sw_slots"][n]
    yard_hw = yard_sw = 0
    order = list(range(n))
    for rnd, season in enumerate(SEASONS):
        if rnd == 0:
            rng.shuffle(order)
        elif cfg.get('rep') and cfg.get('order', 'rep') == 'rep':
            order = sorted(order, key=lambda i: (-players[i].rep, order.index(i)))
        else:
            order.append(order.pop(0))
        # price noise (market events)
        price = dict(PRICE)
        for s in price:
            price[s] += rng.choice([-1, 0, 0, 0, 1]) if s != "wal" else rng.choice([-2, 0, 0, 2])
        # refresh market
        deck_market = deck_market[2:] + [new_sale(rng) for _ in range(2)]
        while len(deck_market) < cfg["market"]:
            deck_market.append(new_sale(rng))
        # ---- actions: 3 each, one at a time
        for _ in range(cfg["actions"]):
            for i in order:
                p = players[i]
                late = rnd >= cfg["stop_invest"]
                # upgrade?
                if p.plan and not late:
                    slot, mach = p.plan[0]
                    price_m = machines[mach]["price"]
                    can = p.cash + 10 * max(0, cfg["max_loans"] - p.loans)
                    if price_m <= can and (p.cash >= price_m or cfg["borrow_to_buy"]):
                        old = p.slots[slot]
                        if old:
                            p.cash += machines[old]["resale"]
                        p.pay(price_m, cfg); p.book('equipment', -price_m + (machines[old]['resale'] if old else 0))
                        p.slots[slot] = mach
                        p.plan.pop(0)
                        continue
                # sales: keep ~2 seasons of work
                need = p.rate({"dens": "M"}) * 3 * cfg["backlog_seasons"]
                if p.backlog_volume() < need and rnd < 7:
                    cands = [s for s in deck_market if eligible(p, s, cfg)]
                    best = max(cands, key=lambda s: sale_value(p, s)) if cands else None
                    if best and sale_value(p, best) > 0 and p.cash + 10 * max(0, cfg["max_loans"] - p.loans) >= best["cost"]:
                        deck_market.remove(best)
                        deck_market.append(new_sale(rng))
                        p.pay(best["cost"], cfg); p.book('stumpage', -best['cost'])
                        p.backlog.append(best)
                        continue
                    # scout: draw 3 keep best
                    draws = [d for d in (new_sale(rng) for _ in range(3)) if eligible(p, d, cfg)]
                    if not draws:
                        continue
                    best = max(draws, key=lambda s: sale_value(p, s))
                    if p.cash + 10 * max(0, cfg["max_loans"] - p.loans) >= best["cost"]:
                        p.pay(best["cost"], cfg); p.book('stumpage', -best['cost'])
                        p.backlog.append(best)
        # ---- production
        hw_slots = max(0, hw_slots_base - (cfg["quota_cut"] if yard_hw > hw_slots_base * cfg["quota_thresh"] else 0))
        sw_slots = max(0, sw_slots_base - (cfg["quota_cut_sw"] if yard_sw > sw_slots_base * cfg["quota_thresh"] else 0))
        hw_this = sw_this = 0
        weather = []
        for m in range(3):
            weather.append({g: rng.random() < WORKABLE[season][g] for g in ("upland", "wet", "frozen")})
        for m in range(3):
            for i in order:
                p = players[i]
                worked = False
                # pick first workable sale in backlog (crew can switch at month start)
                for s in p.backlog:
                    if not weather[m][s["ground"]]:
                        continue
                    if season == "fall" and s["deer"] and m >= 1:
                        continue
                    r = int(p.rate(s))
                    take = r
                    for sp in sorted(s["logs"], key=lambda k: -PRICE[k]):
                        k = min(take, s["logs"][sp])
                        s["logs"][sp] -= k
                        p.decked[sp] += k
                        p.harvested += k
                        if sp in ("wal", "map"):
                            p.spec += k
                        take -= k
                    s["logs"] = {k: v for k, v in s["logs"].items() if v > 0}
                    if not s["logs"]:
                        p.backlog.remove(s)
                        if cfg.get('rep') and cfg.get('rep_gain', 'sale') == 'sale':
                            p.rep = min(10, p.rep + 1)
                    worked = True
                    break
                if not worked and cfg.get('rep') and p.push != 'never':
                    fwd = p.slots['ext'] in ('sfwd', 'bfwd')
                    pushable = [s for s in p.backlog if not (s['ground'] == 'frozen' and season != 'winter')
                                and not (season == 'fall' and s['deer'] and m >= 1)]
                    go = bool(pushable) and (fwd or (p.push == 'cash' and p.cash < cfg.get('push_cash', 15)) or p.push == 'always'
                                             or (p.push == 'keep4' and p.rep - 1 >= 4))
                    if go:
                        s = pushable[0]
                        take = max(1, int(p.rate(s) * 0.5))
                        for sp in sorted(s['logs'], key=lambda k: -PRICE[k]):
                            k = min(take, s['logs'][sp])
                            s['logs'][sp] -= k; p.decked[sp] += k; p.harvested += k
                            if sp in ('wal', 'map'):
                                p.spec += k
                            take -= k
                        s['logs'] = {k: v for k, v in s['logs'].items() if v > 0}
                        if not s['logs']:
                            p.backlog.remove(s)
                        if not fwd:
                            p.rep = max(0, p.rep - 1)
                        p.book('pushed_months', 1); p.pushed_this_season = True
                        worked = True
                if worked:
                    p.pay(p.fuel(), cfg); p.book('fuel', -p.fuel()); p.book('months_worked', 1)
            # deliveries in turn order (or rotating, independent of reputation)
            dorder = order if cfg.get('delivery_order', 'turn') == 'turn' else [(rnd + m + j) % n for j in range(n)]
            for i in dorder:
                p = players[i]
                for sp in sorted(HARDWOOD, key=lambda k: -price[k]):
                    k = min(p.decked[sp], max(0, hw_slots - hw_this))
                    p.decked[sp] -= k
                    hw_this += k
                    p.cash += k * price[sp]; p.book('revenue', k * price[sp])
                k = min(p.decked["sw"], max(0, sw_slots - sw_this))
                p.decked["sw"] -= k
                sw_this += k
                p.cash += k * price["sw"]; p.book('revenue', k * price['sw'])
        yard_hw = hw_this + (weather_goodness := sum(w["upland"] for w in weather)) * 0  # deliveries drive yard
        yard_sw = sw_this
        # ---- upkeep
        for p in players:
            if cfg.get('rep') and cfg.get('rep_gain') == 'clean' and not getattr(p, 'pushed_this_season', False):
                p.rep = min(10, p.rep + 1)
            p.pushed_this_season = False
            p.pay(p.upkeep() + p.loans * cfg["interest"], cfg); p.book('upkeep', -p.upkeep()); p.book('interest', -p.loans * cfg['interest'])
            # repay loans when flush, late game
            while p.loans and p.cash >= 10 + cfg["cash_buffer"]:
                p.cash -= 10
                p.loans -= 1
    # end awards (3 of them, simple): most harvested, most specialty, (rep skipped)
    res = {p.name: p.score() for p in players}
    awards = [("harvested", cfg["award"]), ("spec", cfg["award"])] + ([("rep", cfg["award"])] if cfg.get('rep') else [])
    for key, bonus in awards:
        best = max(getattr(p, key) for p in players)
        for p in players:
            if getattr(p, key) == best:
                res[p.name] += bonus
    return res, players


STRATS = {
    # name: (upgrade plan [(slot, machine)], sale preference)
    "Small (stay hand crew)": ([("ext", "mskid")], "value"),
    "Mid (Bell + slasher)": ([("buck", "slash"), ("fell", "bell"), ("ext", "mskid")], "rate"),
    "CTL (processor + fwd)": ([("fell", "proc"), ("ext", "bfwd")], "rate"),
    "Big (buncher system)": ([("buck", "slash"), ("ext", "bskid"), ("fell", "fb")], "rate"),
}


def run(scale, cfg, ngames=3000, seed=1):
    machines = make_machines(scale)
    rng = random.Random(seed)
    names = list(STRATS)
    out = {}
    for n in (2, 4):
        totals = {k: [] for k in names}
        wins = {k: 0 for k in names}
        games = 0
        for g in range(ngames):
            pick = names if n == 4 else rng.sample(names, 2)
            strats = [(k, *STRATS[k]) for k in pick]
            res, _ = play(strats, machines, cfg, rng)
            games += 1
            for k, v in res.items():
                totals[k].append(v)
            top = max(res.values())
            winners = [k for k, v in res.items() if v == top]
            for k in winners:
                wins[k] += 1 / len(winners)
        out[n] = {k: (statistics.mean(totals[k]), statistics.pstdev(totals[k]),
                      wins[k] / len(totals[k]) if totals[k] else 0) for k in names}
    return out


BASE_CFG = dict(start_cash=40, market=4, actions=3, max_loans=20, borrow_to_buy=True,
                hw_slots={2: 14, 4: 24}, sw_slots={2: 60, 4: 100}, quota_thresh=0.9,
                quota_cut=4, quota_cut_sw=15, interest=1, cash_buffer=10, award=10,
                backlog_seasons=1.5, stop_invest=5)

# price, resale, upkeep/season, fuel/working month
COMPRESSED = {
    "saw": (3, 1, 2, 0), "sskid": (6, 3, 1, 0), "mskid": (12, 6, 2, 1), "sfwd": (12, 9, 2, 1),
    "bfwd": (26, 19, 4, 2), "bskid": (20, 15, 3, 2), "bell": (14, 10, 2, 1),
    "proc": (30, 22, 4, 2), "fb": (27, 20, 4, 2), "slash": (17, 12, 3, 2),
}
# anchored to Gabe's ratio: new feller-buncher = 20x used small skidder (6 -> 120);
# bots buy used where it exists, so used prices ~ 2/3 of new
REALISTIC = {
    "saw": (3, 1, 2, 0), "sskid": (6, 3, 1, 0), "mskid": (15, 9, 2, 1), "sfwd": (20, 14, 2, 1),
    "bfwd": (54, 38, 4, 2), "bskid": (37, 26, 3, 2), "bell": (24, 17, 2, 1),
    "proc": (95, 66, 4, 2), "fb": (80, 56, 4, 2), "slash": (34, 24, 3, 2),
}

if __name__ == "__main__":
    for label, sc in (("compressed", COMPRESSED), ("realistic", REALISTIC)):
        r = run(sc, BASE_CFG, 1000)
        print(label)
        for n in (2, 4):
            for k, (m, sd, w) in r[n].items():
                print(f"  {n}p {k:26} mean {m:6.0f} sd {sd:5.0f} win {w:5.1%}")
