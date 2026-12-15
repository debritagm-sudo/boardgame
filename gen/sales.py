"""60 timber sale cards: data + painted scenes."""
import os, random
from common import SPECIES, esc, k, medfs
from data import GAME, ROOT

GROUND = {"upland": "Upland", "wet": "Wet", "frozen": "Frozen only"}


def build():
    """Timber sale cards from data/game-data.json, in the shape card() expects."""
    cards = []
    for s in GAME["timberSales"]:
        t = GAME["saleTypes"][s["type"]]
        cards.append(dict(type=s["type"], label=t["name"], name=s["name"], logs=s["logs"], vol=sum(s["logs"].values()),
                          dens=s["density"], ground=GROUND[s["ground"]], deer=s["deerSeason"], rep=s["minReputation"],
                          term=s["term"], stump=s["stumpage"], bond=s["bond"], color=t["color"], flavor=s["flavor"],
                          sky=s["sky"], seed=s["artSeed"]))
    return cards


# ---------- scenes (270 x 172) ----------
def has_art(name):
    """True when art/<name>.jpg exists; build.py copies it into cards/art/."""
    return os.path.exists(os.path.join(ROOT, "art", name + ".jpg"))


def scene(c):
    if has_art(f'sale-{c["type"]}'):
        return f'<img src="art/sale-{c["type"]}.jpg" alt="{esc(c["label"])} scene" style="width:100%;height:100%;object-fit:cover;display:block">'
    r = random.Random(c["seed"])
    sky = c["sky"]
    t = c["type"]
    o = [f'<rect width="270" height="172" fill="{sky}"/>']
    if r.random() < 0.6:
        o.append(f'<circle cx="{r.randint(150, 240)}" cy="{r.randint(28, 50)}" r="16" fill="#F2C35B" stroke="#3B2A1E" stroke-width="2.4"/>')
    else:
        for _ in range(2):
            x, y = r.randint(20, 220), r.randint(18, 46)
            o.append(f'<path d="M{x},{y + 12} C{x - 6},{y + 2} {x + 8},{y - 6} {x + 14},{y + 2} C{x + 20},{y - 8} {x + 36},{y - 2} {x + 34},{y + 10} Z" fill="#FFFFFF" stroke="#3B2A1E" stroke-width="2"/>')
    if t == "pine":
        h1 = r.randint(66, 82)
        o.append(f'<path d="M0,{h1 + 14} C60,{h1 - 6} 120,{h1 + 2} 170,{h1 - 4} C210,{h1 - 8} 240,{h1 + 4} 270,{h1} V172 H0 Z" fill="#A9C27F" stroke="#3B2A1E" stroke-width="2.4"/>')
        o.append('<path d="M0,124 C70,108 150,118 270,104 V172 H0 Z" fill="#8AA85E" stroke="#3B2A1E" stroke-width="2.4"/>')
        o.append('<g opacity=".85">' + "".join(f'<use href="#pine" x="{x}" y="{h1 - 22 + r.randint(-3, 3)}" width="22" height="36"/>' for x in range(4, 262, 26)) + '</g>')
        o.append("".join(f'<use href="#pine" x="{x}" y="{78 + r.randint(-4, 2)}" width="32" height="52"/>' for x in range(-4, 262, 34)))
        o.append("".join(f'<use href="#pine" x="{x}" y="{104 + r.randint(-4, 4)}" width="42" height="68"/>' for x in range(14 + r.randint(-8, 8), 250, 48)))
    elif t == "swamp":
        o[0] = '<rect width="270" height="172" fill="#DCE7EC"/>'
        o.append('<path d="M0,96 C90,86 180,92 270,84 V172 H0 Z" fill="#F7F5EE" stroke="#3B2A1E" stroke-width="2.4"/>')
        px = r.randint(110, 160)
        o.append(f'<ellipse cx="{px}" cy="132" rx="{r.randint(80, 100)}" ry="22" fill="#B4D3E0" stroke="#3B2A1E" stroke-width="2.4"/>')
        o.append(f'<path d="M{px - 58},128 L{px - 30},122 M{px + 10},138 L{px + 56},130" stroke="#FFFFFF" stroke-width="3" stroke-linecap="round"/>')
        for x in sorted(r.sample(range(0, 250, 14), 6)):
            if px - 60 < x < px + 40:
                continue
            hh = r.randint(54, 78)
            o.append(f'<use href="#spruce" x="{x}" y="{106 - hh}" width="{hh // 3 + 2}" height="{hh}"/>')
        o.append('<g fill="#FFFFFF" stroke="#8FB0BD" stroke-width="1">' + "".join(f'<circle cx="{r.randint(5, 265)}" cy="{r.randint(8, 60)}" r="{r.choice([2, 2.5])}"/>' for _ in range(7)) + '</g>')
        o.append('<path d="M0,154 C40,150 80,160 120,156 C170,152 220,160 270,154 V172 H0 Z" fill="#E9EEF0" stroke="#3B2A1E" stroke-width="2"/>')
    elif t in ("mixed", "bottom", "sugar"):
        fall = r.random() < 0.35
        greens = ["#5E8440", "#6C9149", "#55783A", "#7C9A4B"]
        autumn = ["#C8642E", "#E09A2E", "#B9452A", "#D98A2E", "#6C9149"]
        h1 = r.randint(84, 100)
        o.append(f'<path d="M0,{h1} C80,{h1 - 14} 180,{h1 - 4} 270,{h1 - 10} V172 H0 Z" fill="#B9C07A" stroke="#3B2A1E" stroke-width="2.4"/>')
        if t == "bottom":
            o.append('<path d="M-10,150 C60,128 120,160 180,140 C220,126 250,136 280,128 L280,146 C250,154 220,146 180,158 C120,176 60,148 -10,168 Z" fill="#8FB8C8" stroke="#3B2A1E" stroke-width="2.2"/>')
        trees = sorted(r.sample(range(10, 260, 18), 9))
        for x in trees:
            y = h1 - r.randint(4, 14)
            rr = r.randint(14, 22)
            col = r.choice(autumn if fall else greens)
            if t == "sugar":
                col = r.choice(["#D98A2E", "#C8642E", "#E0B04A"]) if fall else r.choice(greens)
            o.append(f'<path d="M{x},{y + 34} V{y}" stroke="#3B2A1E" stroke-width="6" stroke-linecap="round"/><path d="M{x},{y + 34} V{y}" stroke="#6E4A2E" stroke-width="3" stroke-linecap="round"/>')
            o.append(f'<circle cx="{x}" cy="{y - rr // 2}" r="{rr}" fill="{col}" stroke="#3B2A1E" stroke-width="2.2"/>')
        if t == "sugar":
            o.append('<path d="' + " ".join(f"M{a},{h1 + 18} L{b},{h1 + 22}" for a, b in zip(trees, trees[1:])) + '" stroke="#2F7FC1" stroke-width="2.2" fill="none"/>')
            sx = r.choice([30, 200])
            o.append(f'<path d="M{sx},140 V118 L{sx + 22},104 L{sx + 44},118 V140 Z" fill="#B9452A" stroke="#3B2A1E" stroke-width="2.4" stroke-linejoin="round"/>'
                     f'<rect x="{sx + 14}" y="96" width="16" height="10" fill="#8E3B24" stroke="#3B2A1E" stroke-width="2"/>'
                     f'<path d="M{sx + 22},92 C{sx + 16},82 {sx + 28},76 {sx + 22},64" stroke="#FFFFFF" stroke-width="4" fill="none" stroke-linecap="round" opacity=".85"/>')
        if t == "mixed" and r.random() < 0.5:
            o.append('<path d="M120,172 C126,150 140,130 160,112" stroke="#C9A878" stroke-width="12" fill="none"/>')
        o.append('<rect y="160" width="270" height="12" fill="#8AA85E"/>')
    elif t == "walnut":
        h1 = r.randint(96, 108)
        o.append(f'<path d="M0,{h1} C80,{h1 - 12} 180,{h1 - 6} 270,{h1 - 14} V172 H0 Z" fill="#B9C07A" stroke="#3B2A1E" stroke-width="2.4"/>')
        cx = r.randint(100, 170)
        o.append(f'<path d="M{cx - 2},150 C{cx},120 {cx - 4},104 {cx - 12},92 M{cx + 2},150 C{cx + 4},118 {cx + 12},100 {cx + 26},88" stroke="#3B2A1E" stroke-width="12" stroke-linecap="round" fill="none"/>'
                 f'<path d="M{cx - 2},150 C{cx},120 {cx - 4},104 {cx - 12},92 M{cx + 2},150 C{cx + 4},118 {cx + 12},100 {cx + 26},88" stroke="#5A3A26" stroke-width="7" stroke-linecap="round" fill="none"/>')
        blobs = [(-44, -20, 26), (-10, -38, 32), (32, -30, 30), (60, -8, 20), (-64, 0, 16), (10, -8, 22)]
        o.append('<g stroke="#3B2A1E" stroke-width="2.4">' + "".join(f'<circle cx="{cx + dx}" cy="{100 + dy}" r="{rr}" fill="{r.choice(["#55783A", "#5E8440", "#6C9149"])}"/>' for dx, dy, rr in blobs) + '</g>')
        o.append('<g fill="#A9BF52" stroke="#3B2A1E" stroke-width="1.6">' + "".join(f'<circle cx="{cx + r.randint(-60, 60)}" cy="{r.randint(72, 108)}" r="4"/>' for _ in range(5)) + '</g>')
        if r.random() < 0.6:
            o.append('<g fill="#BDB3A0" stroke="#3B2A1E" stroke-width="2.2">' + "".join(f'<rect x="{x}" y="{r.choice([138, 140, 142])}" width="{r.randint(28, 40)}" height="{r.randint(18, 22)}" rx="8"/>' for x in range(-4, 270, 34)) + '</g>')
        else:
            o.append('<path d="M0,136 H270" stroke="#6E4A2E" stroke-width="2"/>' + "".join(f'<rect x="{x}" y="126" width="5" height="30" fill="#8A5E3A" stroke="#3B2A1E" stroke-width="1.6"/>' for x in range(10, 270, 40)))
        o.append('<rect y="158" width="270" height="14" fill="#8AA85E"/>')
    return f'<svg width="270" height="172" viewBox="0 0 270 172" role="img" aria-label="{esc(c["label"])} scene">' + "".join(o) + '</svg>'


