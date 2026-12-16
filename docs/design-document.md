# Northeast Logging Game: Design Document

Dec 10, 2026 · @Gabe

## Overview and design goals

Players run competing logging companies in the Northeastern US over 2 years (8 seasonal rounds), buying timber sales and equipment and delivering wood to mills, measured in loads. The winner is the player who made the best business decisions: balancing risk and reward against conservative practice.

| Attribute | Target |
| --- | --- |
| Genre | Medium-weight euro |
| Players | 2–4; must play well at both 2 and 4 |
| Play time | 45–60 minutes |
| Audience | Adult board gamers with general knowledge of the logging industry |
| End goal | Personal table copy that looks good (print-on-demand quality) |
| Solo mode | None |

**Design pillars**

- **Appreciation for the difficulty of the business.** Tight, but always with meaningful options. A bad situation is a puzzle, not a punishment.
- **Multiple viable strategies.** A small, nimble, low-overhead company with high margins can compete with a large, high-production company that wins on efficiency.
- **Different strategy every game.** Setup variability changes the puzzle; mid-game randomness stays limited and mostly forecastable so skill decides the winner.
- **Fun to build your company.** Engine building through equipment, from a chainsaw crew to a mechanized operation.
- **Realism level: in between.** The shape of the business is true (fixed costs, weather, quotas, margin vs. volume, stumpage vs. delivered price); numbers and details are simplified.
- **Indirect interaction only** in the core game: players compete for sales, mill slots and equipment.
- **No player elimination.** Everyone plays to the end.

**Core tension:** big operators carry high fixed costs (equipment payments) that run whether or not wood moves. Good weather and open markets favor them; bad weather and mill quotas favor small operators with paid-off iron.

## Components

The game uses a mix of boards, cards, wooden pieces and coins, and no dice; all randomness comes from cards.

| Component | Contents | Notes |
| --- | --- | --- |
| Central board | Kept small: season track, timber market, equipment lot, this season's weather and the market forecast. Mill boards (with prices, slots and yard tracks), market conditions and end-game awards sit beside it |  |
| Player boards (4) | Machine slots, reputation track, loan track, equipment-note track |  |
| Timber sale deck | Sale cards (see Timber sales) | Count TBD |
| Equipment deck | \~30 specific machines, double-sided new/used | Small and medium skidders are used-only |
| Weather decks (4) | One deck per season | Composition TBD |
| Market event deck | Forecast events and Breaking news events | Includes fuel and price swings, one employee-injury card |
| Mill boards | Pool of 5–6, split into hardwood and softwood stacks |  |
| Market condition cards | Pool of \~10 | 2 drawn per game |
| End-game award cards | Pool of \~6 | 3 drawn per game |
| Wooden logs | Unit of wood is the load. Hardwood: round cylinders, 1 load each, in hard maple, red oak and black walnut colors. Softwood: square sticks (1 load) and flat bundles (5 loads) the size of five sticks side by side, exchangeable at any time | Placed on sale cards, moved to mill slots |
| Coins | Metal or plastic | Money |

**Look and feel:** consider print-on-demand for cards, boards and box, real photos of equipment and woods for card art, and log-shaped wooden pieces. Real equipment brands are likely fine for a private copy; fictional stand-in brands avoid trademark questions if the game is ever shared more widely.

### Card counts

The core game has 188 cards plus 10 mill boards; all money is shown in thousands of dollars ($35k); the timber sale deck is sized from simulation (a 4-player game reveals about 74 sale cards, a 2-player game about 39).

| Deck | Cards | Mix |
| --- | --- | --- |
| Timber sales | 60 | 18 mixed hardwood, 14 pine plantation, 9 bottomland hardwood, 9 maple sugarbush, 5 swamp softwood, 5 walnut job; each with its own landowner name |
| Equipment | 30 | 4 each: medium skidder (used only), Bell harvester, slasher, big skidder. 3 each: small forwarder, big forwarder, feller-buncher, processor. 2 small skidders (used only) |
| Starting crews | 12 | 8 chainsaw crews, 4 small skidders |
| Weather | 40 | 10 per season. Spring: 5 mud season, 4 drying out, 1 early dry spell. Summer: 5 dry spell, 4 thunderstorms, 1 washout. Fall: 5 crisp and clear, 4 steady rain, 1 nor'easter. Winter: 8 hard freeze, 2 January thaw |
| Market events | 20 | 14 forecasts, 6 breaking news |
| Market conditions | 10 | 2 drawn per game |
| End-game awards | 6 | 3 drawn per game |
| Mill boards | 10 | 6 hardwood, 4 softwood (10 boards) |
| Player aids | 4 | One per player |

