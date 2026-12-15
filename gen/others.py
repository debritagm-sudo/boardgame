"""Weather types, market events, market conditions, awards, mills, player aid."""
from common import esc, k

S = 'stroke="#3B2A1E"'

# ---------------- weather ----------------
def wscene(kind):
    o = []
    if kind == "mud":
        o += ['<rect width="196" height="104" fill="#CFC8B8"/>', f'<path d="M0,52 C60,46 130,54 196,48 V104 H0 Z" fill="#7A5C3A" {S} stroke-width="2.2"/>',
              '<path d="M40,104 C60,80 80,64 100,54 M96,104 C104,82 112,66 120,54" stroke="#4E3A24" stroke-width="5" fill="none" stroke-linecap="round"/>',
              f'<g fill="#A9C0C6" {S} stroke-width="1.8"><ellipse cx="70" cy="86" rx="16" ry="5"/><ellipse cx="150" cy="74" rx="20" ry="6"/></g>',
              f'<rect x="150" y="20" width="4" height="40" fill="#7A5A44" {S} stroke-width="1.6"/><rect x="132" y="12" width="40" height="18" rx="2" fill="#F6EBD2" {S} stroke-width="2"/>',
              '<text x="152" y="25" text-anchor="middle" font-family="Alegreya Sans, sans-serif" font-weight="700" font-size="9" fill="#B3261E">POSTED</text>']
    elif kind == "drying":
        o += ['<rect width="196" height="104" fill="#D9E6D3"/>', f'<circle cx="160" cy="26" r="13" fill="#F2C35B" {S} stroke-width="2"/>',
              f'<path d="M100,30 C98,20 112,16 118,22 C124,12 140,14 140,26 C150,26 150,36 142,36 H104 C96,36 96,30 100,30 Z" fill="#FFFFFF" {S} stroke-width="2"/>',
              f'<path d="M0,64 C60,58 130,66 196,60 V104 H0 Z" fill="#9A8A5A" {S} stroke-width="2.2"/>',
              f'<path d="M0,84 C60,78 130,90 196,82 V104 H0 Z" fill="#8FB25A" {S} stroke-width="2"/>',
              f'<ellipse cx="90" cy="76" rx="18" ry="4" fill="#A9C0C6" {S} stroke-width="1.6"/>',
              ''.join(f'<path d="M{x},64 V44" {S} stroke-width="3"/><g fill="#B7D98C" {S} stroke-width="1.2"><circle cx="{x - 4}" cy="44" r="4"/><circle cx="{x + 4}" cy="40" r="4"/></g>' for x in (24, 54, 176))]
    elif kind == "earlydry":
        o += ['<rect width="196" height="104" fill="#CFE3DC"/>', f'<circle cx="150" cy="28" r="15" fill="#F2B33D" {S} stroke-width="2.2"/>',
              f'<path d="M0,64 C60,56 130,66 196,58 V104 H0 Z" fill="#A9C27F" {S} stroke-width="2.2"/>',
              ''.join(f'<path d="M{x},66 V40" {S} stroke-width="3"/><circle cx="{x}" cy="36" r="10" fill="#B7D98C" {S} stroke-width="1.8"/>' for x in (24, 60, 100))]
    elif kind == "dry":
        o += ['<rect width="196" height="104" fill="#F6E2A6"/>', f'<circle cx="98" cy="36" r="17" fill="#F2B33D" {S} stroke-width="2.4"/>',
              f'<g {S} stroke-width="2.2" stroke-linecap="round"><path d="M98,6 V14 M98,58 V66 M68,36 H76 M120,36 H128 M77,15 L83,21 M113,51 L119,57 M77,57 L83,51 M113,21 L119,15"/></g>',
              f'<path d="M0,74 C60,68 140,76 196,70 V104 H0 Z" fill="#C6B868" {S} stroke-width="2.2"/>',
              f'<g fill="#3F6B3A" {S} stroke-width="1.6"><path d="M8,74 L18,44 L28,74 Z"/><path d="M168,72 L178,40 L188,72 Z"/></g>']
    elif kind == "storm":
        o += ['<rect width="196" height="104" fill="#8E9AA0"/>',
              f'<path d="M20,34 C18,20 38,14 46,22 C54,8 80,10 82,26 C96,24 100,38 92,44 H26 C14,44 12,36 20,34 Z" fill="#5E6A70" {S} stroke-width="2"/>',
              f'<path d="M110,28 C108,14 128,8 136,16 C144,2 170,4 172,20 C186,18 190,32 182,38 H116 C104,38 102,30 110,28 Z" fill="#6E7A80" {S} stroke-width="2"/>',
              f'<path d="M60,44 L50,62 L60,62 L48,84" fill="none" stroke="#FFC83D" stroke-width="4" stroke-linejoin="round"/>',
              '<g stroke="#C9D6E0" stroke-width="2" stroke-linecap="round"><path d="M130,44 L124,56 M150,42 L144,54 M170,40 L164,52 M110,46 L104,58"/></g>',
              f'<path d="M0,82 C70,76 130,84 196,78 V104 H0 Z" fill="#6E8A4E" {S} stroke-width="2.2"/>']
    elif kind == "washout":
        o += ['<rect width="196" height="104" fill="#9AA6AC"/>', '<g stroke="#4F6F80" stroke-width="2" stroke-linecap="round"><path d="M20,10 L12,26 M50,8 L42,24 M90,12 L82,28 M130,8 L122,24 M170,10 L162,26"/></g>',
              f'<path d="M0,56 C60,50 130,58 196,52 V104 H0 Z" fill="#7A5C3A" {S} stroke-width="2.2"/>',
              f'<path d="M-4,74 C40,62 90,86 140,70 C170,62 186,70 200,66 V92 C170,98 140,86 100,96 C60,106 30,88 -4,96 Z" fill="#8FB8C8" {S} stroke-width="2.2"/>',
              f'<rect x="84" y="64" width="26" height="14" rx="7" fill="#9A9A94" {S} stroke-width="2"/>',
              '<path d="M60,80 C70,76 80,84 90,80 M120,78 C130,74 140,82 150,78" stroke="#FFFFFF" stroke-width="2.4" fill="none"/>']
    elif kind == "clear":
        o += ['<rect width="196" height="104" fill="#BFD9E8"/>', f'<circle cx="160" cy="24" r="12" fill="#F2C35B" {S} stroke-width="2"/>',
              f'<path d="M0,70 C60,62 130,72 196,64 V104 H0 Z" fill="#A9B86A" {S} stroke-width="2.2"/>',
              ''.join(f'<path d="M{x},74 V52" {S} stroke-width="3.4"/><circle cx="{x}" cy="{44 + (i % 2) * 4}" r="{12 + (i % 3) * 2}" fill="{c}" {S} stroke-width="1.8"/>'
                      for i, (x, c) in enumerate([(20, "#C8642E"), (52, "#E09A2E"), (88, "#B9452A"), (124, "#E0B04A"), (178, "#D98A2E")]))]
    elif kind == "rain":
        o += ['<rect width="196" height="104" fill="#B9C3C4"/>',
              f'<path d="M20,30 C18,18 36,12 44,20 C50,8 72,10 74,24 C86,22 92,34 84,40 H24 C14,40 12,32 20,30 Z" fill="#8E9A9C" {S} stroke-width="2"/>',
              f'<path d="M110,24 C108,12 126,6 134,14 C140,2 162,4 164,18 C176,16 182,28 174,34 H114 C104,34 102,26 110,24 Z" fill="#8E9A9C" {S} stroke-width="2"/>',
              '<g stroke="#4F6F80" stroke-width="2" stroke-linecap="round"><path d="M30,48 L24,60 M52,46 L46,58 M74,50 L68,62 M120,42 L114,54 M144,44 L138,56 M166,40 L160,52"/></g>',
              f'<path d="M0,80 C70,74 130,82 196,76 V104 H0 Z" fill="#6E8A4E" {S} stroke-width="2.2"/>',
              f'<circle cx="22" cy="70" r="14" fill="#C8642E" {S} stroke-width="1.8"/><circle cx="176" cy="68" r="15" fill="#D98A2E" {S} stroke-width="1.8"/>']
    elif kind == "noreaster":
        o += ['<rect width="196" height="104" fill="#7E8A90"/>',
              '<g stroke="#C9D6E0" stroke-width="2.2" stroke-linecap="round"><path d="M10,10 L40,24 M40,6 L70,20 M80,12 L110,26 M120,6 L150,20 M150,16 L180,30 M20,36 L50,50 M100,40 L130,54"/></g>',
              f'<path d="M0,78 C70,72 130,80 196,74 V104 H0 Z" fill="#5E7A4A" {S} stroke-width="2.2"/>',
              f'<path d="M150,80 C152,64 160,50 174,40" {S} stroke-width="5" fill="none" stroke-linecap="round"/><path d="M174,40 C168,30 186,22 192,34 C198,42 186,52 174,40 Z" fill="#B9452A" {S} stroke-width="1.8"/>',
              f'<path d="M30,82 C34,66 44,54 58,46" {S} stroke-width="5" fill="none" stroke-linecap="round"/><path d="M58,46 C52,36 70,28 76,40 C82,48 70,58 58,46 Z" fill="#D98A2E" {S} stroke-width="1.8"/>']
    elif kind == "freeze":
        o += ['<rect width="196" height="104" fill="#CFE3EE"/>', f'<circle cx="160" cy="24" r="11" fill="#F6E2A6" {S} stroke-width="2"/>',
              f'<path d="M0,62 C60,54 130,64 196,56 V104 H0 Z" fill="#F7F5EE" {S} stroke-width="2.2"/>',
              '<use href="#spruce" x="10" y="8" width="22" height="64"/><use href="#spruce" x="36" y="18" width="18" height="52"/><use href="#spruce" x="168" y="10" width="20" height="60"/>',
              f'<ellipse cx="100" cy="84" rx="40" ry="8" fill="#B4D3E0" {S} stroke-width="2"/>',
              '<g fill="#FFFFFF" stroke="#8FB0BD" stroke-width="1"><circle cx="70" cy="20" r="2"/><circle cx="110" cy="34" r="2"/><circle cx="130" cy="14" r="2"/></g>']
    elif kind == "thaw":
        o += ['<rect width="196" height="104" fill="#DCE7EC"/>', f'<circle cx="160" cy="26" r="13" fill="#F6E2A6" {S} stroke-width="2"/>',
              '<path d="M0,18 C40,10 90,14 130,8" stroke="#6E4A2E" stroke-width="7" stroke-linecap="round" fill="none"/>',
              f'<g fill="#E9F3F7" {S} stroke-width="1.6" stroke-linejoin="round"><path d="M18,16 L22,40 L26,15 Z"/><path d="M44,13 L47,32 L51,13 Z"/><path d="M70,14 L74,44 L78,13 Z"/></g>',
              f'<path d="M0,70 C40,62 70,72 100,66 C140,60 170,70 196,64 V104 H0 Z" fill="#F4F2EA" {S} stroke-width="2.2"/>',
              f'<ellipse cx="96" cy="88" rx="44" ry="8" fill="#A9C0C6" {S} stroke-width="2"/>']
    return f'<svg width="196" height="104" viewBox="0 0 196 104" role="img" aria-label="Weather scene">{"".join(o)}</svg>'


