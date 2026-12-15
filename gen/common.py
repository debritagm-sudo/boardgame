"""Shared pieces for the card generator: page shell, styles, SVG symbols."""

INK = "#3B2A1E"
SPECIES = {  # key: (label, color)
    "map": ("Hard maple", "#F2C230"),
    "oak": ("Red oak", "#C8432B"),
    "wal": ("Walnut", "#6B3E26"),
    "sw": ("Softwood", "#3FA34D"),
}
STUMP = {"sw": 1, "oak": 2, "map": 3, "wal": 6}

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
         '<link href="https://fonts.googleapis.com/css2?family=Alegreya+SC:wght@700;800&family=Alegreya+Sans:ital,wght@0,400;0,500;0,700;1,400&display=swap" rel="stylesheet">')

BASE_CSS = """body{margin:0}
a{color:#8E3B24}a:hover{color:#5E2416}
.card{position:relative;width:300px;height:420px;box-sizing:border-box;border:3px solid #3B2A1E;border-radius:20px;background:#F6EBD2;box-shadow:inset 0 0 0 5px #E9D6AE,inset 0 0 0 7px #6E4A2E,4px 5px 0 rgba(59,42,30,.35);padding:12px;display:flex;flex-direction:column;align-items:center;gap:6px}
.art{width:270px;height:172px;border:3px solid #3B2A1E;border-radius:135px 135px 12px 12px / 80px 80px 12px 12px;overflow:hidden}
.arq{width:270px;height:164px;border:3px solid #3B2A1E;border-radius:14px;overflow:hidden}
.med{position:absolute;top:8px;width:54px;height:54px;border-radius:50%;border:3px solid #3B2A1E;display:flex;flex-direction:column;align-items:center;justify-content:center;line-height:1;box-shadow:2px 3px 0 rgba(59,42,30,.4)}
.mn{font-family:'Alegreya SC',serif;font-size:21px;font-weight:800}
.ml{font-size:8px;font-weight:700;letter-spacing:.06em}
.rib{margin-top:-20px;position:relative;padding:6px 20px 7px;color:#FFF4DC;font-family:'Alegreya SC',serif;font-size:16px;font-weight:800;border:2.5px solid #3B2A1E;clip-path:polygon(0 0,100% 0,93% 50%,100% 100%,0 100%,7% 50%);white-space:nowrap}
.lbl{font-size:10px;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:#6E4A2E}
.sb{width:24px;height:24px;border-radius:50%;border:2px solid #3B2A1E;display:flex;align-items:center;justify-content:center}
.vb{width:100%;box-sizing:border-box;background:#EEDDB8;border:2px solid #3B2A1E;border-radius:10px;padding:6px 10px;display:flex;flex-direction:column;gap:4px}
.ch{display:inline-flex;align-items:center;gap:3px;font-size:12px;font-weight:700;margin-right:8px}
.fl{margin-top:auto;font-size:11.5px;font-style:italic;text-align:center;color:#5A4030;line-height:1.3}
.badge{background:#E0712B;border:2px solid #3B2A1E;border-radius:8px;padding:1px 6px;font-weight:700;color:#2A1A10;font-style:normal;font-size:11px}
.cnt{position:absolute;bottom:-12px;right:-10px;background:#3B2A1E;color:#FFF4DC;font-family:'Alegreya SC',serif;font-weight:800;font-size:15px;border-radius:14px;padding:3px 10px;border:2px solid #F6EBD2}"""

