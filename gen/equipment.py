"""Equipment card faces: every machine, new and used sides."""
from common import esc, k, medfs

GROUND = '<path d="M0,146 C60,140 200,150 270,142 V164 H0 Z" fill="#8AA85E" stroke="#3B2A1E" stroke-width="2.4"/>'
S = 'stroke="#3B2A1E"'


def wheels(xs, y, r):
    return "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#3E3E3C" {S} stroke-width="2.6"/><circle cx="{x}" cy="{y}" r="{r // 3}" fill="#9A9A94" {S} stroke-width="2"/>' for x in xs)


def cab(x, y, w=40, h=40):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="#BFE0EA" {S} stroke-width="3.5"/><path d="M{x + 6},{y + 7} L{x + 18},{y + 7}" stroke="#FFFFFF" stroke-width="3" stroke-linecap="round"/>'


def draw(kind, col):
    o = [GROUND]
    if kind == "saw":
        o += [f'<rect x="96" y="104" width="78" height="44" rx="6" fill="#8A5E3A" {S} stroke-width="2.6"/>',
              f'<ellipse cx="135" cy="104" rx="39" ry="9" fill="#E6C894" {S} stroke-width="2.4"/>',
              f'<ellipse cx="135" cy="104" rx="22" ry="5" fill="none" stroke="#B08A55" stroke-width="1.8"/>',
              f'<rect x="146" y="80" width="80" height="14" rx="7" fill="#C9CDD0" {S} stroke-width="2.4"/>',
              f'<path d="M104,72 C104,66 108,62 114,62 H140 C146,62 150,66 150,72 V96 H104 Z" fill="#E0712B" {S} stroke-width="2.6"/>',
              f'<path d="M110,62 C110,50 136,50 136,62" fill="none" {S} stroke-width="5" stroke-linecap="round"/>',
              f'<path d="M30,140 C30,120 42,110 56,110 C70,110 82,120 82,140 Z" fill="#E0712B" {S} stroke-width="2.4"/><rect x="22" y="138" width="68" height="7" rx="3" fill="#E0712B" {S} stroke-width="2"/>',
              f'<rect x="196" y="112" width="30" height="36" rx="4" fill="#B3261E" {S} stroke-width="2.4"/><rect x="204" y="104" width="10" height="9" fill="#5A5A56" {S} stroke-width="2"/>']
    elif kind in ("sskid", "mskid", "bskid"):
        sc = {"sskid": 1.0, "mskid": 1.1, "bskid": 1.22}[kind]
        y0 = 146
        r = int(22 * sc)
        o += [f'<g transform="translate(135 {y0}) scale({sc}) translate(-135 -{y0})">',
              f'<rect x="80" y="98" width="70" height="26" rx="5" fill="{col}" {S} stroke-width="2.6"/>',
              f'<rect x="146" y="92" width="72" height="32" rx="6" fill="{col}" {S} stroke-width="2.6"/>',
              cab(102, 56, 44, 44),
              f'<rect x="186" y="78" width="7" height="16" fill="#5A5A56" {S} stroke-width="2"/>',
              f'<path d="M222,104 L236,104 L240,144 L222,144 Z" fill="#7C7C78" {S} stroke-width="2.4" stroke-linejoin="round"/>']
        if kind == "sskid":
            o.append(f'<path d="M74,120 L80,70 L92,70 L96,120" fill="none" {S} stroke-width="5" stroke-linejoin="round"/>')
        else:
            o.append(f'<path d="M84,100 L62,76 L46,92" fill="none" {S} stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>'
                     f'<path d="M84,100 L62,76 L46,92" fill="none" stroke="{col}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
                     f'<path d="M36,92 C36,112 44,124 52,128 M56,92 C56,112 50,124 42,130" fill="none" {S} stroke-width="5" stroke-linecap="round"/>')
        o.append(wheels([104, 196], 128, 22) + '</g>')
    elif kind in ("sfwd", "bfwd"):
        big = kind == "bfwd"
        o += [f'<rect x="20" y="96" width="130" height="18" rx="4" fill="{col}" {S} stroke-width="2.6"/>',
              f'<path d="M28,96 V58 M60,96 V58 M92,96 V58 M124,96 V58" {S} stroke-width="5"/>',
              f'<rect x="150" y="88" width="88" height="30" rx="6" fill="{col}" {S} stroke-width="2.6"/>',
              cab(186, 46, 44, 44),
              f'<path d="M160,88 L150,44 L112,40 L104,62" fill="none" {S} stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>',
              f'<path d="M160,88 L150,44 L112,40 L104,62" fill="none" stroke="{col}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>',
              f'<path d="M96,62 C96,76 104,82 110,84 M112,62 C112,76 104,82 98,86" fill="none" {S} stroke-width="4" stroke-linecap="round"/>',
              wheels([44, 84, 128] if big else [50, 110], 130, 18),
              wheels([176, 218], 132, 20)]
    elif kind == "bell":
        o += [f'<path d="M60,118 L80,74 L170,74 L196,118 Z" fill="{col}" {S} stroke-width="2.6" stroke-linejoin="round"/>',
              cab(96, 34, 50, 42),
              f'<rect x="196" y="70" width="22" height="64" rx="4" fill="#6E6E6A" {S} stroke-width="2.4"/>',
              f'<path d="M196,100 L176,96" {S} stroke-width="6"/>',
              f'<circle cx="207" cy="132" r="12" fill="#C9CDD0" {S} stroke-width="2.4"/>',
              wheels([70, 160], 124, 22), wheels([226], 140, 0) if False else "",
              f'<circle cx="118" cy="136" r="10" fill="#3E3E3C" {S} stroke-width="2.4"/>']
    elif kind in ("fb", "proc"):
        o += [f'<rect x="26" y="118" width="150" height="30" rx="15" fill="#4A4A48" {S} stroke-width="2.6"/>',
              "".join(f'<circle cx="{x}" cy="133" r="{8 if x in (42, 160) else 6}" fill="#7C7C78" {S} stroke-width="2"/>' for x in (42, 72, 101, 130, 160)),
              f'<rect x="44" y="92" width="112" height="28" rx="6" fill="{col}" {S} stroke-width="2.6"/>',
              f'<rect x="104" y="50" width="46" height="46" rx="6" fill="{col}" {S} stroke-width="2.6"/>', cab(111, 57, 32, 26),
              f'<path d="M60,92 L60,78 L72,78 L72,92" fill="#5A5A56" {S} stroke-width="2"/>']
        if kind == "fb":
            o += [f'<path d="M96,96 L150,30 L200,66" fill="none" {S} stroke-width="13" stroke-linecap="round" stroke-linejoin="round"/>',
                  f'<path d="M96,96 L150,30 L200,66" fill="none" stroke="{col}" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>',
                  f'<rect x="194" y="62" width="18" height="70" rx="4" fill="#6E6E6A" {S} stroke-width="2.4"/>',
                  f'<path d="M200,74 C214,72 224,76 226,84 M200,96 C214,94 224,98 226,106" {S} stroke-width="3.5" fill="none" stroke-linecap="round"/>',
                  f'<circle cx="210" cy="132" r="12" fill="#C9CDD0" {S} stroke-width="2.4"/>']
        else:
            o += [f'<path d="M96,96 L150,34 L214,52" fill="none" {S} stroke-width="13" stroke-linecap="round" stroke-linejoin="round"/>',
                  f'<path d="M96,96 L150,34 L214,52" fill="none" stroke="{col}" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>',
                  f'<rect x="200" y="52" width="40" height="34" rx="6" fill="#E0B04A" {S} stroke-width="2.4"/>',
                  f'<circle cx="208" cy="80" r="7" fill="#6E6E6A" {S} stroke-width="2"/><circle cx="232" cy="80" r="7" fill="#6E6E6A" {S} stroke-width="2"/>',
                  f'<rect x="214" y="86" width="5" height="30" fill="#C9CDD0" {S} stroke-width="1.8"/>']
    elif kind == "slash":
        o += [f'<rect x="20" y="104" width="200" height="16" rx="3" fill="#6E6E6A" {S} stroke-width="2.6"/>',
              wheels([46, 76], 132, 14),
              f'<path d="M30,104 V80 M70,104 V80 M110,104 V80 M150,104 V80" {S} stroke-width="5"/>',
              f'<path d="M30,82 H170" {S} stroke-width="3"/>',
              f'<rect x="168" y="60" width="54" height="44" rx="6" fill="{col}" {S} stroke-width="2.6"/>',
              cab(176, 66, 30, 24),
              f'<path d="M98,104 V62" {S} stroke-width="6"/>',
              f'<circle cx="98" cy="62" r="18" fill="#C9CDD0" {S} stroke-width="2.4"/>',
              f'<path d="M98,44 L101,50 M116,62 L110,65 M98,80 L95,74 M80,62 L86,59" {S} stroke-width="2"/>',
              f'<path d="M220,104 L246,104 L250,144 L226,144" fill="#7C7C78" {S} stroke-width="2.2"/>']
    return "".join(o)