OK = '<span class="ok">Workable</span>'
NO = '<span class="no">Shut down</span>'
NA = '<span class="na">Not workable</span>'
FT = "Work anyway at ½ output for −1 reputation. Forwarders work at full output."
WEATHER = [  # season, month, title, kind, count, upland, wet, frozen, footer, header color, text color
    ("Spring", "April", "Mud Season", "mud", 5, NO, NO, NA, FT, "#7A5C3A", "#FFF4DC"),
    ("Spring", "May", "Drying Out", "drying", 4, OK, NO, NA, FT, "#7A5C3A", "#FFF4DC"),
    ("Spring", "May", "Early Dry Spell", "earlydry", 1, OK, OK, NA, "Good weather: every mill yard +1", "#7A5C3A", "#FFF4DC"),
    ("Summer", "July", "Dry Spell", "dry", 5, OK, OK, NA, "Good weather: every mill yard +1", "#C9A227", "#1F1A14"),
    ("Summer", "August", "Thunderstorms", "storm", 4, OK, NO, NA, FT, "#C9A227", "#1F1A14"),
    ("Summer", "June", "Washout", "washout", 1, NO, NO, NA, FT, "#C9A227", "#1F1A14"),
    ("Fall", "September", "Crisp & Clear", "clear", 5, OK, OK, NA, "Good weather: every mill yard +1", "#B4521C", "#FFF4DC"),
    ("Fall", "October", "Steady Rain", "rain", 4, OK, NO, NA, FT, "#B4521C", "#FFF4DC"),
    ("Fall", "November", "Nor'easter", "noreaster", 1, NO, NO, NA, FT, "#B4521C", "#FFF4DC"),
    ("Winter", "December", "Hard Freeze", "freeze", 8, OK, OK, OK, "Frozen-only sales open. Snow never stops work.", "#2E5F6B", "#FFF4DC"),
    ("Winter", "January", "January Thaw", "thaw", 2, OK, NO, NO, "2 of 10 winter cards are thaws.", "#2E5F6B", "#FFF4DC"),
]
WEATHER_CSS = """.wc{position:relative;width:220px;height:308px;box-sizing:border-box;border:3px solid #3B2A1E;border-radius:16px;background:#F6EBD2;box-shadow:inset 0 0 0 4px #E9D6AE,inset 0 0 0 6px #6E4A2E,3px 4px 0 rgba(59,42,30,.35);padding:10px;display:flex;flex-direction:column;gap:6px}
.wart{height:104px;border:2.5px solid #3B2A1E;border-radius:90px 90px 10px 10px / 46px 46px 10px 10px;overflow:hidden}
.tt{font-family:'Alegreya SC',serif;font-size:20px;font-weight:800;line-height:1;text-align:center}
.tg{font-size:10px;font-weight:700;letter-spacing:.1em;text-transform:uppercase;text-align:center}
.row{display:flex;justify-content:space-between;align-items:center;font-size:13px;font-weight:700;padding:0 4px}
.ok{background:#CFE3B6;color:#24481F;border:2px solid #3B2A1E;padding:1px 7px;border-radius:8px;font-size:11px;font-weight:700}
.no{background:#3B2A1E;color:#FFF4DC;border:2px solid #3B2A1E;padding:1px 7px;border-radius:8px;font-size:11px;font-weight:700}
.na{color:#8A7A66;font-size:11px;font-weight:700}
.ev{position:relative;width:460px;height:190px;box-sizing:border-box;border:3px solid #3B2A1E;border-radius:16px;background:#F6EBD2;box-shadow:inset 0 0 0 4px #E9D6AE,3px 4px 0 rgba(59,42,30,.35);display:flex;overflow:hidden}
.evi{width:130px;border-right:3px solid #3B2A1E;display:flex;align-items:center;justify-content:center;flex-shrink:0}
.evb{padding:14px 16px;display:flex;flex-direction:column;gap:6px;flex:1}
.evt{font-family:'Alegreya SC',serif;font-size:22px;font-weight:800;line-height:1.05}
.evx{font-size:14px;line-height:1.38}
.evf{margin-top:auto;font-size:11.5px;font-style:italic;color:#5A4030}"""


