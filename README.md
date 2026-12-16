# Northeast Logging Game

A euro-style board game about running a Northeastern US logging company: 2–4 players, 2 years (8 seasons), about 45–60 minutes. Designed by Gabe DeBrita.

## What's here

| Folder | What it holds |
|---|---|
| `docs/design-document.md` | The current rules and design notes. Exported from the live design doc in Claude; that doc is the master copy. |
| `data/` | **The one source of truth.** `game-data.json` holds every card and component (timber sales, machines, weather, market events and conditions, awards, mills). `rules-config.json` holds the rule numbers still being tested (actions per season, starting cash, upkeep, loans, wet-ground rule, market sizes, mill yards...). |
| `gen/` | Python scripts that draw the printed cards from `data/`. Run `python3 gen/build.py` to rebuild `cards/`. |
| `cards/` | The generated card and board sheets (HTML) and the design-canvas layout (`canvas.json`). Open any `.dc.html` file in a browser to view it. |
| `web/` | The computer version: a single web page, no server or accounts. `web/js/engine.js` is the rules, `web/js/ai.js` the computer players, `web/js/ui.js` the screens, `web/js/cards.js` and `web/js/pieces.js` how cards and pieces are drawn. Assumptions where the rules are unclear: `docs/digital-assumptions.md`. |
| `sim/` | Strategy simulators used for balance testing. `game2.py` is the current one: full game, 9 AI strategies, and a `RULES` dict of rule toggles. The `t*.py`, `exp*.py` and `smallfix*.py` files are past experiments. |
| `art/` | Card art made with ChatGPT. `art/*.jpg` are the web-sized versions used on cards, `art/originals/` the full-size downloads, and `art/shotlist.md` the list of art done and still to make. |

## Play

**Online:** https://debritagm-sudo.github.io/boardgame/ (works on a phone, tablet or computer, once GitHub Pages is switched on: see *Hosting* below).

- **Setup:** choose 2–4 seats; each is a human (pass and play on one screen) or a computer strategy from the simulator. The seed decides every shuffle: play the same seed again after changing a rule to compare.
- **Rules settings** changes rule numbers for your next game, in this browser only. "Download rules-config.json" gives you a file to put in `data/` to make the change permanent for everyone.
- **The table:** the other companies sit across the top, the central board (timber market, equipment lot, weather, market events, conditions, awards) and the mills in the middle, and your company at the bottom, with the pieces drawn as on the table: logs and bundles, coins, loan and equipment notes, reputation discs. Click any card to see it full size. On a laptop it all fits one screen (the table shrinks a little if the window is short); on a phone it scrolls.
- **Undo** takes back the last human move. **Download log** saves the whole game log as text. The game saves itself in the browser as you play.

## Status

- Rules: mostly settled; open questions are listed in the design document.
- Cards: every card is drafted; art is being added a few images a day.
- Card data: all in `data/`. The printed cards and the computer game are both built from it.
- Computer version: playable, with automated tests against the simulator.

Money everywhere is in thousands of dollars: `38` means $38k, always a whole number.

## How to change a card

1. Open `data/game-data.json` (on GitHub: open the file, click the pencil icon).
2. Find the card. Timber sales are under `timberSales` (each has an `id` like `pine-03` and its `name`); machines under `machines`; then `weather`, `marketEvents`, `marketConditions`, `awards` and `mills`.
3. Change the value, for example a sale's `"stumpage": 38` or a machine's `"used": {"price": 40, "resale": 28}`.
4. Rebuild the printed cards (below) and commit both `data/` and `cards/`.

The computer game picks the change up straight away. Things to know:

- Keep the punctuation: quotes around words, commas between entries. If you break it, the check (below) tells you where.
- For market events and conditions, the wording on the card is in `text` and the number the game uses is in `effect`. Change both.
- Each card's `count` (weather, events) is how many copies are in the deck.
- A sale's `stumpage` and `bond` are what's printed; they aren't recalculated from the logs.

## How to change a rule number

Open `data/rules-config.json`. Every rule has a note next to it (the entry starting with `_`) saying what it does; numbers marked PLACEHOLDER are guesses where the design document says TBD.

Examples: `actionsPerSeason`, `startingCash`, `loans`, `upkeepPerSeason`, `wetGround` (including the forwarder rule), `contracts`, `timberMarket`, `scouting`, `millsByPlayerCount`, `millYard`.

