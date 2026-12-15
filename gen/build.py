import json, math, os, shutil, sys
sys.path.insert(0, os.path.dirname(__file__))
from common import page, header, grid
import sales, equipment, others
from data import GAME, RULES, ROOT, word, mills_header_note
import check

_problems = check.problems()
if _problems:
    sys.exit("Fix these in data/*.json, then run again:\n  " + "\n  ".join(_problems))

CARDS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "cards")
OUT = os.environ.get("CARDS_OUT", CARDS)
CHECK = "--check" in sys.argv  # build into a temporary folder and only report whether cards/ is up to date
if CHECK:
    import tempfile
    OUT = tempfile.mkdtemp()
    shutil.copyfile(os.path.join(CARDS, "canvas.json"), os.path.join(OUT, "canvas.json"))
boards = {}

# ---- art: copy every art/*.jpg next to the cards (cards/art/) so the sheets can show it ----
os.makedirs(os.path.join(OUT, "art"), exist_ok=True)
for fn in sorted(os.listdir(os.path.join(ROOT, "art"))):
    if fn.endswith(".jpg"):
        src, dst = os.path.join(ROOT, "art", fn), os.path.join(OUT, "art", fn)
        if not os.path.exists(dst) or open(src, "rb").read() != open(dst, "rb").read():
            shutil.copyfile(src, dst)


def write(fname, title, w, h, body, css=""):
    with open(os.path.join(OUT, fname), "w") as f:
        f.write(page(title, w, h, body, css))
    boards[fname] = dict(w=w, h=h, title=title)


def gh(n, cols, ch, gap):  # grid height
    rows = math.ceil(n / cols)
    return rows * ch + (rows - 1) * gap


# ---- timber sales ----
cards = sales.build()
sale_files = []
for key, st in GAME["saleTypes"].items():
    label = st["name"]
    cs = [c for c in cards if c["type"] == key]
    cols = 6
    h = 36 + 42 + 22 + gh(len(cs), cols, 420, 32) + 36 - 4  # trimmed to fit on the design canvas
    fname = f"Sales-{key}.dc.html"
    write(fname, f"{label} sales", 2000, h,
          header(f"{label} · {len(cs)} cards", "Timber sale deck · each card unique") + grid([sales.card(c) for c in cs], cols),
          "")
    sale_files.append(fname)

# ---- equipment ----
fs = equipment.faces()
h = 36 + 42 + 22 + gh(len(fs), 6, 420, 32) + 36 + 14
write("Cards-Equipment.dc.html", "Equipment cards, every face", 2000, h,
      header(f"Equipment · {len(fs)} card faces", "Double-sided cards show new and used faces; starting crews included") + grid(fs, 6))

# ---- weather ----
wc = [others.weather_card(w) for w in others.WEATHER]
h = 36 + 42 + 22 + gh(len(wc), 6, 308, 32) + 36 + 18
write("Cards-Weather.dc.html", "Weather cards, every type", 1500, h,
      header(f"Weather · {len(wc)} card types, {sum(w['count'] for w in GAME['weather'])} cards", "Badge = copies in the deck") + grid(wc, 6, 20, 220), others.WEATHER_CSS)

# ---- events ----
ev = [others.ev_card(e) for e in others.EVENTS]
h = 36 + 42 + 22 + gh(len(ev), 4, 190, 32) + 36 + 10
write("Cards-Events.dc.html", "Market event cards", 2000, h,
      header(f"Market events · {len(ev)} cards (draft)", f"{sum(e[0] == 'F' for e in others.EVENTS)} forecasts, {sum(e[0] == 'B' for e in others.EVENTS)} breaking news") + grid(ev, 4, 24, 460), others.WEATHER_CSS)

# ---- conditions ----
cd = [others.cond_card(c) for c in others.CONDITIONS]
h = 36 + 42 + 22 + gh(len(cd), 4, 190, 32) + 36 + 10
write("Cards-Conditions.dc.html", "Market condition cards", 2000, h,
      header(f"Market conditions · {len(cd)} cards (draft)", f"{word(RULES['marketConditionsDrawn']).capitalize()} dealt face up at setup") + grid(cd, 4, 24, 460), others.WEATHER_CSS)

# ---- awards ----
aw = [others.award_card(a) for a in others.AWARDS]
h = 36 + 42 + 22 + gh(len(aw), 6, 308, 32) + 36 + 18
write("Cards-Awards.dc.html", "End-game award cards", 1500, h,
      header(f"End-game awards · {len(aw)} cards (draft)", f"{word(RULES['awards']['drawn']).capitalize()} dealt face up at setup") + grid(aw, 6, 20, 220), others.WEATHER_CSS)

# ---- mills ----
ml = [others.mill_board(m) for m in others.MILLS]
h = 36 + 42 + 22 + gh(len(ml), 5, 500, 40) + 36 + 14
write("Cards-Mills.dc.html", "Mill boards", 2590, h,
      header(f"Mill boards · {sum(m[1] == 'hard' for m in others.MILLS)} hardwood, {sum(m[1] == 'soft' for m in others.MILLS)} softwood (draft)", mills_header_note()) + grid(ml, 5, 32, 470), others.MILL_CSS)

# ---- player aid ----
write("Cards-PlayerAid.dc.html", "Player aid", 520, 36 + 42 + 22 + 600 + 36 + 14,
      header("Player aid", "1 per player") + others.AID)

# ---- index ----
c = json.load(open(os.path.join(OUT, "canvas.json")))
c["pages"] = [{"id": "overview", "name": "Overview"}, {"id": "sales", "name": "Timber sales"}, {"id": "equipment", "name": "Equipment"},
              {"id": "weather", "name": "Weather"}, {"id": "market", "name": "Market cards"}, {"id": "mills", "name": "Mills and aids"}]
for k, v in c["boards"].items():
    v.setdefault("page", "overview")
c["launch"] = {"view": "canvas", "page": "overview"}


def place(files, page_id, cols):
    x = y = 0
    rowh = 0
    for i, f in enumerate(files):
        b = boards[f]
        if i and i % cols == 0:
            x, y = 0, y + rowh + 120
            rowh = 0
        old = c["boards"].get(f)
        if old:  # already on the canvas: keep where people put it, update size and title only
            old.update(w=b["w"], h=b["h"], title=b["title"])
        else:
            c["boards"][f] = dict(x=x, y=y, w=b["w"], h=b["h"], title=b["title"], page=page_id)
        if f not in c["order"]:
            c["order"].append(f)
        x += b["w"] + 80
        rowh = max(rowh, b["h"])


place(sale_files, "sales", 2)
place(["Cards-Equipment.dc.html"], "equipment", 1)
place(["Cards-Weather.dc.html"], "weather", 1)
place(["Cards-Events.dc.html", "Cards-Conditions.dc.html", "Cards-Awards.dc.html"], "market", 1)
place(["Cards-Mills.dc.html", "Cards-PlayerAid.dc.html"], "mills", 1)
json.dump(c, open(os.path.join(OUT, "canvas.json"), "w"), separators=(",", ":"))
if CHECK:
    stale = [f for f in list(boards) + ["canvas.json"]
             if open(os.path.join(OUT, f), "rb").read() != open(os.path.join(CARDS, f), "rb").read()]
    shutil.rmtree(OUT)
    if stale:
        sys.exit("These card sheets are out of date with data/. Run python3 gen/build.py and commit cards/:\n  " + "\n  ".join(stale))
    print("Printed cards are up to date with data/.")
else:
    for f, b in boards.items():
        print(f, b["w"], b["h"], os.path.getsize(os.path.join(OUT, f)))