def weather_card(w):
    season, month, title, kind, count, up, wet, fr, foot, hc, tc = w
    ft_style = ' style="font-style:normal;font-weight:700;background:#F6E2A6;border:2px solid #3B2A1E;border-radius:8px;padding:3px 6px"' if foot.startswith("Good") else ""
    return f"""<div class="wc">
<div class="wart">{wscene(kind)}</div>
<div class="tg" style="background:{hc};color:{tc};border-radius:6px;padding:2px 0">{season} · {month}</div>
<div class="tt">{esc(title)}</div>
<div class="row"><span>Upland</span>{up}</div>
<div class="row"><span>Wet</span>{wet}</div>
<div class="row"><span>Frozen only</span>{fr}</div>
<div class="fl" style="font-size:11px"{ft_style}>{esc(foot)}</div>
<span class="cnt">×{count}</span>
</div>"""


# ---------------- icons for event / condition cards ----------------
def icon(kind, color="#F2C230", up=True):
    arrow = (f'<circle cx="88" cy="22" r="14" fill="#F6EBD2" {S} stroke-width="2.6"/>'
             + (f'<path d="M88,30 V14 M81,20 L88,13 L95,20" stroke="{"#3F6B3A" if up else "#B3261E"}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" fill="none"/>' if up else
                f'<path d="M88,14 V30 M81,24 L88,31 L95,24" stroke="#B3261E" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" fill="none"/>'))
    body = {
        "log": f'<path d="M14,40 H70 A10,20 0 0 1 70,80 H14 A10,20 0 0 1 14,40 Z" fill="{color}" {S} stroke-width="3"/><ellipse cx="70" cy="60" rx="10" ry="20" fill="#E6C894" {S} stroke-width="3"/><ellipse cx="70" cy="60" rx="5" ry="10" fill="none" stroke="#B08A55" stroke-width="2"/>',
        "bundle": f'<rect x="8" y="46" width="76" height="34" fill="#3FA34D" {S} stroke-width="3"/><path d="M23,46 V80 M38,46 V80 M53,46 V80 M68,46 V80" stroke="#C8B27A" stroke-width="2"/><rect x="40" y="42" width="12" height="42" fill="#E0712B" {S} stroke-width="2.4"/>',
        "fuel": f'<path d="M20,34 L62,34 L76,48 L76,96 L20,96 Z" fill="#B3261E" {S} stroke-width="3" stroke-linejoin="round"/><rect x="28" y="22" width="22" height="12" rx="3" fill="#6E6E6A" {S} stroke-width="2.6"/><path d="M30,56 L64,86 M64,56 L30,86" stroke="#7A1A14" stroke-width="5" stroke-linecap="round"/>',
        "mill": f'<path d="M10,96 V54 L46,30 L82,54 V96 Z" fill="#C8432B" {S} stroke-width="3" stroke-linejoin="round"/><rect x="34" y="66" width="24" height="30" fill="#6B3E26" {S} stroke-width="2.4"/><circle cx="46" cy="48" r="9" fill="#C9D6E0" {S} stroke-width="2.4"/>',
        "coin": f'<g {S} stroke-width="3"><ellipse cx="44" cy="86" rx="30" ry="9" fill="#FFC83D"/><ellipse cx="44" cy="74" rx="30" ry="9" fill="#FFC83D"/><ellipse cx="44" cy="62" rx="30" ry="9" fill="#FFC83D"/><ellipse cx="44" cy="50" rx="30" ry="9" fill="#FFD966"/></g>',
        "tag": f'<path d="M14,40 L54,40 L82,68 L54,96 L14,96 Z" fill="#FFC83D" {S} stroke-width="3" stroke-linejoin="round"/><circle cx="28" cy="54" r="6" fill="#F6EBD2" {S} stroke-width="2.4"/>',
        "aid": f'<rect x="14" y="36" width="68" height="56" rx="8" fill="#FFFFFF" {S} stroke-width="3"/><rect x="40" y="46" width="16" height="36" fill="#B3261E"/><rect x="30" y="56" width="36" height="16" fill="#B3261E"/>',
        "letter": f'<rect x="10" y="40" width="76" height="52" rx="4" fill="#F6EBD2" {S} stroke-width="3"/><path d="M10,42 L48,70 L86,42" fill="none" {S} stroke-width="3"/>',
        "fire": f'<path d="M48,96 C20,96 18,66 34,52 C34,64 42,66 42,58 C42,44 52,36 58,26 C60,42 78,52 76,74 C76,90 64,96 48,96 Z" fill="#E0712B" {S} stroke-width="3"/><path d="M48,94 C38,94 36,82 44,74 C46,82 54,80 56,72 C62,80 60,94 48,94 Z" fill="#FFC83D"/>',
        "slots": f'<g {S} stroke-width="3" fill="#FFFFFF"><circle cx="20" cy="56" r="10"/><circle cx="46" cy="56" r="10"/><circle cx="72" cy="56" r="10"/><circle cx="20" cy="84" r="10"/><circle cx="46" cy="84" r="10"/><circle cx="72" cy="84" r="10"/></g>',
        "truck": f'<rect x="6" y="52" width="58" height="26" fill="#6E6E6A" {S} stroke-width="3"/><rect x="64" y="58" width="24" height="20" rx="3" fill="#2F7FC1" {S} stroke-width="3"/><g {S} stroke-width="2.6" fill="#3E3E3C"><circle cx="20" cy="84" r="8"/><circle cx="50" cy="84" r="8"/><circle cx="78" cy="84" r="8"/></g><g {S} stroke-width="2"><circle cx="18" cy="46" r="7" fill="{color}"/><circle cx="32" cy="46" r="7" fill="{color}"/><circle cx="46" cy="46" r="7" fill="{color}"/></g>',
        "cloud": f'<path d="M14,70 C10,52 32,44 42,54 C48,36 76,38 78,56 C92,56 94,74 82,78 H20 C10,78 8,72 14,70 Z" fill="#8E9A9C" {S} stroke-width="3"/><g stroke="#4F6F80" stroke-width="3" stroke-linecap="round"><path d="M30,84 L24,96 M50,84 L44,96 M70,84 L64,96"/></g>',
        "snow": f'<g stroke="#2E5F6B" stroke-width="4" stroke-linecap="round" fill="none"><path d="M48,30 V96 M20,46 L76,80 M20,80 L76,46"/></g><path d="M66,70 C70,62 82,62 86,70" stroke="#E0712B" stroke-width="4" fill="none"/>',
        "hat": f'<path d="M14,80 C14,52 30,38 48,38 C66,38 82,52 82,80 Z" fill="#F07F22" {S} stroke-width="3" stroke-linejoin="round"/><rect x="6" y="78" width="84" height="10" rx="5" fill="#F07F22" {S} stroke-width="3"/>',
        "medal": f'<path d="M30,20 L44,56 M66,20 L52,56" stroke="#2F7FC1" stroke-width="10"/><circle cx="48" cy="72" r="22" fill="#FFC83D" {S} stroke-width="3"/><path d="M48,58 L52,68 L62,68 L54,74 L57,84 L48,78 L39,84 L42,74 L34,68 L44,68 Z" fill="#F6EBD2" {S} stroke-width="1.6"/>',
    }[kind]
    show_arrow = kind in ("log", "bundle", "fuel", "coin", "tag", "slots", "truck")
    return f'<svg width="100" height="110" viewBox="0 0 100 110" aria-hidden="true">{body}{arrow if show_arrow else ""}</svg>'


