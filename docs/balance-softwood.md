# Balance check: softwood prices and production (Dec 16, 2026)

Run with the browser game's rules engine, its 9 computer strategies and dealer orders off. Script: `tests/exp-softwood.mjs`. Numbers are **win share × number of players** (1.00 = fair share). At 400 games, differences under about 0.25 are noise; at 800, under about 0.2.

**Adopted:** softwood mill prices +$1k a load and crews 1.25× faster on pine and swamp sales. The softwood strategy goes from 0.06–0.13 to 0.85–0.92, and the spread between best and worst strategy is 0.32 at 2 players (tied with +$1k alone, 0.31, which leaves softwood weaker at 4 players) and 0.83 at 4 players, among the lowest tested.

## Why softwood lost

- A pine sale has about 35 loads at $1k stumpage each; a mixed hardwood sale about 15 loads for the same total stumpage. Both earn a similar margin per sale, but softwood takes over twice the machine time and mill space to earn it.
- At the same crew speed, softwood netted about half what hardwood does per load.
- The old computer softwood player also played badly (big forwarder first, then 4 seasons of chainsaw output). Its plan was changed to a feller-buncher, big skidder and slasher crew, the best of three tested. It still lost almost every game before the rule changes, so the problem was the rules.

### 2 players, 800 games

| Price change | Speed | Hand | Walnut | Bell | CTL | Buncher | Adaptive | Conservative | Rush | Softwood | Spread |
|---|---|---|---|---|---|---|---|---|---|---|---|
| +$0k | ×1 | 1.07 | 1.29 | 1.13 | 0.91 | 0.79 | 1.29 | 1.11 | 0.96 | 0.50 | 0.79 |
| +$0k | ×1.5 | 1.07 | 1.13 | 1.10 | 0.92 | 0.94 | 1.23 | 1.04 | 0.93 | 0.68 | 0.55 |
| +$0k | ×2 | 0.92 | 0.91 | 1.31 | 1.08 | 0.91 | 1.23 | 0.93 | 0.92 | 0.82 | 0.49 |
| +$1k | ×1 | 1.10 | 1.12 | 1.08 | 0.83 | 1.07 | 1.10 | 0.92 | 0.97 | 0.81 | 0.31 |
| +$1k | ×1.25 | 0.83 | 1.11 | 1.14 | 0.81 | 1.02 | 1.03 | 1.04 | 1.11 | 0.92 | 0.32 |

### 4 players, 800 games

| Price change | Speed | Hand | Walnut | Bell | CTL | Buncher | Adaptive | Conservative | Rush | Softwood | Spread |
|---|---|---|---|---|---|---|---|---|---|---|---|
| +$0k | ×1.5 | 0.64 | 0.97 | 1.49 | 1.03 | 0.96 | 1.22 | 1.04 | 1.01 | 0.62 | 0.87 |
| +$0k | ×1.75 | 0.56 | 1.03 | 1.48 | 1.07 | 0.91 | 1.12 | 1.02 | 1.05 | 0.78 | 0.93 |
| +$0k | ×2 | 0.52 | 0.78 | 1.33 | 1.15 | 1.06 | 1.06 | 0.97 | 1.17 | 0.98 | 0.81 |
| +$1k | ×1 | 0.53 | 1.02 | 1.48 | 0.92 | 1.00 | 1.19 | 1.03 | 1.13 | 0.70 | 0.96 |
| +$1k | ×1.25 | 0.53 | 0.90 | 1.36 | 1.00 | 1.18 | 1.03 | 0.84 | 1.31 | 0.85 | 0.83 |

### 4 players, 400 games (first grid)

| Price change | Speed | Hand | Walnut | Bell | CTL | Buncher | Adaptive | Conservative | Rush | Softwood | Spread |
|---|---|---|---|---|---|---|---|---|---|---|---|
| +$0k | ×1 | 0.66 | 1.39 | 1.48 | 0.71 | 0.99 | 1.32 | 1.28 | 0.83 | 0.29 | 1.19 |
| +$0k | ×1.5 | 0.76 | 0.99 | 1.41 | 1.02 | 1.00 | 1.16 | 0.94 | 1.04 | 0.69 | 0.73 |
| +$0k | ×2 | 0.66 | 0.69 | 1.42 | 1.15 | 1.01 | 1.05 | 0.97 | 1.23 | 0.85 | 0.76 |
| +$1k | ×1 | 0.53 | 1.00 | 1.42 | 0.87 | 0.93 | 1.23 | 1.00 | 1.26 | 0.79 | 0.89 |
| +$1k | ×1.5 | 0.40 | 0.83 | 1.31 | 1.25 | 1.16 | 0.84 | 0.76 | 1.19 | 1.32 | 0.92 |
| +$1k | ×2 | 0.40 | 0.49 | 1.62 | 1.06 | 1.12 | 0.85 | 0.79 | 1.38 | 1.40 | 1.21 |
| +$2k | ×1 | 0.46 | 0.62 | 1.61 | 1.09 | 1.14 | 0.84 | 0.70 | 1.65 | 0.98 | 1.20 |
| +$2k | ×1.5 | 0.47 | 0.33 | 1.41 | 1.21 | 1.20 | 0.85 | 0.63 | 1.56 | 1.37 | 1.23 |
| +$2k | ×2 | 0.42 | 0.42 | 1.44 | 1.40 | 1.20 | 0.89 | 0.50 | 1.18 | 1.56 | 1.14 |

## Check of the committed files

A fresh 800-game run of the committed data and rules (different seeds from the experiment):

| Players | Hand | Walnut | Bell | CTL | Buncher | Adaptive | Conservative | Rush | Softwood | Spread |
|---|---|---|---|---|---|---|---|---|---|---|
| 2 | 0.98 | 1.17 | 1.13 | 0.94 | 0.89 | 1.07 | 0.97 | 1.09 | 0.72 | 0.45 |
| 4 | 0.47 | 0.95 | 1.61 | 1.02 | 1.28 | 1.10 | 0.77 | 1.08 | 0.76 | 1.14 |

Softwood is fixed at both counts (from about 0.1 to 0.7–0.9). The 2-player game is close to even. The 4-player game is not: see below.

## Still open

At 4 players the Bell crew wins 1.4–1.6 times its share and the small hand crew about half its share in every option and run. Run-to-run differences of 0.25 between seeds also show these 4-player numbers are noisier than the sample size suggests. This is the next balance problem to look at.
