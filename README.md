# Northeast Logging Game

A euro-style board game about running a Northeastern US logging company: 2–4 players, 2 years (8 seasons), about 45–60 minutes. Designed by Gabe DeBrita.

## What's here

| Folder | What it holds |
|---|---|
| `docs/design-document.md` | The current rules and design notes. Exported from the live design doc in Claude; that doc is the master copy. |
| `data/` | **The one source of truth.** `game-data.json` holds every card and component (timber sales, machines, weather, market events and conditions, awards, mills). `rules-config.json` holds the rule numbers still being tested (actions per season, starting cash, upkeep, loans, wet-ground rule, market sizes, mill yards...). |
| `gen/` | Python scripts that draw the printed cards from `data/`. Run `python3 gen/build.py` to rebuild `cards/`. |
| `cards/` | The generated card and board sheets (HTML) and the design-canvas layout (`canvas.json`). Open any `.dc.html` file in a browser to view it. |
| `web/` | The computer version: a single web page, no server or accounts. `web/js/engine.js` is the rules, `web/js/ai.js` the computer players, `web/js/ui.js` the screens. Assumptions where the rules are unclear: `docs/digital-assumptions.md`. |
| `sim/` | Strategy simulators used for balance testing. `game2.py` is the current one: full game, 9 AI strategies, and a `RULES` dict of rule toggles. The `t*.py`, `exp*.py` and `smallfix*.py` files are past experiments. |
| `art/` | Card art made with ChatGPT. `art/*.jpg` are the web-sized versions used on cards, `art/originals/` the full-size downloads, and `art/shotlist.md` the list of art done and still to make. |

## Status

- Rules: mostly settled; open questions are listed in the design document.
- Cards: every card is drafted; art is being added a few images a day.
- Card data: moved into `data/`. The printed cards are generated from it; the computer game will read the same files.
- Computer version: playable (2–4 seats, any mix of humans and computer players).

## Play the computer version

The game reads the files in `data/`, so it has to be opened through a web server rather than by double-clicking the file:

```
python3 -m http.server
```

Run that in the repository folder, then open http://localhost:8000/web/ in a browser. (GitHub Pages hosting comes in the next step.)

- **Setup:** choose 2–4 seats; each is a human (pass and play on one screen) or a computer strategy from the simulator. The seed decides every shuffle: play the same seed again after changing a rule to compare.
- **Rules settings** changes rule numbers for your next game in this browser only. "Download rules-config.json" gives you a file to put in `data/` to make the change permanent.
- **Undo** takes back the last human move. **Download log** saves the whole game log as text. The game is saved in the browser as you play.

## Quick how-to

- **Change a card:** edit it in `data/game-data.json` (for example a timber sale's `stumpage`, or a machine's `new` price), then rebuild the printed cards.
- **Change a rule number:** edit `data/rules-config.json`. Each entry has a note (the key starting with `_`) saying what it does. Rules sentences printed on cards (player aid, the wet-ground footer on weather cards, the forwarder note, the mill quota line, award value) update automatically.
- **Add art:** put a 960×640 JPEG in `art/` named after what it shows (`sale-bottom.jpg` for bottomland sales). The build copies it into `cards/art/` and uses it; anything without art keeps its drawn picture.
- **Rebuild the printed cards:** `python3 gen/build.py` (Python 3.12 or newer). It checks the data first and stops with a plain message if something is misspelled. `python3 gen/check.py` runs only the check.
- Money everywhere is in thousands of dollars: `38` means $38k.
