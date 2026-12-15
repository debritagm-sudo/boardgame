# Northeast Logging Game

A euro-style board game about running a Northeastern US logging company: 2–4 players, 2 years (8 seasons), about 45–60 minutes. Designed by Gabe DeBrita.

## What's here

| Folder | What it holds |
|---|---|
| `docs/design-document.md` | The current rules and design notes. Exported from the live design doc in Claude; that doc is the master copy. |
| `gen/` | Python scripts that generate every card and board. All card data (names, prices, machine rates, mill slots, counts) currently lives in these scripts. Run `python3 gen/build.py` to rebuild `cards/`. |
| `cards/` | The generated card and board sheets (HTML) and the design-canvas layout (`canvas.json`). Open any `.dc.html` file in a browser to view it. |
| `sim/` | Strategy simulators used for balance testing. `game2.py` is the current one: full game, 9 AI strategies, and a `RULES` dict of rule toggles. The `t*.py`, `exp*.py` and `smallfix*.py` files are past experiments. |
| `art/` | Card art made with ChatGPT. `art/*.jpg` are the web-sized versions used on cards, `art/originals/` the full-size downloads, and `art/shotlist.md` the list of art done and still to make. |

## Status

- Rules: mostly settled; open questions are listed in the design document.
- Cards: every card is drafted; art is being added a few images a day.
- Computer version: not started. The plan is to move all card data into `data/game-data.json` and test rule numbers into `data/rules-config.json`, so the printed cards and the computer game are both built from the same files.