EVENTS = [  # kind F (forecast) / B (breaking), title, text, flavor, icon, color, up
    ("F", "Strong Maple Market", "Every mill pays <b>+$2k</b> per hard maple load next season.", "Sugarbush owners are calling foresters again.", "log", "#F2C230", True),
    ("F", "Maple Glut", "Every mill pays <b>−$2k</b> per hard maple load next season.", "Every yard in the county is full of maple.", "log", "#F2C230", False),
    ("F", "Oak Export Boom", "Every mill pays <b>+$2k</b> per red oak load next season.", "Containers are shipping oak overseas.", "log", "#C8432B", True),
    ("F", "Oak Slump", "Every mill pays <b>−$2k</b> per red oak load next season.", "Tariffs have the export buyers sitting out.", "log", "#C8432B", False),
    ("F", "Veneer Buyer in Town", "Walnut pays <b>+$4k</b> per load next season.", "He'll look at every log on your landing.", "log", "#6B3E26", True),
    ("F", "Walnut Market Cools", "Walnut pays <b>−$3k</b> per load next season.", "Furniture orders dropped off.", "log", "#6B3E26", False),
    ("F", "Housing Starts Up", "Softwood pays <b>+$1k</b> per load next season.", "Framing lumber is moving.", "bundle", "#3FA34D", True),
    ("F", "Pallet Slump", "Softwood pays <b>−$1k</b> per load next season.", "Warehouses aren't ordering.", "bundle", "#3FA34D", False),
    ("F", "Flooring Demand", "Hard maple and red oak each pay <b>+$1k</b> per load next season.", "Remodeling season is busy.", "log", "#C8432B", True),
    ("F", "Mill Expansion", "Next season, one hardwood mill (most slots) opens <b>3 extra</b> delivery slots.", "A new saw line comes online.", "slots", "#FFFFFF", True),
    ("F", "Saw Line Rebuild", "Next season, cover <b>3</b> delivery slots at the hardwood mill with the most slots.", "The headrig is down for repairs.", "slots", "#FFFFFF", False),
    ("F", "Fuel Prices Easing", "Next season, fuel costs <b>$1k less</b> per working month for each machine (minimum $0).", "Prices at the pump are coming down.", "fuel", "#B3261E", False),
    ("F", "Diesel Shortage Ahead", "Next season, pay <b>+$1k</b> fuel per working month for each machine that uses fuel.", "Distributors are rationing deliveries.", "fuel", "#B3261E", True),
    ("F", "Interest Rates Rise", "In next season's upkeep, pay <b>+$1k</b> interest on every loan note.", "The bank sent a letter.", "coin", "#FFC83D", True),
    ("B", "Diesel Price Spike", "This season: pay <b>+$1k</b> fuel per working month for each machine that uses fuel.", "Hand crews and small skidders shrug it off.", "fuel", "#B3261E", True),
    ("B", "Mill Yard Fire", "The hardwood mill with the fullest yard covers <b>3</b> delivery slots this season.", "Nobody hurt; the log deck is a loss.", "fire", "#E0712B", True),
    ("B", "Trucking Squeeze", "This season, each player who delivers any wood pays <b>$2k</b>.", "Too many loads, not enough drivers.", "truck", "#C8432B", True),
    ("B", "Equipment Auction", "This season, used machines on the lot cost <b>$5k less</b>.", "A retiring logger sells out.", "tag", "#FFC83D", False),
    ("B", "Lost-Time Accident", "Each player who worked shut-down ground this season pays <b>$3k</b> and skips their next working month.", "Rutted ground is dangerous ground.", "aid", "#B3261E", True),
    ("B", "Landowner Referral", "Each player with reputation <b>7+</b> draws 1 timber sale and may buy it now at printed stumpage.", "Good work gets talked about.", "letter", "#F6EBD2", True),
]