RUST = ('<g fill="#8E5A2E" stroke="#3B2A1E" stroke-width="1.2"><circle cx="66" cy="104" r="4"/><circle cx="140" cy="110" r="3"/>'
        '<circle cx="176" cy="96" r="3.5"/><circle cx="90" cy="112" r="2.5"/></g>'
        '<rect x="118" y="98" width="24" height="7" fill="#B8C4C8" stroke="#3B2A1E" stroke-width="1.4" transform="rotate(-8 130 101)"/>')

# name, kind, slot, size, rate text, rate number, density mods, color, new(price,resale) or None, used(price,resale) or None, upkeep, fuel, note
MACHINES = [
    ("Chainsaw Crew", "saw", "FELL or BUCK", "small", "fell or buck", "2", "0/0/0", "#B4521C", (3, 1), None, 1, 0, "A second crew may take your other slot. Starts every game."),
    ("Bell Harvester", "bell", "FELL", "medium", "fell", "6", "−1/0/+1", "#B4521C", (60, 40), (40, 28), 2, 1, "Quick three-wheeler for selective cutting."),
    ("Feller-buncher", "fb", "FELL", "big", "fell", "10", "−3/0/+3", "#B4521C", (120, 80), (80, 56), 6, 1, "Built for plantations and clearcuts."),
    ("Processor", "proc", "FELL + BUCK", "big", "fells and bucks", "6", "−3/0/+3", "#B4521C", (140, 95), (95, 66), 6, 1, "One pass per tree: fills your fell and buck slots at full rate. Pair with a forwarder."),
    ("Small Cable Skidder", "sskid", "EXTRACT", "small", "extract", "2", "0/0/0", "#2E5F6B", None, (6, 3), 1, 0, "No longer built. Starts every game."),
    ("Medium Grapple Skidder", "mskid", "EXTRACT", "medium", "extract", "6", "−1/0/+1", "#2E5F6B", None, (15, 9), 2, 1, "No longer built: used only."),
    ("Big Grapple Skidder", "bskid", "EXTRACT", "big", "extract", "10", "−3/0/+3", "#2E5F6B", (55, 37), (37, 26), 5, 1, "Drags whole trees, fast."),
    ("Small Forwarder", "sfwd", "EXTRACT", "small", "extract", "4", "0/0/0", "#2E5F6B", (30, 20), (20, 14), 2, 1, "Low ground impact: works shut-down ground at full output (still −1 reputation). Needs in-woods bucking."),
    ("Big Forwarder", "bfwd", "EXTRACT", "big", "extract", "8", "−3/0/+3", "#2E5F6B", (80, 54), (54, 38), 6, 1, "Low ground impact: works shut-down ground at full output (still −1 reputation). Needs in-woods bucking."),
    ("Slasher", "slash", "BUCK", "big", "buck", "10", "no density effect", "#6B4E8A", (50, 34), (34, 24), 5, 1, "Bucks at the landing for skidder crews."),
]
BODY = {"saw": "#E0712B", "bell": "#E0B04A", "fb": "#D9A23A", "proc": "#E0B04A", "sskid": "#B3261E", "mskid": "#3F8A4A",
        "bskid": "#E0B04A", "sfwd": "#3F8A4A", "bfwd": "#E0B04A", "slash": "#B3261E"}
