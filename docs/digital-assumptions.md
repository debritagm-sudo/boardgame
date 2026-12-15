# Computer version: assumptions

The computer game (`web/`) follows `docs/design-document.md` and the printed cards. Where they are unclear, silent or marked TBD, it does what's listed here. Numbers marked *(config)* come from `data/rules-config.json` and can be changed there or on the game's Rules settings screen. Everything else is how the code works today; tell me which ones to change.

## Which source wins

- **The printed card wins over the design doc when they disagree.**
  - The processor fills fell and buck at its full rate (one doc sentence says it splits its effort; the card and the production rules say full rate).
  - Deer season blocks fall month 3 and winter month 1 (the card says "no work Nov–Dec"; the simulator blocked fall months 2–3). *(config: `deerSeason`)*
  - Forwarders work shut-down ground at full output and still lose 1 reputation (the simulator used half output and no reputation loss). *(config: `wetGround`)*
- **The simulator was used for numbers the doc leaves TBD:**
  - starting cash $40k *(config)*;
  - starting reputation 5 *(config)*;
  - half output on shut-down ground rounds down to whole loads, minimum 1;
  - density changes fell and extract rates (never below 1) but not bucking.

## Setup

- Market conditions (2), awards (3) and mills are dealt at random from the seed. Mills: 2 players get 1 hardwood + 1 softwood mill; 3–4 players get 2 hardwood + 1 softwood *(config: `millsByPlayerCount`)*. Softwood mills open their dashed extra slots in 3–4 player games.
- Everyone starts with two chainsaw crews and a small cable skidder *(config: `startingCrew`)*, taken from the 8 + 4 starting cards. Leftover starting cards form a supply that players can buy chainsaw crews from ($3k).
- The equipment deck is the 30 machine cards in the design doc. A double-sided card enters the lot new side up; used-only machines enter used side up. The lot holds 4 machines and the timber market 4 sales *(config)*.
- Each season's weather deck is shuffled once and used for both years (3 cards a season, 6 of 10 used per game). Wet Year swaps that season's good-weather card for its most common shut-down card (spring: Early Dry Spell → Mud Season; fall: Crisp & Clear → Steady Rain). Mild Winter swaps one Hard Freeze for a January Thaw.
- The first player is chosen at random; the marker passes left every season.

## Season setup

- In season 1 the market and lot are freshly dealt, so nothing is discarded. From season 2 the 2 oldest sales and 2 oldest machines leave and are replaced *(config: `timberMarket`, `equipmentLot`)*. Machines that leave the lot are out of the game.
- **Market events:** one card is revealed each season.
  - A forecast takes effect the following season.
  - Breaking news takes effect now (this season).
  - "Next season" effects on forecast cards apply only to that one season.
- **Effects of specific events:**
  - Mill Expansion, Saw Line Rebuild and Mill Yard Fire change the slots of one hardwood mill for that season only.
  - Landowner Referral lets each player with reputation 7+ (in turn order) buy the top sale of the deck for stumpage plus bond.

## Actions

- **Buying a sale** costs stumpage plus the bond printed on the card. The market refills right away.
- **Contract term:** a sale bought in season *S* with term *T* must be finished by the end of season *S + T − 1* (the season you buy it counts).
- **Scouting:**
  - Draw 3 and keep at least 1 *(config: `scouting`)*.
  - Each kept sale costs stumpage plus bond.
  - Unkept sales go to a discard pile, which is shuffled into a new deck if the deck runs out.
  - Kept sales are hidden from other players; the log only says "a scouted sale".
  - You can't keep a sale whose reputation requirement you don't meet. If none qualify, you keep none.
- **Buying a machine:**
  - The new machine goes into its slot. A machine already in that slot is sold to the bank at its resale value as part of the same action.
  - A processor fills both fell and buck. Replacing a processor with a one-slot machine leaves the other slot empty, and a crew with an empty slot can't work.
  - **System fit** is enforced *(config: `systemFit`)*: forwarders can't be paired with a slasher, and skidders can't be paired with a processor. The buy button explains why when it's blocked.
- **Dealer orders** *(config: `dealerOrder`)*: the Buy equipment action can take any machine still in the equipment deck at its price + $5k. Its side is the side it would enter the lot on (new for double-sided cards, used for used-only machines); price discounts from events apply as on the lot.
- **Equipment financing** *(config: `equipmentFinancing`)* is automatic: when a machine costs more than your cash, you pay the down payment (¼, rounded up) or all your cash if that's more, and equipment notes ($20k) cover the rest, rounded up to whole notes. If your cash doesn't cover the down payment, operating loan notes cover the gap. Tight Credit, Interest Rates Rise and Easy Credit's ±interest apply to operating loans only; Easy Credit's interest-free first year covers both.
- **Debt Free award** counts total debt in dollars (loan notes plus equipment notes).
- **Selling a machine** is an action and pays its resale value (the new or used side you own). Machines go back to the lot on their used side; chainsaw crews go back to the supply.
- **Free actions** (on your action turn, no action used): take a loan, repay a loan, pay an extension fee ($2k for 1 more season, *config: `contracts`*). Trading sticks for bundles isn't needed on screen: softwood is counted in loads.
- **Passing** gives up that action.
- **Paying with no cash:** when any payment is more than your cash, loan notes are taken automatically ($10k each, *config: `loans`*). There is no bankruptcy.