CONDITIONS = [
    ("High Fuel Prices", "All game: pay <b>+$1k</b> fuel per working month for each machine that uses fuel.", "fuel", "#B3261E", True),
    ("Cheap Fuel", "All game: fuel costs are halved, rounded down.", "fuel", "#B3261E", False),
    ("Strong Hardwood Market", "All game: every hardwood load pays <b>+$1k</b>.", "log", "#C8432B", True),
    ("Softwood Boom", "All game: softwood pays <b>+$1k</b> per load.", "bundle", "#3FA34D", True),
    ("Tight Credit", "All game: pay <b>+$1k</b> interest on every loan note in upkeep.", "coin", "#FFC83D", True),
    ("Easy Credit", "Year 1: no interest on loans.", "coin", "#FFC83D", False),
    ("Dealer Discounts", "All game: new machines cost <b>$10k less</b>.", "tag", "#FFC83D", False),
    ("Wet Year", "Before shuffling, swap one good-weather card for a shut-down card in the spring and fall decks.", "cloud", "#8E9A9C", True),
    ("Mild Winter", "Before shuffling, swap one Hard Freeze for an extra January Thaw.", "snow", "#2E5F6B", True),
    ("Labor Shortage", "All game: pay <b>+$1k</b> upkeep for each machine and crew.", "hat", "#F07F22", True),
]