- If 4-player playtests run through the sale deck, cut scouting to "draw 2, keep 1" before adding cards.
- Open: when the market refreshes 2 sales each season, discard the oldest (recommended) or the newest.

### Drafted card content (needs review)

Every unique card is drafted on the component canvas; these lists are first drafts to playtest.

- **Market events, forecasts (14):** Strong Maple Market, Maple Glut, Oak Export Boom, Oak Slump, Veneer Buyer in Town, Walnut Market Cools, Housing Starts Up, Pallet Slump, Flooring Demand, Mill Expansion, Saw Line Rebuild, Fuel Prices Easing, Diesel Shortage Ahead, Interest Rates Rise.
- **Market events, breaking news (6):** Diesel Price Spike, Mill Yard Fire, Trucking Squeeze, Equipment Auction, Lost-Time Accident (hits only players who worked shut-down ground), Landowner Referral.
- **Market conditions (10):** High Fuel Prices, Cheap Fuel, Strong Hardwood Market, Softwood Boom, Tight Credit, Easy Credit, Dealer Discounts, Wet Year, Mild Winter, Labor Shortage.
- **End-game awards (6, +10 each):** Volume King, Specialty Wood, Good Neighbor, Debt Free, Steady Producer, Iron Collector.
- **Mill boards:** Catskill Hardwood Lumber (walnut buyer), Stony Brook Flooring (maple and oak), Ridgeline Veneer (top walnut prices, few slots, no oak), Valley Pallet & Grade (takes anything, pays less), Mohawk Valley Pine (softwood plus low-grade maple), North Branch Stud Mill (softwood only, pays more), Delaware River Hardwoods (best oak prices), Twin Hollow Sawmill (few slots, never goes on quota), Schoharie Post & Pole (+$2k per full bundle), Adirondack Log Home Co. (top softwood price; the full-bundles-only restriction was removed Dec 2026).
- **Machine prices (realistic scale, new / used):** Bell harvester 60/40 (fells 6 a month), slasher 50/34, big skidder 55/37, small forwarder 30/20, big forwarder 80/54, feller-buncher 120/80, processor 140/95; medium skidder 15 and small skidder 6 used only. Only the feller-buncher ratio is confirmed.

## Setup and setup variables

Every player starts with an identical company; replayability comes from setup variables that are visible before the first round.

**Starting company (identical for all players)**

- Starting cash: TBD
- Starting equipment: TBD (likely a chainsaw crew and a small used skidder)
- Starting reputation: TBD

**Setup variables (drawn each game, visible to all)**

- **Market conditions:** draw 2 of \~10 (e.g., high fuel prices, strong maple market, weak softwood market). These set the economic paradigm everyone plays in.
- **Mill boards:** draw from a hardwood stack and a softwood stack so every species always has an outlet.
- **End-game awards:** draw 3 of \~6.
- **Equipment lot:** a random face-up row from the equipment deck.
- **Timber market:** a random face-up row of sales.

**Variant to test later:** open draft of company profiles. Lay out player count + 1 or 2 profiles face up; players pick in reverse turn order.

## Round structure

The game lasts 2 years of 4 seasons each (8 rounds); each season runs through the same four phases.

1. **Season setup:** refresh the timber market and equipment lot; reveal the next market event into the forecast slot; reveal weather card 1 of 3.
2. **Action phase:** in turn order, players take one action at a time around the table until each has taken 3 actions.
3. **Production:** for each of the 3 months, reveal that month's weather (month 1 is already showing). Affected players decide whether to work wet ground. Crews produce; players deliver loads to mill slots in turn order.
4. **Upkeep:** pay equipment payments and loan interest; check contract deadlines; update mill yards and quotas; pass the first-player marker to the left.