SEASON_BG = [(s["name"], s["icon"], s["color"]) for s in GAME["seasons"]]


def card(c):
    frozen = c["ground"] == "Frozen only"
    seasons = []
    for nm, sym, bg in SEASON_BG:
        off = frozen and nm != "Winter"
        dash = ";border-style:dashed" if (nm == "Fall" and c["deer"]) else ""
        style = f"background:{'#D8D0BE' if off else bg}{';opacity:.45' if off else ''}{dash}"
        seasons.append(f'<span class="sb" style="{style}"><svg width="16" height="16" aria-label="{nm}"><use href="#{sym}" width="16" height="16"/></svg></span>')
    chips = []
    for sp in ("wal", "map", "oak"):
        n = c["logs"].get(sp)
        if n:
            chips.append(f'<span class="ch"><svg width="16" height="16" fill="{SPECIES[sp][1]}"><use href="#hlog" width="16" height="16"/></svg>{n} {SPECIES[sp][0].split()[-1].lower()}</span>')
    sw = c["logs"].get("sw", 0)
    if sw:
        b, s = divmod(sw, 5)
        if b:
            chips.append(f'<span class="ch"><svg width="24" height="20"><use href="#bundle" width="24" height="20"/></svg>×{b}</span>')
        if s:
            chips.append(f'<span class="ch"><svg width="10" height="20"><use href="#stick" width="10" height="20"/></svg>×{s}</span>')
    dens = {"H": "▲▲▲", "M": "▲▲△", "L": "▲△△"}[c["dens"]]
    foot = esc(c["flavor"])
    extras = []
    if c["deer"]:
        extras.append("Deer season: no work Nov–Dec.")
    footer = f'<div class="fl">{" ".join(extras)} {foot}</div>' if not c["rep"] else \
        f'<div class="fl" style="display:flex;gap:6px;align-items:center;justify-content:center"><span>{" ".join(extras) or foot}</span><span class="badge">Rep {c["rep"]}+</span></div>'
    return f"""<div class="card">
<div class="art">{scene(c)}</div>
<div class="med" style="left:10px;background:#FFC83D"><span class="mn" style="font-size:{medfs(k(c['stump']))}px">{k(c['stump'])}</span><span class="ml">STUMPAGE</span></div>
<div class="med" style="right:10px;background:#F6EBD2"><span class="mn">{c['term']}</span><span class="ml">SEASONS</span></div>
<div class="rib" style="background:{c['color']}{';font-size:14px' if len(c['name']) > 20 else ''}">{esc(c['name'])}</div>
<div class="lbl">{c['label']} · bond {k(c['bond'])}</div>
<div style="width:100%;display:flex;justify-content:space-between;align-items:center;padding:2px 4px;box-sizing:border-box"><div style="display:flex;gap:8px;font-size:12px;font-weight:700"><span>Density {dens}</span><span>{c['ground']}</span></div><div style="display:flex;gap:4px">{''.join(seasons)}</div></div>
<div class="vb"><div class="lbl">Volume · {c['vol']} loads</div><div style="display:flex;flex-wrap:wrap;align-items:center;row-gap:2px">{''.join(chips)}</div></div>
{footer}
</div>"""