SYMBOLS = """<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>
<symbol id="pine" viewBox="-23 -64 46 76"><path d="M0,-62 L-13,-38 L-7,-38 L-18,-16 L-10,-16 L-21,4 L21,4 L10,-16 L18,-16 L7,-38 L13,-38 Z" fill="#3F6B3A" stroke="#3B2A1E" stroke-width="2.4" stroke-linejoin="round"/><path d="M2,-50 L9,-38 M4,-28 L13,-16 M6,-6 L16,4" stroke="#5E8C4E" stroke-width="2.5" stroke-linecap="round"/><rect x="-3.5" y="4" width="7" height="7" fill="#6E4A2E" stroke="#3B2A1E" stroke-width="2"/></symbol>
<symbol id="spruce" viewBox="-14 -70 28 80"><path d="M0,-68 L-8,-48 L-4,-48 L-11,-28 L-6,-28 L-13,-6 L13,-6 L6,-28 L11,-28 L4,-48 L8,-48 Z" fill="#2F4F3F" stroke="#3B2A1E" stroke-width="2.2" stroke-linejoin="round"/><path d="M-6,-46 L0,-50 L5,-46 M-9,-26 L0,-31 L8,-26 M-11,-7 L0,-12 L10,-7" stroke="#FFFFFF" stroke-width="2.6" stroke-linecap="round" fill="none"/><rect x="-2.5" y="-6" width="5" height="10" fill="#6E4A2E" stroke="#3B2A1E" stroke-width="1.8"/></symbol>
<symbol id="dspruce" viewBox="-14 -70 28 80"><path d="M0,-68 L-8,-48 L-4,-48 L-11,-28 L-6,-28 L-13,-6 L13,-6 L6,-28 L11,-28 L4,-48 L8,-48 Z" fill="#2F4F3F" stroke="#3B2A1E" stroke-width="2.2" stroke-linejoin="round"/><rect x="-2.5" y="-6" width="5" height="10" fill="#6E4A2E" stroke="#3B2A1E" stroke-width="1.8"/></symbol>
<symbol id="hlog" viewBox="0 0 20 20"><circle cx="10" cy="10" r="8" stroke="#3B2A1E" stroke-width="2"/><circle cx="10" cy="10" r="4.2" fill="none" stroke="#FFF4DC" stroke-opacity=".55" stroke-width="1.4"/><circle cx="10" cy="10" r="1.2" fill="#3B2A1E"/></symbol>
<symbol id="bundle" viewBox="0 0 28 24"><rect x="1.5" y="6" width="25" height="12" fill="#3FA34D" stroke="#3B2A1E" stroke-width="2"/><path d="M6.5,6 V18 M11.5,6 V18 M16.5,6 V18 M21.5,6 V18" stroke="#C8B27A" stroke-width="1.4"/><rect x="11" y="4.5" width="6" height="15" fill="#E0712B" stroke="#3B2A1E" stroke-width="1.4"/></symbol>
<symbol id="stick" viewBox="0 0 12 24"><rect x="1.5" y="6" width="9" height="12" fill="#5CC46A" stroke="#3B2A1E" stroke-width="2"/></symbol>
<symbol id="sun" viewBox="0 0 20 20"><circle cx="10" cy="10" r="4.5" fill="#E0B04A" stroke="#3B2A1E" stroke-width="1.6"/><path d="M10,1.5v2.5M10,16v2.5M1.5,10h2.5M16,10h2.5M4,4l1.8,1.8M14.2,14.2L16,16M4,16l1.8-1.8M14.2,5.8L16,4" stroke="#3B2A1E" stroke-width="1.6" stroke-linecap="round"/></symbol>
<symbol id="sprout" viewBox="0 0 20 20"><path d="M10,18V9" stroke="#3B2A1E" stroke-width="1.8" stroke-linecap="round"/><path d="M10,10C10,5 6,3 3,4C3,8 6,10 10,10Z" fill="#8FB25A" stroke="#3B2A1E" stroke-width="1.5"/><path d="M10,12C10,8 14,6 17,7C17,11 14,13 10,12Z" fill="#8FB25A" stroke="#3B2A1E" stroke-width="1.5"/></symbol>
<symbol id="leaf" viewBox="0 0 20 20"><path d="M10,2 L12,7 L17,5 L15,10 L18,12 L13,13 L14,17 L10,14.5 L6,17 L7,13 L2,12 L5,10 L3,5 L8,7 Z" fill="#C8642E" stroke="#3B2A1E" stroke-width="1.4" stroke-linejoin="round"/><path d="M10,14.5V19" stroke="#3B2A1E" stroke-width="1.5"/></symbol>
<symbol id="flake" viewBox="0 0 20 20"><path d="M10,2V18M3,6L17,14M3,14L17,6M8,3.5L10,5.5L12,3.5M8,16.5L10,14.5L12,16.5" stroke="#2E5F6B" stroke-width="1.7" stroke-linecap="round" fill="none"/></symbol>
</defs></svg>"""


def page(title, w, h, body, extra_css=""):
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
{FONTS}
<style>
{BASE_CSS}
{extra_css}
</style>
</helmet>
<div style="width:{w}px;height:{h}px;box-sizing:border-box;padding:36px 40px;background:#E4D3AE;font-family:'Alegreya Sans',sans-serif;color:#3B2A1E;display:flex;flex-direction:column;gap:22px">
{SYMBOLS}
{body}
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":{w},"height":{h}}}}}'>
class Component extends DCLogic {{
renderVals() {{ return {{}}; }}
}}
</script>
</body>
</html>
"""


def header(title, note):
    return (f'<div style="display:flex;align-items:baseline;justify-content:space-between">'
            f'<h1 style="margin:0;font-family:\'Alegreya SC\',serif;font-size:34px;font-weight:800">{title}</h1>'
            f'<p style="margin:0;font-size:14px;color:#6E4A2E">{note}</p></div>')


def grid(items, cols, gap=24, colw=300):
    return (f'<div style="display:grid;grid-template-columns:repeat({cols},{colw}px);gap:{gap + 8}px {gap}px">'
            + "".join(items) + '</div>')


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def k(n):
    if n == 0:
        return "$0"
    return f"−${abs(n)}k" if n < 0 else f"${n}k"


def medfs(s):
    return 18 if len(s) <= 4 else 15