## Production

- **Order each month:**
  1. Reveal the weather (month 1 was revealed before actions).
  2. Every player, in turn order, chooses which one sale to work (or stays idle).
  3. Every player, in turn order, delivers.
- **Which sales can be worked:**
  - "Workable": full output.
  - "Shut down": you may work anyway at reduced output and lose reputation.
  - "Not workable": no work.
  - Frozen-only sales follow the frozen row of the weather card.
- **Output:**
  - Output is the slowest of fell, extract and buck, adjusted for the sale's density.
  - The most valuable wood is cut first (walnut, maple, oak, then softwood) and goes to your landing.
  - Fuel is paid for every month your crew works.
- **Fuel effects:**
  - High Fuel and Diesel add $1k per machine that uses fuel.
  - Fuel Prices Easing takes $1k off each such machine (minimum $0).
  - Cheap Fuel halves the total, rounding down.
- **Deliveries:**
  - You choose how many loads go to each mill; "Best prices" fills that in for you.
  - Wood you don't deliver stays at the landing with no loss of value.
  - A hardwood slot holds 1 load. A softwood slot holds 5 loads (1 bundle or 5 sticks), so a softwood mill's room is counted in loads.
  - Mohawk Valley Pine's maple uses that room too.
  - Schoharie Post & Pole pays $2k extra for every 5 softwood loads in one delivery.
- **Finishing a sale** returns its bond.

## Upkeep

- **Upkeep and interest:**
  - Pay upkeep for every machine you own (a processor counts once) *(config: `upkeepPerSeason`)*. Labor Shortage adds $1k per machine.
  - Pay interest per loan note *(config: $1k)*. Tight Credit and Interest Rates Rise add $1k per note; Easy Credit makes year 1 interest-free.
- **Event costs:** Trucking Squeeze charges $2k to each player who delivered that season. Lost-Time Accident charges $3k to each player who worked shut-down ground that season, and they sit out their next working month.
- **Missed deadline:** a sale still unfinished at the end of its last season costs the bond and 1 reputation *(config)*, and the landowner takes the sale back (its remaining wood is lost).
- **Mill yards** (the design doc doesn't say how fast yards fill, so these are placeholders, *config: `millYard`*):
  - Every good-weather card moves every yard up 1.
  - In upkeep each yard moves up 1 for every quarter of its slots filled that season, then down 2 as the mill saws its logs.
  - A yard on a red space (6+) covers 3 delivery slots next season.
  - Twin Hollow Sawmill has no yard.

## End of game

- **Score:** cash + resale value of your machines − $10k per loan note − $20k per equipment note + $10k per award. Tied players each score the award.
- **Not counted:**
  - Wood left at the landing is worth nothing.
  - Bonds on unfinished sales are not returned.
- **How awards are measured:**
  - Volume King: loads cut.
  - Specialty Wood: hard maple and walnut delivered.
  - Good Neighbor: reputation.
  - Debt Free: fewest loan notes.
  - Steady Producer: sales finished.
  - Iron Collector: machine resale value.

## Computer players

The nine strategies in `sim/game2.py` are ported with the same settings (`web/js/ai.js`). The full rules need a few changes:

- **Buying machines:**
  - They can only buy machines that are on the lot.
  - Cut-to-length and Softwood specialist buy their forwarder before the processor, because of system fit.
  - They never buy a machine that would leave a slot empty.
- **Valuing sales:** they value sales at the best mill price in this game rather than fixed prices.
- **Scouting:** they keep one scouted sale (keeping one is required).
- **Free actions:**
  - They repay a loan when they'd still have $10k left, then equipment notes the same way.
  - They use dealer orders and financing like anyone else (a dealer order shows up as one more machine they can buy).
  - They extend a sale that's due and still has more than half a season of work on it.

## Things the design doc may want to look at

- **Ridgeline Veneer buys no oak.** In a 2-player game where it's the only hardwood mill, red oak can't be sold anywhere, although the design doc says every species should always have an outlet.
- **Fractional loads:** half output rounds down. A small crew at rate 2 working shut-down ground gets 1 load.