AWARDS = [
    ("Volume King", "Most loads harvested."),
    ("Specialty Wood", "Most hard maple and walnut delivered."),
    ("Good Neighbor", "Highest reputation."),
    ("Debt Free", "Fewest loan notes at the end."),
    ("Steady Producer", "Most timber sales finished."),
    ("Iron Collector", "Highest total resale value of machines."),
]


def ev_card(e):
    kind, title, text, flav, ic, col, up = e
    head = ("FORECAST · next season", "#3F6B3A", "#FFF4DC") if kind == "F" else ("BREAKING NEWS · now", "#E0712B", "#2A1A10")
    return f"""<div class="ev">
<div class="evi" style="background:{head[1]}">{icon(ic, col, up)}</div>
<div class="evb"><div class="tg" style="text-align:left;color:#6E4A2E">{head[0]}</div>
<div class="evt">{esc(title)}</div><div class="evx">{text}</div><div class="evf">{esc(flav)}</div></div>
</div>"""


def cond_card(c):
    title, text, ic, col, up = c
    return f"""<div class="ev" style="background:#EEE3F2">
<div class="evi" style="background:#6B4E8A">{icon(ic, col, up)}</div>
<div class="evb"><div class="tg" style="text-align:left;color:#6B4E8A">MARKET CONDITION · whole game</div>
<div class="evt">{esc(title)}</div><div class="evx">{text}</div><div class="evf">Two are dealt face up at setup.</div></div>
</div>"""


def award_card(a):
    title, text = a
    return f"""<div class="wc" style="background:#F6EBD2">
<div class="wart" style="background:#DCE7EC;display:flex;align-items:center;justify-content:center">{icon('medal')}</div>
<div class="tg" style="background:#2F7FC1;color:#FFF4DC;border-radius:6px;padding:2px 0">End-game award</div>
<div class="tt" style="font-size:22px">{esc(title)}</div>
<div style="text-align:center;font-size:15px;line-height:1.35;padding:0 6px">{esc(text)}</div>
<div style="margin-top:auto;align-self:center;font-family:'Alegreya SC',serif;font-size:22px;font-weight:800;background:#FFC83D;border:3px solid #3B2A1E;border-radius:50%;width:70px;height:70px;display:flex;align-items:center;justify-content:center">+$10k</div>
<div class="fl" style="font-size:11px">Ties: each tied player scores it.</div>
</div>"""