- **Printed cards:** the rules sentences printed on cards come from this file: the player aid, the wet-ground footer on weather cards, the forwarder note, the mill quota line and the award value. Rebuild the cards after a change.
- **Try before committing:** to test a change without editing the file, use **Rules settings** in the game, play, then "Download rules-config.json" if you want to keep it.
- **Card text that doesn't update:** the "Deer season: no work Nov–Dec." line on sale cards is fixed text. If you change `deerSeason`, change that sentence in `gen/sales.py` too.

## How to add new art

Put a JPEG (960×640 is what the cards use) in `art/`, named after what it shows. Both the printed cards and the game pick it up by name. Anything without art keeps its drawn picture (printed cards) or a plain colored panel (game).

| Art for | File name |
|---|---|
| Timber sale type | `sale-pine.jpg`, `sale-swamp.jpg`, `sale-mixed.jpg`, `sale-bottom.jpg`, `sale-sugar.jpg`, `sale-walnut.jpg` |
| Machine (game) | `machine-<id>.jpg`: `saw`, `sskid`, `mskid`, `bskid`, `sfwd`, `bfwd`, `bell`, `fb`, `proc`, `slash` |
| Mill (game) | `mill-hardwood.jpg`, `mill-softwood.jpg` |
| Weather (game) | `weather-<art>.jpg`, where `<art>` is the weather card's `art` in `game-data.json`: `mud`, `drying`, `earlydry`, `dry`, `storm`, `washout`, `clear`, `rain`, `noreaster`, `freeze`, `thaw` |

Then rebuild the printed cards, which copies the art into `cards/art/`. So far only timber sale art appears on the printed cards; machines, mills and weather there are still drawn.

## How to rebuild the printed cards

```
python3 gen/build.py
```

This needs Python 3.12 or newer. It checks `data/` first and stops with a plain message if something is misspelled, then rewrites the sheets in `cards/`.

- `python3 gen/check.py` runs only the check.
- `python3 gen/build.py --check` tells you whether `cards/` is up to date with `data/` without changing anything.

## Tests

The tests check the game's rules engine and compare it with the Python simulator. They need [Node.js](https://nodejs.org) 22 or newer, plus Python 3.

```
npm test
```

- **Simulator comparison** (`tests/simulator.test.js`):
  - For seeds 1–5, `sim/game2.py` computes crew production on every density, output on shut-down ground, upkeep, fuel, resale, automatic loans, final scores with awards, and how each computer strategy values timber sales. The game's engine must give identical answers.
  - Whole games can't match: the simulator has no mill boards, bonds, events or weather cards.
  - The test output also lists where `data/` differs from the simulator's built-in numbers (today: the upkeep balance pass and loan interest).
- **Engine checks** (`tests/engine.test.js`):
  - whole games at 2–4 players with rule variants;
  - the same seed gives the same game;
  - undo safety;
  - scouted cards staying hidden;
  - bonds and deadlines, system fit, machine swaps and full bundles.
- **Balance report:** `npm run compare` prints each strategy's win rate in the simulator and in the game side by side (`npm run compare -- 1000 2` for 1000 two-player games). It's a report, not a test.

On GitHub, all of this runs by itself on every pull request (`.github/workflows/checks.yml`). A green tick means the data is valid, the printed cards are up to date and every test passes.

## Hosting

The game is a plain web page, served by GitHub Pages straight from the `main` branch. Turn it on once:

1. On GitHub, open the repository and click **Settings** (top right of the repository tabs).
2. In the left sidebar, click **Pages**.
3. Under **Build and deployment**, set **Source** to **Deploy from a branch**.
4. Under **Branch**, choose **main** and **/ (root)**, then click **Save**.
5. After a minute or two the page shows "Your site is live at https://debritagm-sudo.github.io/boardgame/".

Every merge to `main` updates the site within a couple of minutes.

To play from your own computer instead, run `python3 -m http.server` in the repository folder and open http://localhost:8000/web/. The game reads `data/`, so double-clicking `web/index.html` won't work.

## Rules master copy

`docs/design-document.md` in this repository is the master copy of the rules. The design doc in Claude is a copy kept in step with it.
