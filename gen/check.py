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
    return out


if __name__ == "__main__":
    p = problems()
    print("\n".join(p) if p else "Data looks fine.")
    sys.exit(1 if p else 0)
