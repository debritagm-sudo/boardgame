"""Checks data/game-data.json and data/rules-config.json for mistakes that would
break the cards or the game (an unknown species, a missing upkeep number...).

Run on its own with:  python3 gen/check.py
build.py runs it first and stops with a plain message if something is wrong.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from data import GAME, RULES


def problems():
    out = []
    species = set(GAME["species"])
    machines = {m["id"] for m in GAME["machines"]}
    seasons = {s["id"] for s in GAME["seasons"]}
    ids = set()
    for s in GAME["timberSales"]:
        where = f'timber sale {s.get("id")} ({s.get("name")})'
        if s["id"] in ids:
            out.append(f"{where}: id is used twice")
        ids.add(s["id"])
        if s["type"] not in GAME["saleTypes"]:
            out.append(f'{where}: type "{s["type"]}" is not in saleTypes')
        for sp in s["logs"]:
            if sp not in species:
                out.append(f'{where}: species "{sp}" is not in species')
        if s["density"] not in ("L", "M", "H"):
            out.append(f"{where}: density must be L, M or H")
        if s["ground"] not in ("upland", "wet", "frozen"):
            out.append(f"{where}: ground must be upland, wet or frozen")
    for m in GAME["machines"]:
        if m["id"] not in RULES["upkeepPerSeason"]:
            out.append(f'machine {m["id"]}: no upkeep in rules-config.json upkeepPerSeason')
        if not m["new"] and not m["used"]:
            out.append(f'machine {m["id"]}: needs a new side, a used side, or both')
        for p in m["processes"]:
            if p not in ("fell", "extract", "buck"):
                out.append(f'machine {m["id"]}: process "{p}" must be fell, extract or buck')
    for slot, mid in RULES["startingCrew"].items():
        if mid not in machines:
            out.append(f'rules-config startingCrew {slot}: "{mid}" is not a machine id')
    for w in GAME["weather"]:
        if w["season"] not in seasons:
            out.append(f'weather {w["title"]}: season "{w["season"]}" unknown')
        for g in ("upland", "wet", "frozen"):
            if w[g] not in ("work", "shut", "closed"):
                out.append(f'weather {w["title"]}: {g} must be work, shut or closed')
    for m in GAME["mills"]:
        for sp in m["prices"]:
            if sp not in species:
                out.append(f'mill {m["name"]}: species "{sp}" is not in species')
    for n in ("2", "3", "4"):
        if n not in RULES["millsByPlayerCount"]:
            out.append(f"rules-config millsByPlayerCount: missing {n} players")
    out += money_problems()
    return out


def money_problems():
    """Money is counted in whole coins ($1k), so every money number must be whole."""
    out = []

    def whole(v, where):
        if isinstance(v, (int, float)) and not isinstance(v, bool) and v != int(v):
            out.append(f"{where}: {v} is not a whole coin (money must be whole numbers of $1k)")

    for key in ("startingCash",):
        whole(RULES[key], f"rules-config {key}")
    for key, v in RULES["loans"].items():
        whole(v, f"rules-config loans {key}")
    for key, v in RULES["upkeepPerSeason"].items():
        whole(v, f"rules-config upkeepPerSeason {key}")
    whole(RULES["contracts"]["extensionFee"], "rules-config contracts extensionFee")
    for key in ("noteSize", "interestPerSeason"):
        whole(RULES["equipmentFinancing"][key], f"rules-config equipmentFinancing {key}")
    whole(RULES["dealerOrder"]["premium"], "rules-config dealerOrder premium")
    whole(RULES["awards"]["points"], "rules-config awards points")
    for s in GAME["timberSales"]:
        whole(s["stumpage"], f'timber sale {s["id"]} stumpage')
        whole(s["bond"], f'timber sale {s["id"]} bond')
    for sp, v in GAME["species"].items():
        whole(v["stumpagePerLoad"], f"species {sp} stumpagePerLoad")
    for m in GAME["machines"]:
        whole(m["fuelPerMonth"], f'machine {m["id"]} fuelPerMonth')
        for side in ("new", "used"):
            for key, v in (m[side] or {}).items():
                whole(v, f'machine {m["id"]} {side} {key}')
    for m in GAME["mills"]:
        for sp, v in m["prices"].items():
            whole(v, f'mill {m["name"]} price for {sp}')
        whole(m.get("bundleBonus", 0), f'mill {m["name"]} bundleBonus')
    for e in GAME["marketEvents"] + GAME["marketConditions"]:
        whole(e["effect"].get("amount", 0), f'{e["title"]} effect amount')
    return out


if __name__ == "__main__":
    p = problems()
    print("\n".join(p) if p else "Data looks fine.")
    sys.exit(1 if p else 0)