# ---------------- mills ----------------
MILLS = [
    # name, kind, header color, prices[(label, price)], quirk, base slots 2p, extra 3-4p, quota
    ("Catskill Hardwood Lumber", "hard", "#6B3E26", [("Walnut", 17), ("Hard maple", 8), ("Red oak", 6)], "Walnut buyer: pays $1k extra per walnut load (included).", 13, 0, True),
    ("Stony Brook Flooring", "hard", "#8E3B24", [("Hard maple", 9), ("Red oak", 7), ("Walnut", 15)], "Flooring mill: top prices for maple and oak, less for walnut.", 13, 0, True),
    ("Ridgeline Veneer", "hard", "#4A3A5A", [("Walnut", 20), ("Hard maple", 9)], "Veneer buyer: best prices, few slots, buys no oak.", 8, 0, True),
    ("Valley Pallet & Grade", "hard", "#5A6E2E", [("Red oak", 5), ("Hard maple", 6), ("Walnut", 12)], "Takes anything, pays less. Never runs short of slots.", 18, 0, True),
    ("Delaware River Hardwoods", "hard", "#2F5E7A", [("Red oak", 8), ("Hard maple", 7), ("Walnut", 16)], "Export yard: best oak prices in the region.", 14, 0, True),
    ("Twin Hollow Sawmill", "hard", "#7A5A2E", [("Hard maple", 8), ("Red oak", 6), ("Walnut", 16)], "Small family mill: few slots, but its yard never fills (no quota).", 9, 0, False),
    ("Mohawk Valley Pine", "soft", "#2E8A3E", [("Softwood", 3), ("Hard maple", 5)], "Takes low-grade maple, so swamp sales always have a buyer.", 14, 6, True),
    ("North Branch Stud Mill", "soft", "#2E5F6B", [("Softwood", 4)], "Stud mill: pays more, fewer slots, softwood only.", 10, 4, True),
    ("Schoharie Post & Pole", "soft", "#5A7A3A", [("Softwood", 3)], "Bundle bonus: +$2k for every full bundle delivered.", 12, 4, True),
    ("Adirondack Log Home Co.", "soft", "#8A5E3A", [("Softwood", 5)], "Top softwood price, but takes full bundles only.", 6, 2, True),
]
MILL_CSS = """.mb{position:relative;width:470px;align-self:start;box-sizing:border-box;border:3px solid #3B2A1E;border-radius:20px;background:#F6EBD2;box-shadow:inset 0 0 0 5px #E9D6AE,4px 5px 0 rgba(59,42,30,.3);overflow:hidden;display:flex;flex-direction:column}
.ml2{font-family:'Alegreya SC',serif;font-size:15px;font-weight:800}
.pr{display:flex;align-items:center;gap:10px;font-size:14px;font-weight:700}
.pm{width:44px;height:44px;border-radius:50%;border:2.5px solid #3B2A1E;background:#FFC83D;display:flex;align-items:center;justify-content:center;font-family:'Alegreya SC',serif;font-size:14px;font-weight:800}
.tk{width:30px;height:30px;border-radius:50%;border:2px dashed #A08A6A;display:flex;align-items:center;justify-content:center;font-size:12px;font-weight:700;color:#A08A6A}
.rs{width:26px;height:26px;border-radius:50%;box-sizing:border-box;border:2.5px solid #3B2A1E;background:#FFFFFF}
.bs{width:54px;height:20px;box-sizing:border-box;border:2px solid #3B2A1E;border-radius:3px;background:#FFFFFF;display:flex}
.bs i{flex:1;border-right:1.5px solid #A08A6A}
.bs i:last-child{border-right:none}
.dash{border-style:dashed;background:#D8C9A6}
.y{width:28px;height:24px;box-sizing:border-box;border:1.8px solid #A08A6A;border-radius:5px;display:flex;align-items:center;justify-content:center;font-size:11px;font-weight:700;background:#FBF3E0}
.ry{border:2px solid #E8322A;color:#E8322A;background:#FCE1DC}"""


def mill_header(m):
    name, kind, hc = m[0], m[1], m[2]
    if kind == "hard":
        art = (f'<rect width="470" height="96" fill="#F3DDB1"/><path d="M0,70 C120,62 300,72 470,64 V96 H0 Z" fill="#9CB872" {S} stroke-width="2"/>'
               f'<path d="M300,74 V36 L350,12 L400,36 V74 Z" fill="{hc}" {S} stroke-width="2.4" stroke-linejoin="round"/><rect x="400" y="46" width="56" height="28" fill="{hc}" {S} stroke-width="2.4"/>'
               f'<rect x="336" y="50" width="28" height="24" fill="#3B2A1E" opacity=".55"/><circle cx="350" cy="32" r="11" fill="#C9D6E0" {S} stroke-width="2"/>'
               f'<g {S} stroke-width="1.8"><circle cx="436" cy="80" r="7" fill="#F2C230"/><circle cx="450" cy="80" r="7" fill="#C8432B"/><circle cx="443" cy="68" r="7" fill="#6B3E26"/><circle cx="422" cy="80" r="7" fill="#C8432B"/><circle cx="429" cy="68" r="7" fill="#F2C230"/></g>')
    else:
        art = (f'<rect width="470" height="96" fill="#D7E8E2"/><path d="M0,68 C140,60 300,72 470,62 V96 H0 Z" fill="#9CB872" {S} stroke-width="2"/>'
               f'<path d="M264,68 L274,34 L284,68 Z" fill="#3F6B3A" {S} stroke-width="1.8"/>'
               f'<rect x="296" y="34" width="110" height="40" fill="{hc}" {S} stroke-width="2.4"/><path d="M290,36 L351,14 L412,36 Z" fill="{hc}" {S} stroke-width="2.4" stroke-linejoin="round"/>'
               f'<rect x="318" y="48" width="30" height="26" fill="#3B2A1E" opacity=".55"/>'
               f'<g {S} stroke-width="1.8"><rect x="428" y="58" width="36" height="12" fill="#5CC46A"/><rect x="432" y="46" width="28" height="12" fill="#3FA34D"/><rect x="442" y="52" width="6" height="18" fill="#E0712B"/></g>')
    label = "HARDWOOD SAWMILL" if kind == "hard" else "SOFTWOOD MILL"
    return (f'<div style="position:relative;height:96px;border-bottom:3px solid #3B2A1E;flex-shrink:0"><svg width="470" height="96" viewBox="0 0 470 96" role="img" aria-label="{esc(name)} mill" style="position:absolute;inset:0">{art}</svg>'
            f'<div style="position:absolute;left:16px;top:12px;font-family:\'Alegreya SC\',serif;font-size:11px;font-weight:800;letter-spacing:.1em;color:#3B2A1E">{label}</div>'
            f'<div style="position:absolute;left:14px;top:30px;font-family:\'Alegreya SC\',serif;font-size:18px;font-weight:800;color:#FFF4DC;background:{hc};border:2.5px solid #3B2A1E;padding:4px 22px 5px;clip-path:polygon(0 0,100% 0,93% 50%,100% 100%,0 100%,7% 50%);white-space:nowrap">{esc(name)}</div></div>')