USED_BODY = {"fb": "#A98A4E", "proc": "#B8994E", "bell": "#B8994E", "bskid": "#B8994E", "bfwd": "#B8994E", "sfwd": "#5E7A50", "slash": "#8E3A30", "mskid": "#5E7A50", "sskid": "#8E3A30", "saw": "#E0712B"}


def face(m, side):
    name, kind, slot, size, rtext, rate, dm, ribc, new, used, upk, fuel, note = m
    price, resale = new if side == "new" else used
    col = BODY[kind] if side == "new" else USED_BODY[kind]
    art = draw(kind, col) + (RUST if side == "used" and kind != "saw" else "")
    bg = "#D7E8E2" if side == "new" else "#E4DECB"
    tag = {"new": "New", "used": "Used" if new else "Used only"}[side]
    if kind == "saw":
        tag = "Crew"
    lo, me, hi = (dm.split("/") + ["", ""])[:3] if "/" in dm else ("", "", "")
    dmrow = (f'<div style="width:100%;display:flex;gap:5px">'
             + "".join(f'<span style="flex:1;text-align:center;padding:3px 0;border-radius:7px;border:2px solid #3B2A1E;font-size:12px;font-weight:700;background:{"#3F6B3A;color:#FFF4DC" if (i == 2 and v.startswith("+")) else "#EEDDB8"}">{lab} {v}</span>'
                       for i, (lab, v) in enumerate([("Low", lo), ("Med", me), ("High", hi)]))
             + '</div>') if "/" in dm else '<div style="width:100%;text-align:center;font-size:12px;font-weight:700;padding:4px 0;border-radius:7px;border:2px solid #3B2A1E;background:#EEDDB8">Density: no effect on bucking</div>'
    slotbg = {"FELL": "#F2CFAF", "EXTRACT": "#CFE0E3", "BUCK": "#DCCFE8"}.get(slot.split()[0], "#F2CFAF")
    return f"""<div class="card" style="background:{'#F6EBD2' if side == 'new' else '#EFE2C4'}">
<div class="arq" style="background:{bg}"><svg width="270" height="164" viewBox="0 0 270 164" role="img" aria-label="{esc(name)}, {tag.lower()}, parked">{art}</svg></div>
<div class="med" style="left:10px;background:#FFC83D"><span class="mn" style="font-size:{medfs(k(price))}px">{k(price)}</span><span class="ml">PRICE</span></div>
<div class="med" style="right:10px;background:{slotbg};font-size:8.5px;font-weight:800;letter-spacing:.03em;text-align:center">{slot.replace(' or ', '<br>or ').replace(' + ', '<br>+ ')}</div>
<div class="rib" style="background:{ribc};margin-top:-18px;font-size:{15 if len(name) > 18 else 17}px">{esc(name)}</div>
<div class="lbl">{tag} · {size} machine</div>
<div style="display:flex;align-items:baseline;gap:6px"><span style="font-family:'Alegreya SC',serif;font-size:{30 if '+' in rate else 36}px;font-weight:800;line-height:1">{rate}</span><span style="font-size:13px;font-weight:700">loads/month · {rtext}</span></div>
{dmrow}
<div style="width:100%;display:flex;gap:5px">{''.join(f'<div style="flex:1;display:flex;flex-direction:column;align-items:center;background:#EEDDB8;border:2px solid #3B2A1E;border-radius:10px;padding:3px 0"><span style="font-family:Alegreya SC,serif;font-size:17px;font-weight:800;line-height:1.15">{k(v)}</span><span class="lbl">{l}</span></div>' for v, l in ((resale, 'Resale'), (upk, 'Upkeep'), (fuel, 'Fuel')))}</div>
<div class="fl" style="font-size:11px">{esc(note)}</div>
</div>"""


def faces():
    out = []
    for m in MACHINES:
        if m[8]:
            out.append(face(m, "new"))
        if m[9]:
            out.append(face(m, "used"))
    return out