**Main actions (3 per season; repeats allowed)**

- **Buy a timber sale** from the face-up market
- **Scout:** draw 3 sales privately, keep at least 1 (hidden from other players)
- **Buy equipment** from the lot
- **Sell equipment** (resale value from the bank; machine goes to the lot on its used side)

**Free actions (any time on your turn)**

- Take or repay an operating loan
- Repay an equipment note ($20k)
- Pay an extension fee on a sale contract
- Trade 5 softwood sticks for a bundle, or a bundle for 5 sticks

**Turn order:** fixed rotation; the first player passes to the left each season. Simulation showed reputation-based turn order snowballed for the leader (the big operator won 95% of 4-player games), so it was dropped.

**Time budget:** at 4 players, 3 actions per season is about 96 turns per game. That puts the game at roughly 50–70 minutes. Cut to 2 actions if walkthroughs show it running long.

## Timber sales

Players get sales from a public face-up market or by scouting privately; there is no bidding, and stumpage is printed on each card.

**Sale card attributes**

| Attribute | Purpose |
| --- | --- |
| Volume | Number of loads (wood pieces) placed on the card when taken |
| Species mix | Hard maple, red oak, black walnut, softwood |
| Density | Low / medium / high; modifies production by machine size |
| Ground type | Upland/well-drained, bottomland/wet, frozen-only; decides weather effects |
| Workable seasons | Season icons (e.g., Summer, Fall, Winter frozen only) |
| Deer season restriction | No work for part or all of fall |
| Stumpage | Fixed printed price |
| Contract term | Seasons allowed to complete the sale |
| Reputation requirement | Optional; some sales need minimum reputation |
| Landowner name and art | Flavor only, no rules |

**Contracts**

- A **performance bond** is paid when the sale is taken and returned when it's completed.
- An **extension fee** buys more time.
- Missing the term forfeits the bond and costs reputation.

**Design intent:** density makes sale choice strategic. A high-density white pine plantation suits big, fast equipment; a small, low-density black walnut job suits a small, high-margin operator. Season icons and deer restrictions make players build a backlog that covers every season, which ties up cash.

**Open:** a possible low-grade removal cost on some sales, to keep junk-wood drag without a pulp market.

## Equipment and production

A crew's output each month equals its slowest process (fell, extract, buck), adjusted for density and weather; every machine comes with its own operator.

**Machines and the processes they cover** (loading is left out of the core game)

| Machine | Fell | Extract | Buck | New or used |
| --- | --- | --- | --- | --- |
| Chainsaw | Slowest |  | Slowest | New |
| Bell harvester | 2nd |  |  | TBD |
| Processor | 3rd |  | Middle | New/used |
| Feller-buncher | Fastest |  |  | New/used |
| Small skidder |  | Slowest |  | Used only |
| Small forwarder |  | 2nd |  | New/used |
| Medium skidder |  | 3rd |  | Used only |
| Big forwarder |  | 4th |  | New/used |
| Big skidder |  | Fastest |  | New/used |
| Slasher |  |  | Fastest | New/used |

**Production rules**

- **Bottleneck:** output = rate of the slowest process.
- **Two-process machines:** a chainsaw crew covers one slot only. A processor fells and bucks in one pass, filling the fell and buck slots at its full rate (6 loads a month). Simulation showed the old split-effort rule made cut-to-length unwinnable (0% of games); without the split, all four strategies win games in 4-player play (small 25%, mid 24%, cut-to-length 15%, big 36%).
- **Density:** big machines gain on high-density sales and lose on low-density ones; small machines are about the same everywhere.
- **Softwood speed (added Dec 2026):** crews cut pine plantation and swamp softwood sales at 1.25× their rate, rounded down (a 10-load crew cuts 12, a 6-load crew 7, a chainsaw crew still 2). Uniform plantation stems cut faster than hardwood selection work.
- **System fit:** forwarder crews must buck in the woods (chainsaw or processor). Skidder crews buck at the landing (slasher or chainsaw). The chainsaw fits either system.
- **Ground impact:** forwarders work shut-down ground at full output instead of half, but still lose 1 reputation per month. (Free wet-ground work made cut-to-length win 63% of 4-player games in simulation.)
  - **Upkeep (balance pass):** big machines pay $2k more upkeep per season (feller-buncher, processor and big forwarder $6k; big skidder and slasher $5k); hand crews pay $1k. In a 9-strategy simulation this cut the balance spread from 0.84 to 0.52, with every strategy except softwood-only winning 8–45% of its 4-player games.