def mill_board(m):
    name, kind, hc, prices, quirk, base, extra, quota = m
    rows = "".join(f'<div class="pr"><span class="pm">{k(p)}</span><span class="tk">±</span><span>{esc(l)}{' <span style="font-weight:500">(bundle ' + k(p * 5) + ')</span>' if l == "Softwood" else ""}</span></div>' for l, p in prices)
    if kind == "hard":
        slots = "".join('<span class="rs"></span>' for _ in range(base)) + "".join('<span class="rs dash"></span>' for _ in range(extra))
        slot_html = f'<div style="display:flex;gap:4px;flex-wrap:wrap;width:420px">{slots}</div>'
        slot_lbl = "Delivery slots · 1 load each"
    else:
        lanes = '<i></i>' * 5
        cells = [f'<span class="bs">{lanes}</span>'] * base + ['<span class="bs dash"></span>'] * extra
        slot_html = f'<div style="display:flex;gap:5px;flex-wrap:wrap;width:420px">{"".join(cells)}</div>'
        slot_lbl = "Bundle slots · 1 bundle or 5 sticks, any mix"
    yard = "".join(f'<span class="y{" ry" if i >= 6 else ""}">{i}</span>' for i in range(9))
    return f"""<div class="mb">{mill_header(m)}
<div style="padding:14px 18px;display:flex;flex-direction:column;gap:12px">
<div style="display:flex;gap:16px"><div style="display:flex;flex-direction:column;gap:6px"><span class="ml2">Pays per load</span>{rows}</div>
<div style="flex:1;align-self:flex-start;background:{'#F6E2A6' if kind == 'hard' else '#DCEFD6'};border:2px solid #3B2A1E;border-radius:10px;padding:8px 10px;font-size:12px;line-height:1.4">{esc(quirk)}</div></div>
<div style="display:flex;flex-direction:column;gap:6px"><span class="ml2">{slot_lbl}</span>{slot_html}<span style="font-size:11px;font-style:italic;color:#5A4030">{(str(base) + ' slots. 2 players use one hardwood mill; 3–4 players use two.') if kind == 'hard' else (str(base) + ' slots in 2-player games; dashed slots open in 3–4.')}</span></div>
{'<div style="display:flex;flex-direction:column;gap:6px"><span class="ml2">Mill yard</span><div style="display:flex;gap:3px">' + yard + '</div><span style="font-size:11px;font-style:italic;color:#5A4030">Reach red: cover 3 slots next season.</span></div>' if quota else '<div style="background:#DCEFD6;border:2px solid #3B2A1E;border-radius:10px;padding:8px 10px;font-size:12px;font-weight:700">No mill yard track: this mill never goes on quota.</div>'}
</div></div>"""


AID = """<div style="width:420px;box-sizing:border-box;border:3px solid #3B2A1E;border-radius:20px;background:#F6EBD2;box-shadow:inset 0 0 0 5px #E9D6AE,inset 0 0 0 7px #6E4A2E,4px 5px 0 rgba(59,42,30,.35);padding:22px 26px;display:flex;flex-direction:column;gap:12px;font-size:13.5px;line-height:1.4">
<div style="font-family:'Alegreya SC',serif;font-size:26px;font-weight:800;text-align:center">Each Season</div>
<ol style="margin:0;padding-left:20px;display:flex;flex-direction:column;gap:6px">
<li><b>Setup:</b> refresh the timber market and equipment lot (two oldest leave), reveal the forecast and weather month 1.</li>
<li><b>Actions:</b> 3 each, one at a time, starting with the chainsaw holder.</li>
<li><b>Production:</b> for each month, reveal weather; shut-down crews may work anyway (½ output, forwarders full; −1 reputation). Output = slowest slot. Deliver in turn order.</li>
<li><b>Upkeep:</b> pay upkeep and loan interest, check contract deadlines, update mill yards, pass the chainsaw left.</li>
</ol>
<div style="font-family:'Alegreya SC',serif;font-size:20px;font-weight:800">Actions</div>
<div>Buy a timber sale · Scout (draw 3, keep 1+) · Buy equipment · Sell equipment</div>
<div style="font-family:'Alegreya SC',serif;font-size:20px;font-weight:800">Free any time</div>
<div>Take or repay a loan ($10k each) · Pay a contract extension · Trade 5 softwood sticks for a bundle</div>
<div style="margin-top:auto;background:#EEDDB8;border:2px solid #3B2A1E;border-radius:10px;padding:8px 10px;font-size:12.5px"><b>Final score:</b> cash + machine resale − $10k per loan note + awards (+$10k each).</div>
</div>"""
