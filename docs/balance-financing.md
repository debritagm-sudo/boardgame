# Balance check: equipment financing and dealer orders (Dec 16, 2026)

Run with the browser game's own rules engine (`web/js`), its 9 computer strategies, 800 games per row, strategies drawn at random for each seat. Script: `tests/exp-financing.mjs`; raw results: `docs/balance-financing-results.jsonl`.

Numbers are **win share × number of players**: 1.00 is a fair share, 2.00 means twice its share. Differences under about 0.2 are noise at this sample size.

## 4 players

| Rules | Hand | Walnut | Bell | CTL | Buncher | Adaptive | Conservative | Rush | Softwood | Spread without softwood |
|---|---|---|---|---|---|---|---|---|---|---|
| Neither rule | 1.06 | 1.54 | 1.03 | 0.80 | 0.61 | 1.91 | 1.39 | 0.54 | 0.04 | 1.37 |
| **Both (current)** | **0.36** | 1.10 | **1.69** | 0.86 | **1.63** | 1.20 | 1.04 | 1.08 | 0.07 | 1.33 |
| Dealer orders only | 0.89 | 1.66 | 1.39 | 0.35 | 0.87 | 1.58 | 1.67 | 0.59 | 0.11 | 1.32 |
| **Financing only** | 0.89 | 1.14 | 1.28 | 0.84 | 1.00 | 1.59 | 1.33 | 0.87 | 0.08 | **0.75** |
| Both, note interest $2k | 0.72 | 1.46 | 1.50 | 0.40 | 1.11 | 1.46 | 1.48 | 0.69 | 0.09 | 1.10 |
| Both, 50% down | 0.55 | 1.08 | 1.56 | 0.72 | 1.68 | 1.34 | 1.10 | 0.85 | 0.14 | 1.33 |
| Both, dealer premium $10k | 0.51 | 1.13 | 1.61 | 0.75 | 1.54 | 1.33 | 1.11 | 0.85 | 0.12 | 1.25 |
| Both, $2k interest + $10k premium | 0.67 | 1.52 | 1.25 | 0.42 | 1.18 | 1.79 | 1.59 | 0.48 | 0.06 | 1.37 |
| Both, $2k interest + 50% down | 0.61 | 1.40 | 1.39 | 0.51 | 1.30 | 1.53 | 1.52 | 0.66 | 0.08 | 1.02 |

## 2 players

| Rules | Hand | Walnut | Bell | CTL | Buncher | Adaptive | Conservative | Rush | Softwood |
|---|---|---|---|---|---|---|---|---|---|
| Neither rule | 1.20 | 1.34 | 0.92 | 0.94 | 0.92 | 1.34 | 1.29 | 0.66 | 0.38 |
| Both (current) | 0.79 | 1.15 | 1.36 | 0.88 | 1.21 | 1.15 | 1.14 | 0.97 | 0.32 |
| Financing only | 1.06 | 1.34 | 1.10 | 0.76 | 1.03 | 1.37 | 1.27 | 0.86 | 0.27 |

## Findings

1. With both rules, the big crews (Bell, feller-buncher) go from weak to the strongest, and the small hand crew drops to about a third of its share at 4 players. The Bell crew wins 42% of the 4-player games it's in, not the 60% noted earlier, but it is still the top strategy.
2. **Financing alone is the most even setup tested**: no strategy except softwood is below 0.84 or above 1.59 at 4 players. Big crews reach a fair share without crushing the hand crew.
3. Dealer orders are what tip it. On their own they don't help the big crews much, but combined with financing they make expensive machines both available and affordable at once.
4. Softwood-only wins almost never (0.04–0.14 at 4 players) under every rule set. It is now the largest imbalance in the game.

Caveat: these are scripted computer strategies. People may use dealer orders differently, so playtests should confirm.