**Crew rules**

- Each player has exactly one crew.
- The crew works one timber sale at a time.
- A player can't own two of the same machine type. Buying a new one (e.g., a feller-buncher) means selling the old one to the lot.
- The crew has one slot per process: fell, extract, buck. The one exception to "no duplicates" is the chainsaw crew: a player may own two (one felling, one bucking), since they're people rather than machines. A processor still splits its effort between felling and bucking. Starting crew: two chainsaw crews and a small skidder.

**Machine card contents:** name, new/used side, size class, process rates, purchase price, financed payment per season, resale value, fuel use, density modifier, and sometimes a personality trait (e.g., fuel sipper, low ground impact).

**Equipment lot:** a face-up row in the style of Wingspan that refreshes each season. Machines sold back return to the lot on their used side. The bank pays the seller resale value; the buyer pays the printed used price. Option: machines unsold for a season get a discount token.

**Financing:** buying a machine on credit adds a fixed payment every season. This is the main burden on big operators.

- **Equipment financing (added Dec 2026):** when a machine costs more than your cash, pay at least ¼ of the price down (rounded up) and take $20k equipment notes for the rest. Each equipment note costs $1k interest per season (half the operating-loan rate) and counts −$20k in the final score; repay one for $20k as a free action. Market events that change loan interest affect operating loans only.
- **Dealer orders (tested and dropped Dec 2026):** ordering any machine left in the deck for +$5k made big crews reliable, but combined with financing the Bell and feller-buncher crews became the strongest strategies and the small hand crew fell to about a third of its fair share. Financing alone gave the most even game of the setups tested (`docs/balance-financing.md`). The rule stays in the computer game as an option that is off (`dealerOrder.enabled`).

## Weather and seasons

Weather is shared by all players and drawn from a separate deck for each season; how it affects a player depends on each sale's ground type.

| Season | Character | Key risk |
| --- | --- | --- |
| Spring | Mud season; many sales unworkable, low production | Few workable jobs; well-drained spring sales are valuable |
| Summer | Dry, high production, most sales workable | Long good-weather runs fill mill yards and trigger quotas |
| Fall | Good conditions | Deer season restrictions shut down some sales |
| Winter | Frozen ground opens wet sites; snow does not stop or slow logging | January thaw shuts down frozen-only sales |

**Weather draws:** 3 cards per season, one per month. Month 1 is revealed before the action phase; months 2 and 3 are revealed during production.

**Wet-ground decision:** when bad weather hits a sale, its owner decides right then whether to keep working (producing, but losing reputation) or shut down. Big operators feel pressure from fixed payments; small operators can afford to wait.

**Fairness rule:** players know each seasonal deck's composition (e.g., 2 thaw cards out of 8 in winter), so risks such as the January thaw are calculated rather than a gotcha.

## Mills and markets

Mills buy any species they accept, up to a limited number of delivery slots per season; quotas remove slots as mill yards fill.

**Mill boards**

- Drawn each game from a hardwood stack and a softwood stack.
- Each board shows species accepted and prices, delivery slots per season (scaled by player count), yard-fill threshold, and an optional quirk.
- Hardwood mills have few slots and high prices; 2-player games use one hardwood mill (about 13 slots a season) and 3–4 player games use two. Simulation showed 2-player hardwood capacity is the main lever on the small operator: at 18 slots it won 4% of 2-player games, at 13 it wins about half. Softwood mills have bundle-shaped slots that each hold 1 bundle or 5 sticks, in any mix (14 slots in 2-player games, 20 in 3–4). A partly filled slot must be topped up before a new one is started; prices are per load, and a bundle pays 5×.
- Distance to the mill does not matter.

**Quotas:** deliveries and good-weather months fill each mill's yard track. When it crosses its threshold, the mill closes delivery slots. Leaders who deliver the most wood fill yards fastest, so quotas also act as a catch-up mechanism.

**Undeliverable wood:** stays decked at the landing until a later season. Open question: whether decked hardwood loses value over summer from stain.

**Prices:** each mill board prints its prices; market conditions and market events adjust them with ± tokens placed on the mill board.

**Softwood balance (Dec 2026):** softwood mill prices were raised $1k a load (Mohawk Valley Pine $4k, North Branch Stud Mill $5k, Schoharie Post & Pole $4k plus its bundle bonus, Adirondack Log Home Co. $6k) together with the softwood speed rule. Before, a softwood-only operator won about 1–3% of 4-player games even when played well; with both changes it wins close to its fair share at 2 and 4 players without pushing any other strategy out (`docs/balance-softwood.md`).

- **Forecast events** are revealed a season ahead and can be large.
- **Breaking news** events take effect immediately and are modest or temporary.
- Players know roughly how many breaking-news cards are in the deck.

**Buying model:** open buying. Mills post no specific orders in the core game.

## Money, reputation and scoring

The winner has the highest final score: cash + equipment resale values − debt (loan notes and equipment notes) + end-game awards.

**Money**

- No bankruptcy. Operating loans are always available, with interest each season.
- Equipment financing (fixed payment per machine) is separate from operating loans.
- Optional realism layer: a credit limit on operating loans tied to equipment resale value. Test whether it stifles the big-operator strategy.

**Reputation**

- Lost by working wet ground in bad weather and by missing contract deadlines.
- Mid-game effects: some sales (e.g., walnut and sugarbush jobs) require minimum reputation. Reputation does not set turn order.
  - No reputation is gained for finishing sales; gains that scale with volume favor the biggest crew.

**End-game awards (draw 3 of \~6 each game)**

- Best reputation (favors careful, small operators)
- Most volume harvested (favors big, efficient operators)
- Most valuable specialty wood delivered (favors selective, high-margin operators)
- Remaining \~3 awards: TBD

**Scoring math:** each machine card shows a printed resale value, so there is no depreciation calculation.

## Open questions and next steps

The core structure is set; the next job is first-pass numbers, followed by a narrated walkthrough, then coded simulations to tune balance.

**Next steps**

- [ ] First-pass numbers: machine prices, payments, resale values and process rates; species prices; mill slots; stumpage ranges; loan terms; starting cash. Ratios matter more than real dollars.
- [ ] Timber sale deck contents: mix of maple, walnut, plantation and swamp sales
- [ ] Weather deck composition for each season
- [ ] Market condition pool (\~10) and end-game award pool (\~6)
- [ ] 2-player scaling: market sizes, mill slots, lot size
- [ ] Narrated walkthrough of one or two seasons to find rule gaps
- [ ] Coded simulation of thousands of games with bot strategies to check balance, luck vs. skill, and 2p vs. 4p behavior
- [ ] Paper prototype playtest at the table

**Open design questions**

- Low-grade removal cost on some sales: keep or drop?
- Does decked hardwood lose value over summer?
- Is January thaw the main winter disruption, or do extreme cold or road postings matter more?
- Credit limit on operating loans: needed in the core game?
- Price discount for equipment unsold on the lot?
- How the employee-injury event card triggers and is worded
- Is the Bell harvester new, used, or both?
- Naming: "processor" vs. "harvester" for the felling-and-bucking machine

## Expansion parking lot

These ideas are deliberately kept out of the core game; leave hooks (e.g., an unused icon spot on sale cards) so expansions can switch them on.

| Idea | Notes |
| --- | --- |
| Cube flow production | Loads move through zones on player boards; bottlenecks become visible |
| Loading and trucking | Fourth process; slasher and forwarder loading abilities become active |
| Crew and labor | Hiring, wages, retention |
| Equipment breakdowns and maintenance |  |
| Pulp and firewood markets |  |
| Landowner types with rules | State, private, industrial/TIMO |
| Mill orders and contracts | Delivery targets for bonuses |
| Cooperative play and subcontracting | Hire another player's idle crew and split the profit |
| Drafted company profiles | Open draft; could move into the core game as a variant |
