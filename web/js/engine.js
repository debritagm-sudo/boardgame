// Rules engine: the whole game as plain data in, plain data out.
// No screen code here, so the browser game and the automated tests run the same rules.
//
//   const D = prepare(gameData)                       // card lookups
//   let s = newGame(D, rules, seats, seed)             // deals the game, stops at the first decision
//   s.pending                                          // who must decide what (null when the game is over)
//   s = applyMove(D, s, move)                          // returns a NEW state; the old one is kept for undo
//
// All money is whole $1k coins. Rules numbers come from data/rules-config.json.

import { hashSeed, rand, shuffle } from './rng.js';

export const PROCESSES = ['fell', 'extract', 'buck'];
export const PROCESS_NAMES = { fell: 'Fell', extract: 'Extract', buck: 'Buck' };
export const BUNDLE = 5; // a softwood slot holds 1 bundle = 5 loads
const CUT_ORDER = ['wal', 'map', 'oak', 'sw']; // most valuable wood is cut first

// ---------------------------------------------------------------- lookups

export function prepare(data) {
  const D = { data, machine: {}, sale: {} };
  for (const m of data.machines) D.machine[m.id] = m;
  for (const s of data.timberSales) D.sale[s.id] = s;
  return D;
}

const clone = (o) => JSON.parse(JSON.stringify(o));
export const seasonOf = (D, round) => D.data.seasons[round % 4];
export const yearOf = (round) => Math.floor(round / 4) + 1;
const saleVolume = (logs) => Object.values(logs).reduce((a, b) => a + b, 0);

function log(s, text, kind = '') {
  s.log.push({ round: s.round, text, kind });
}

export function playerName(s, p) {
  return s.players[p].name;
}

// ---------------------------------------------------------------- effects (market conditions + events)

// Every effect in play right now: the game's market conditions plus this season's events.
export function activeEffects(D, s) {
  const out = s.conditions.map((i) => ({ ...D.data.marketConditions[i].effect, source: D.data.marketConditions[i].title }));
  for (const i of s.activeEvents) out.push({ ...D.data.marketEvents[i].effect, source: D.data.marketEvents[i].title });
  return out;
}

const effectSum = (D, s, type, filter = () => true) =>
  activeEffects(D, s).filter((e) => e.type === type && filter(e)).reduce((a, e) => a + (e.amount || 0), 0);
const hasEffect = (D, s, type) => activeEffects(D, s).some((e) => e.type === type);

// ---------------------------------------------------------------- mills

export function millCard(D, ms) {
  return D.data.mills[ms.i];
}

// Delivery room this season, in loads (a softwood slot is 5 loads).
export function millCapacity(D, s, ms) {
  const m = millCard(D, ms);
  const slots = m.slots + (s.n >= 3 ? m.extraSlots3to4Players : 0) + ms.adjust - ms.covered;
  return Math.max(0, slots) * (m.kind === 'softwood' ? BUNDLE : 1);
}

export function millRoom(D, s, ms) {
  return Math.max(0, millCapacity(D, s, ms) - ms.used);
}

// Price per load at this mill right now, or null if the mill doesn't buy that species.
export function millPrice(D, s, ms, sp) {
  const base = millCard(D, ms).prices[sp];
  if (base === undefined) return null;
  return Math.max(0, base + effectSum(D, s, 'price', (e) => e.species.includes(sp)));
}

// The best price anywhere for a species (used by the computer players to value sales).
export function bestPrice(D, s, sp) {
  let best = 0;
  for (const ms of s.mills) best = Math.max(best, millPrice(D, s, ms, sp) ?? 0);
  return best;
}

function hardwoodMillBy(D, s, key) {
  const hw = s.mills.filter((ms) => millCard(D, ms).kind === 'hardwood');
  if (!hw.length) return null;
  const score = key === 'hardwoodMostSlots' ? (ms) => millCard(D, ms).slots : (ms) => ms.yard;
  return hw.reduce((a, b) => (score(b) > score(a) ? b : a));
}

// ---------------------------------------------------------------- crews and machines

// The machines a player owns, each once (a processor sits in two slots).
export function ownedMachines(p) {
  const seen = new Set();
  const out = [];
  for (const proc of PROCESSES) {
    const mc = p.slots[proc];
    if (mc && !seen.has(mc.uid)) {
      seen.add(mc.uid);
      out.push(mc);
    }
  }
  return out;
}

function processRate(D, mc, proc, dens) {
  if (!mc) return 0;
  const m = D.machine[mc.id];
  if (proc === 'buck') return m.rate; // bucking is not affected by density
  const mod = m.densityModifier ? m.densityModifier[dens] : 0;
  return Math.max(1, m.rate + mod);
}

// Loads a month on a sale of this density: the slowest of fell, extract and buck.
export function crewRate(D, p, dens = 'M') {
  return Math.min(...PROCESSES.map((proc) => processRate(D, p.slots[proc], proc, dens)));
}

// Loads a month on one sale: the crew's rate, times the softwood speed-up on softwood sale types
// (plantation and swamp softwood cut faster than hardwood selection work; rules-config softwoodWork).
export function saleRate(D, s, p, card) {
  const rate = crewRate(D, p, card.density);
  const sw = s.rules.softwoodWork;
  if (!sw || !(sw.saleTypes || []).includes(card.type)) return rate;
  return Math.max(1, Math.floor(rate * sw.rateMultiplier));
}

export function processRates(D, p, dens = 'M') {
  return Object.fromEntries(PROCESSES.map((proc) => [proc, processRate(D, p.slots[proc], proc, dens)]));
}

export function lowImpact(D, p) {
  return !!(p.slots.extract && D.machine[p.slots.extract.id].lowGroundImpact);
}

export function machineResale(D, mc) {
  return D.machine[mc.id][mc.side].resale;
}

export function totalResale(D, p) {
  return ownedMachines(p).reduce((a, mc) => a + machineResale(D, mc), 0);
}

// Why this crew breaks the system-fit rule, or null if it's fine.
export function crewProblem(D, rules, slots) {
  if (!rules.systemFit) return null;
  const ext = slots.extract && D.machine[slots.extract.id].system;
  const buck = slots.buck && slots.buck.id;
  if (ext === 'forwarder' && buck === 'slash') return 'Forwarder crews buck in the woods (chainsaw or processor), not with a slasher.';
  if (ext === 'skidder' && buck === 'proc') return 'Skidder crews buck at the landing (chainsaw or slasher), not with a processor.';
  return null;
}

// Which slots a machine fills. A chainsaw crew takes the one slot you choose.
export function slotsFor(m, slot) {
  if (m.covers === 'both') return [...m.processes];
  if (m.covers === 'either') return [slot];
  return [m.processes[0]];
}

export function machinePrice(D, s, card) {
  const m = D.machine[card.id];
  let price = m[card.side].price;
  if (card.side === 'new') price -= effectSum(D, s, 'newDiscount');
  if (card.side === 'used') price -= effectSum(D, s, 'usedDiscount');
  return Math.max(0, price);
}

export function fuelCost(D, s, p) {
  const extra = effectSum(D, s, 'fuel');
  let total = 0;
  for (const mc of ownedMachines(p)) {
    const f = D.machine[mc.id].fuelPerMonth;
    if (f > 0) total += Math.max(0, f + extra);
  }
  if (hasEffect(D, s, 'fuelHalved')) total = Math.floor(total / 2);
  return total;
}

export function upkeepCost(D, s, p) {
  const extra = effectSum(D, s, 'upkeep');
  return ownedMachines(p).reduce((a, mc) => a + s.rules.upkeepPerSeason[mc.id] + extra, 0);
}

export function interestCost(D, s, p) {
  const easy = activeEffects(D, s).some((e) => e.type === 'noInterestYear' && e.year === yearOf(s.round));
  if (easy) return 0;
  const F = s.rules.equipmentFinancing;
  const eq = F ? (p.eqNotes || 0) * F.interestPerSeason : 0;
  return p.loans * Math.max(0, s.rules.loans.interestPerSeason + effectSum(D, s, 'interest')) + eq;
}

// ---------------------------------------------------------------- money

// Everything a player owes: operating loan notes plus equipment notes.
export function debtOf(s, p) {
  return p.loans * s.rules.loans.size + (p.eqNotes || 0) * ((s.rules.equipmentFinancing || {}).noteSize || 0);
}

// Pay a cost. There is no bankruptcy: if cash runs short, loan notes are taken automatically.
export function pay(s, pi, amount, why) {
  const p = s.players[pi];
  if (amount <= 0) return;
  p.cash -= amount;
  let notes = 0;
  while (p.cash < 0) {
    p.cash += s.rules.loans.size;
    p.loans += 1;
    notes += 1;
  }
  if (notes) log(s, `${p.name} took ${notes} loan note${notes > 1 ? 's' : ''} (+$${notes * s.rules.loans.size}k) to pay for ${why}.`, 'money');
}

// ---------------------------------------------------------------- decks

function drawSale(s) {
  if (!s.timberDeck.length && s.timberDiscard.length) {
    s.timberDeck = shuffle(s, s.timberDiscard);
    s.timberDiscard = [];
    log(s, 'The timber sale discard pile was shuffled into a new deck.');
  }
  return s.timberDeck.shift();
}

function refillMarket(s) {
  while (s.market.length < s.rules.timberMarket.size) {
    const id = drawSale(s);
    if (id === undefined) break;
    s.market.push(id);
  }
}

function refillLot(s) {
  while (s.lot.length < s.rules.equipmentLot.size && s.equipDeck.length) s.lot.push(s.equipDeck.shift());
}

// A machine leaving a player goes back to the lot on its used side (chainsaw crews go back to the supply).
function returnMachine(D, s, mc) {
  const m = D.machine[mc.id];
  if (!m.used) {
    s.supply[mc.id] = (s.supply[mc.id] || 0) + 1;
    return;
  }
  s.lot.push({ id: mc.id, side: 'used', uid: mc.uid });
}

// ---------------------------------------------------------------- new game

// seats: [{ name, kind: 'human' | 'ai', strategy }]
export function newGame(D, rules, seats, seed) {
  const n = seats.length;
  const s = {
    version: 1,
    seed: String(seed),
    rng: hashSeed(String(seed)),
    rules: clone(rules),
    n,
    round: 0,
    month: 0,
    nextUid: 1,
    log: [],
    queue: [],
    pending: null,
    over: false,
  };
  const data = D.data;
  const uid = () => s.nextUid++;

  s.conditions = shuffle(s, data.marketConditions.map((_, i) => i)).slice(0, rules.marketConditionsDrawn);
  s.awards = shuffle(s, data.awards.map((_, i) => i)).slice(0, rules.awards.drawn);

  const counts = rules.millsByPlayerCount[String(n)];
  const pick = (kind) => shuffle(s, data.mills.map((m, i) => (m.kind === kind ? i : -1)).filter((i) => i >= 0)).slice(0, counts[kind]);
  s.mills = [...pick('hardwood'), ...pick('softwood')].map((i) => ({ i, yard: 0, covered: 0, adjust: 0, used: 0 }));

  s.timberDeck = shuffle(s, data.timberSales.map((t) => t.id));
  s.timberDiscard = [];
  s.market = [];
  refillMarket(s);

  s.equipDeck = [];
  for (const m of data.machines) for (let k = 0; k < m.inDeck; k++) s.equipDeck.push({ id: m.id, side: m.new ? 'new' : 'used', uid: uid() });
  shuffle(s, s.equipDeck);
  s.lot = [];
  refillLot(s);
  s.supply = Object.fromEntries(data.machines.filter((m) => m.startingCards).map((m) => [m.id, m.startingCards]));

  // Weather: one deck per season, adjusted by Wet Year / Mild Winter.
  s.weatherDecks = {};
  for (const season of data.seasons) {
    s.weatherDecks[season.id] = [];
    data.weather.forEach((w, i) => {
      if (w.season === season.id) for (let k = 0; k < w.count; k++) s.weatherDecks[season.id].push(i);
    });
  }
  const swap = (seasonId, outIdx, inIdx) => {
    const deck = s.weatherDecks[seasonId];
    const at = deck.indexOf(outIdx);
    if (at >= 0 && inIdx >= 0) deck[at] = inIdx;
  };
  for (const ci of s.conditions) {
    const e = data.marketConditions[ci].effect;
    if (e.type === 'wetYear') {
      for (const sid of e.seasons) {
        const cards = data.weather.map((w, i) => ({ w, i })).filter((x) => x.w.season === sid);
        const good = cards.find((x) => x.w.millYardBonus > 0);
        const bad = cards.filter((x) => [x.w.upland, x.w.wet].includes('shut')).sort((a, b) => b.w.count - a.w.count)[0];
        if (good && bad) swap(sid, good.i, bad.i);
      }
    }
    if (e.type === 'mildWinter') {
      const freeze = data.weather.findIndex((w) => w.season === 'winter' && w.frozen === 'work');
      const thaw = data.weather.findIndex((w) => w.season === 'winter' && w.frozen !== 'work');
      swap('winter', freeze, thaw);
    }
  }
  for (const k in s.weatherDecks) shuffle(s, s.weatherDecks[k]);

  s.eventDeck = [];
  data.marketEvents.forEach((e, i) => {
    for (let k = 0; k < (e.count || 1); k++) s.eventDeck.push(i);
  });
  shuffle(s, s.eventDeck);
  s.forecast = null;
  s.activeEvents = [];
  s.weather = [];

  s.players = seats.map((seat, pi) => {
    const slots = { fell: null, extract: null, buck: null };
    for (const proc of PROCESSES) {
      const id = rules.startingCrew[proc];
      const m = D.machine[id];
      if (s.supply[id]) s.supply[id] -= 1;
      slots[proc] = { id, side: m.new ? 'new' : 'used', uid: uid() };
    }
    return {
      name: seat.name || `Player ${pi + 1}`,
      kind: seat.kind,
      strategy: seat.strategy || null,
      cash: rules.startingCash,
      rep: rules.reputation.start,
      loans: 0,
      eqNotes: 0,
      slots,
      sales: [],
      landing: { map: 0, oak: 0, wal: 0, sw: 0 },
      stats: { harvested: 0, specialty: 0, finished: 0, delivered: 0, shutMonths: 0 },
      actionsLeft: 0,
      workedShut: false,
      deliveredThisSeason: false,
      skipMonths: 0,
      plan: null,
    };
  });
  s.first = Math.floor(rand(s) * n);

  log(s, `New game, seed "${s.seed}", ${n} players. ${s.players[s.first].name} starts with the first-player marker.`);
  log(s, `Market conditions: ${s.conditions.map((i) => data.marketConditions[i].title).join(', ')}.`);
  log(s, `End-game awards: ${s.awards.map((i) => data.awards[i].title).join(', ')}.`);
  log(s, `Mills: ${s.mills.map((ms) => millCard(D, ms).name).join(', ')}.`);

  s.queue = [{ t: 'season' }];
  return advance(D, s);
}

export function turnOrder(s) {
  return Array.from({ length: s.n }, (_, i) => (s.first + i) % s.n);
}

// ---------------------------------------------------------------- the season, step by step

const STEPS = {
  season(D, s) {
    const season = seasonOf(D, s.round);
    s.month = 0;
    s.weather = [];
    s.activeEvents = [];
    for (const p of s.players) {
      p.actionsLeft = s.rules.actionsPerSeason;
      p.workedShut = false;
      p.deliveredThisSeason = false;
    }
    for (const ms of s.mills) {
      ms.used = 0;
      ms.wood = {};
      ms.adjust = 0;
    }
    log(s, `Year ${yearOf(s.round)}, ${season.name}`, 'season');

    if (s.round > 0) {
      const tm = s.rules.timberMarket;
      const leave = tm.discard === 'newest' ? s.market.splice(-tm.refreshPerSeason) : s.market.splice(0, tm.refreshPerSeason);
      s.timberDiscard.push(...leave);
      refillMarket(s);
      const gone = s.lot.splice(0, s.rules.equipmentLot.refreshPerSeason);
      refillLot(s);
      log(s, `Timber market refreshed (${leave.length} ${tm.discard} sales left). ${gone.length} machine${gone.length === 1 ? '' : 's'} left the equipment lot.`);
    }

    // Market events: last season's forecast takes effect; a new card is revealed.
    if (s.forecast !== null) {
      s.activeEvents.push(s.forecast);
      log(s, `Forecast now in effect: ${D.data.marketEvents[s.forecast].title}.`, 'event');
      s.forecast = null;
    }
    const ev = s.eventDeck.shift();
    if (ev !== undefined) {
      const card = D.data.marketEvents[ev];
      if (card.kind === 'forecast') {
        s.forecast = ev;
        log(s, `Market forecast for next season: ${card.title}.`, 'event');
      } else {
        s.activeEvents.push(ev);
        log(s, `Breaking news: ${card.title}.`, 'event');
      }
    }
    const queue = [];
    for (const i of s.activeEvents) {
      const e = D.data.marketEvents[i].effect;
      if (e.type === 'slots') {
        const ms = hardwoodMillBy(D, s, e.mill);
        if (ms) {
          ms.adjust += e.amount;
          log(s, `${millCard(D, ms).name}: ${e.amount > 0 ? `${e.amount} extra` : `${-e.amount} fewer`} delivery slots this season.`, 'event');
        }
      }
      if (e.type === 'referral') {
        for (const pi of turnOrder(s)) if (s.players[pi].rep >= e.minReputation) queue.push({ t: 'referral', p: pi });
      }
    }
    queue.push({ t: 'reveal', m: 0 });
    for (let a = 0; a < s.rules.actionsPerSeason; a++) for (const pi of turnOrder(s)) queue.push({ t: 'action', p: pi });
    for (let m = 0; m < 3; m++) {
      if (m > 0) queue.push({ t: 'reveal', m });
      for (const pi of turnOrder(s)) queue.push({ t: 'work', p: pi, m });
      for (const pi of turnOrder(s)) queue.push({ t: 'deliver', p: pi, m });
    }
    queue.push({ t: 'upkeep' });
    s.queue = queue;
  },

  reveal(D, s, step) {
    const season = seasonOf(D, s.round);
    const deck = s.weatherDecks[season.id];
    const wi = deck.shift();
    s.month = step.m;
    if (wi === undefined) return;
    s.weather[step.m] = wi;
    const w = D.data.weather[wi];
    log(s, `Weather, month ${step.m + 1}: ${w.title} (upland ${w.upland}, wet ${w.wet}, frozen ${w.frozen}).`, 'weather');
    if (w.millYardBonus) {
      for (const ms of s.mills) if (millCard(D, ms).quota) ms.yard = Math.min(s.rules.millYard.spaces - 1, ms.yard + s.rules.millYard.goodWeatherFill * w.millYardBonus);
      log(s, 'Good weather: every mill yard fills a space.', 'weather');
    }
  },

  referral(D, s, step) {
    const id = drawSale(s);
    if (id === undefined) return;
    s.pending = { type: 'referral', p: step.p, sale: id };
  },

  action(D, s, step) {
    s.pending = { type: 'action', p: step.p, n: s.rules.actionsPerSeason - s.players[step.p].actionsLeft + 1 };
  },

  work(D, s, step) {
    const p = s.players[step.p];
    if (!p.sales.length) return;
    if (p.skipMonths > 0) {
      p.skipMonths -= 1;
      log(s, `${p.name} sits out this month (Lost-Time Accident).`, 'work');
      return;
    }
    if (crewRate(D, p) <= 0) {
      log(s, `${p.name}'s crew has an empty slot and can't work.`, 'work');
      return;
    }
    const options = workOptions(D, s, step.p, step.m);
    if (!options.length) {
      log(s, `${p.name}: no sale can be worked this month.`, 'work');
      return;
    }
    s.pending = { type: 'work', p: step.p, m: step.m, options };
  },

  deliver(D, s, step) {
    const p = s.players[step.p];
    if (!Object.values(p.landing).some((x) => x > 0)) return;
    const options = deliveryOptions(D, s, step.p);
    if (!options.length) return;
    s.pending = { type: 'deliver', p: step.p, m: step.m, options };
  },

  upkeep(D, s) {
    log(s, 'Upkeep', 'season');
    const R = s.rules;
    const accident = s.activeEvents.map((i) => D.data.marketEvents[i].effect).find((e) => e.type === 'accident');
    const trucking = s.activeEvents.map((i) => D.data.marketEvents[i].effect).find((e) => e.type === 'deliveryFee');
    for (const pi of turnOrder(s)) {
      const p = s.players[pi];
      const up = upkeepCost(D, s, p);
      const int = interestCost(D, s, p);
      pay(s, pi, up, 'upkeep');
      pay(s, pi, int, 'loan interest');
      log(s, `${p.name} paid $${up}k upkeep${int ? ` and $${int}k interest on ${p.loans} loan note${p.loans === 1 ? '' : 's'}` : ''}.`, 'money');
      if (trucking && p.deliveredThisSeason) {
        pay(s, pi, trucking.amount, 'trucking');
        log(s, `${p.name} paid $${trucking.amount}k for trucking (Trucking Squeeze).`, 'money');
      }
      if (accident && p.workedShut) {
        pay(s, pi, accident.amount, 'the accident');
        p.skipMonths += accident.skipMonths;
        log(s, `${p.name} worked shut-down ground: pays $${accident.amount}k and sits out the next working month (Lost-Time Accident).`, 'money');
      }
      // Contract deadlines.
      for (const sale of [...p.sales]) {
        if (sale.deadline <= s.round && saleVolume(sale.logs) > 0) {
          p.sales.splice(p.sales.indexOf(sale), 1);
          const loss = R.contracts.missedDeadlineReputationLoss;
          p.rep = Math.max(R.reputation.min, p.rep - loss);
          log(s, `${p.name} missed the deadline on ${sale.hidden ? 'a scouted sale' : D.sale[sale.id].name}: ${R.contracts.forfeitBond ? `bond of $${sale.bond}k lost, ` : ''}−${loss} reputation, and the landowner takes the sale back.`, 'contract');
          if (!R.contracts.forfeitBond) p.cash += sale.bond;
        }
      }
    }
    // Mill yards and quotas.
    const Y = R.millYard;
    for (const ms of s.mills) {
      const m = millCard(D, ms);
      if (!m.quota) continue;
      const cap = millCapacity(D, s, ms);
      const quarters = cap > 0 ? Math.round((4 * ms.used) / cap) : 0;
      ms.yard = Math.max(0, Math.min(Y.spaces - 1, ms.yard + quarters * Y.fillPerQuarterFull - Y.drainPerSeason));
      const was = ms.covered;
      ms.covered = ms.yard >= Y.quotaAt ? Y.slotsCovered : 0;
      if (ms.covered && !was) log(s, `${m.name}'s yard is full (space ${ms.yard}): ${Y.slotsCovered} delivery slots covered next season.`, 'mill');
      if (!ms.covered && was) log(s, `${m.name}'s yard has room again: all slots open next season.`, 'mill');
    }
    s.first = (s.first + 1) % s.n;
    s.round += 1;
    if (s.round >= R.seasons) s.queue = [{ t: 'end' }];
    else {
      log(s, `First-player marker passes to ${s.players[s.first].name}.`);
      s.queue = [{ t: 'season' }];
    }
  },

  end(D, s) {
    s.round = s.rules.seasons - 1;
    s.final = finalScores(D, s);
    s.over = true;
    log(s, 'Game over', 'season');
    for (const f of [...s.final].sort((a, b) => b.total - a.total)) {
      log(s, `${f.name}: $${f.total}k (cash ${f.cash}, machines ${f.resale}, debt ${f.loanDebt ? `−${f.loanDebt}` : 0}, awards ${f.awardPoints}).`, 'score');
    }
  },
};

export function advance(D, s) {
  while (!s.pending && !s.over && s.queue.length) {
    const step = s.queue.shift();
    STEPS[step.t](D, s, step);
  }
  return s;
}

// ---------------------------------------------------------------- what can a player do?

export function saleCost(card) {
  return card.stumpage + card.bond;
}

export function canTakeSale(D, s, pi, id) {
  const card = D.sale[id];
  if (card.minReputation && s.players[pi].rep < card.minReputation) return `Needs reputation ${card.minReputation}+.`;
  return null;
}

// Every machine purchase open to a player: lot cards and chainsaw crews from the supply.
export function machineOptions(D, s, pi) {
  const p = s.players[pi];
  const out = [];
  const consider = (card, source, index) => {
    const m = D.machine[card.id];
    const targets = m.covers === 'either' ? m.processes : [null];
    for (const t of targets) {
      const fills = slotsFor(m, t);
      const replaced = [];
      for (const proc of fills) {
        const mc = p.slots[proc];
        if (mc && !replaced.some((r) => r.uid === mc.uid)) replaced.push(mc);
      }
      const slots = { ...p.slots };
      for (const r of replaced) for (const proc of PROCESSES) if (slots[proc] && slots[proc].uid === r.uid) slots[proc] = null;
      for (const proc of fills) slots[proc] = card;
      const emptied = PROCESSES.filter((proc) => p.slots[proc] && !slots[proc]);
      const price = machinePrice(D, s, card);
      const refund = replaced.reduce((a, mc) => a + machineResale(D, mc), 0);
      out.push({
        source, index, id: card.id, side: card.side, slot: t, fills, price, refund,
        replaces: replaced.map((r) => D.machine[r.id].name),
        emptied,
        problem: crewProblem(D, s.rules, slots),
      });
    }
  };
  s.lot.forEach((card, index) => consider(card, 'lot', index));
  for (const id in s.supply) if (s.supply[id] > 0) consider({ id, side: D.machine[id].new ? 'new' : 'used', uid: 0 }, 'supply', null);
  // Dealer order: any machine still in the equipment deck, at its price plus a premium.
  const dealer = s.rules.dealerOrder;
  if (dealer && dealer.enabled !== false) {
    const seen = new Set();
    s.equipDeck.forEach((card, index) => {
      if (seen.has(card.id)) return;
      seen.add(card.id);
      const n = out.length;
      consider(card, 'dealer', index);
      for (const o of out.slice(n)) o.price += dealer.premium;
    });
  }
  return out;
}

// How the player's sales could be worked this month (closed ones are left out).
export function workOptions(D, s, pi, m) {
  const p = s.players[pi];
  const w = D.data.weather[s.weather[m]];
  const season = seasonOf(D, s.round).id;
  const deer = (s.rules.deerSeason[season] || []).includes(m + 1);
  const W = s.rules.wetGround;
  const fwd = lowImpact(D, p);
  const out = [];
  for (const sale of p.sales) {
    const card = D.sale[sale.id];
    let status = w ? w[card.ground] : 'closed';
    if (card.deerSeason && deer) status = 'closed';
    if (status === 'closed') continue;
    const rate = saleRate(D, s, p, card);
    let loads = rate;
    let repLoss = 0;
    if (status === 'shut') {
      const factor = fwd ? W.forwarderOutput : W.output;
      loads = Math.max(1, Math.floor(rate * factor));
      repLoss = fwd ? W.forwarderReputationLoss : W.reputationLoss;
    }
    loads = Math.min(loads, saleVolume(sale.logs));
    out.push({ uid: sale.uid, status, loads, repLoss });
  }
  return out;
}

// Every (mill, species) the player could deliver to right now.
export function deliveryOptions(D, s, pi) {
  const p = s.players[pi];
  const out = [];
  s.mills.forEach((ms, mi) => {
    const room = millRoom(D, s, ms);
    if (room <= 0) return;
    for (const sp of CUT_ORDER) {
      if (!p.landing[sp]) continue;
      const price = millPrice(D, s, ms, sp);
      if (price === null) continue;
      let max = Math.min(room, p.landing[sp]);
      if (max > 0) out.push({ mill: mi, sp, price, max, bundleBonus: sp === 'sw' ? millCard(D, ms).bundleBonus || 0 : 0 });
    }
  });
  return out;
}

// The best-paying way to deliver everything that fits (used for the default plan and by computer players).
export function bestDelivery(D, s, pi) {
  const p = s.players[pi];
  const left = { ...p.landing };
  const room = s.mills.map((ms) => millRoom(D, s, ms));
  const opts = deliveryOptions(D, s, pi).sort((a, b) => b.price - a.price || b.bundleBonus - a.bundleBonus);
  const plan = [];
  for (const o of opts) {
    let k = Math.min(left[o.sp], room[o.mill], o.max);
    if (k <= 0) continue;
    plan.push({ mill: o.mill, sp: o.sp, loads: k });
    left[o.sp] -= k;
    room[o.mill] -= k;
  }
  return plan;
}

// ---------------------------------------------------------------- moves

// Free actions can be taken any time during your action turn and don't use up an action.
export const FREE_MOVES = ['loan', 'repay', 'repayEq', 'extend'];

const HANDLERS = {
  action(D, s, pend, move) {
    const pi = pend.p;
    const p = s.players[pi];
    const R = s.rules;
    switch (move.kind) {
      case 'loan':
        p.loans += 1;
        p.cash += R.loans.size;
        log(s, `${p.name} took a loan note (+$${R.loans.size}k).`, 'money');
        return;
      case 'repay':
        if (!p.loans) throw new Error('No loan to repay.');
        if (p.cash < R.loans.size) throw new Error(`Repaying a note costs $${R.loans.size}k.`);
        p.loans -= 1;
        p.cash -= R.loans.size;
        log(s, `${p.name} repaid a loan note (−$${R.loans.size}k).`, 'money');
        return;
      case 'repayEq': {
        const size = R.equipmentFinancing.noteSize;
        if (!p.eqNotes) throw new Error('No equipment note to repay.');
        if (p.cash < size) throw new Error(`Repaying an equipment note costs $${size}k.`);
        p.eqNotes -= 1;
        p.cash -= size;
        log(s, `${p.name} repaid an equipment note (−$${size}k).`, 'money');
        return;
      }
      case 'extend': {
        const sale = p.sales.find((x) => x.uid === move.uid);
        if (!sale) throw new Error('No such sale.');
        pay(s, pi, R.contracts.extensionFee, 'an extension');
        sale.deadline += R.contracts.extensionSeasons;
        log(s, `${p.name} paid $${R.contracts.extensionFee}k to extend ${sale.hidden ? 'a scouted sale' : D.sale[sale.id].name} by ${R.contracts.extensionSeasons} season${R.contracts.extensionSeasons === 1 ? '' : 's'}.`, 'contract');
        return;
      }
      case 'pass':
        log(s, `${p.name} passed.`, 'action');
        break;
      case 'buySale': {
        const id = s.market[move.index];
        if (id === undefined) throw new Error('No sale there.');
        const why = canTakeSale(D, s, pi, id);
        if (why) throw new Error(why);
        s.market.splice(move.index, 1);
        takeSale(D, s, pi, id, false);
        refillMarket(s);
        break;
      }
      case 'scout': {
        const cards = [];
        for (let k = 0; k < R.scouting.draw; k++) {
          const id = drawSale(s);
          if (id !== undefined) cards.push(id);
        }
        p.actionsLeft -= 1;
        s.pending = { type: 'scoutKeep', p: pi, cards };
        log(s, `${p.name} scouts ${cards.length} sales.`, 'action');
        return; // the action ends when the player chooses what to keep
      }
      case 'buyMachine': {
        const opt = machineOptions(D, s, pi).find((o) => o.source === move.source && (o.source === 'supply' || o.source === 'dealer' ? o.id === move.id : o.index === move.index) && o.slot === (move.slot ?? null));
        if (!opt) throw new Error('That machine is not available.');
        if (opt.problem) throw new Error(opt.problem);
        const card = opt.source === 'lot' ? s.lot.splice(opt.index, 1)[0] : opt.source === 'dealer' ? s.equipDeck.splice(s.equipDeck.findIndex((c) => c.id === opt.id), 1)[0] : { id: opt.id, side: opt.side, uid: s.nextUid++ };
        if (opt.source === 'supply') s.supply[opt.id] -= 1;
        const sold = [];
        for (const proc of opt.fills) {
          const mc = p.slots[proc];
          if (mc && !sold.some((x) => x.uid === mc.uid)) sold.push(mc);
        }
        for (const mc of sold) {
          for (const proc of PROCESSES) if (p.slots[proc] && p.slots[proc].uid === mc.uid) p.slots[proc] = null;
          p.cash += machineResale(D, mc);
          returnMachine(D, s, mc);
        }
        for (const proc of opt.fills) p.slots[proc] = card;
        const F = s.rules.equipmentFinancing;
        // Equipment financing: pay the down payment (or all your cash, if more) and finance the rest.
        if (F && opt.price > p.cash) {
          const down = Math.ceil(opt.price * F.downPayment);
          const notes = Math.max(0, Math.ceil((opt.price - Math.max(down, p.cash)) / F.noteSize));
          p.eqNotes = (p.eqNotes || 0) + notes;
          p.cash += notes * F.noteSize;
          if (notes) log(s, `${p.name} financed ${notes} equipment note${notes > 1 ? 's' : ''} (+$${notes * F.noteSize}k).`, 'money');
        }
        pay(s, pi, opt.price, D.machine[card.id].name);
        const soldText = sold.length ? ` and sold ${sold.map((mc) => `${D.machine[mc.id].name} ($${machineResale(D, mc)}k)`).join(', ')}` : '';
        log(s, `${p.name} ${opt.source === 'dealer' ? 'ordered from the dealer' : 'bought'} a ${card.side} ${D.machine[card.id].name} for $${opt.price}k (${opt.fills.join(' + ')})${soldText}.`, 'action');
        const empty = PROCESSES.filter((proc) => !p.slots[proc]);
        if (empty.length) log(s, `${p.name}'s ${empty.join(' and ')} slot is empty.`, 'action');
        break;
      }
      case 'sellMachine': {
        const mc = p.slots[move.slot];
        if (!mc) throw new Error('That slot is empty.');
        for (const proc of PROCESSES) if (p.slots[proc] && p.slots[proc].uid === mc.uid) p.slots[proc] = null;
        const value = machineResale(D, mc);
        p.cash += value;
        returnMachine(D, s, mc);
        log(s, `${p.name} sold a ${D.machine[mc.id].name} for $${value}k.`, 'action');
        break;
      }
      default:
        throw new Error(`Unknown action ${move.kind}.`);
    }
    p.actionsLeft -= 1;
    s.pending = null;
  },

  scoutKeep(D, s, pend, move) {
    const pi = pend.p;
    const p = s.players[pi];
    const keep = [...new Set(move.indices || [])];
    const eligible = pend.cards.map((id) => !canTakeSale(D, s, pi, id));
    const need = Math.min(s.rules.scouting.keepAtLeast, eligible.filter(Boolean).length);
    if (keep.length < need) throw new Error(`Keep at least ${need}.`);
    for (const k of keep) if (!eligible[k]) throw new Error(canTakeSale(D, s, pi, pend.cards[k]));
    pend.cards.forEach((id, k) => {
      if (keep.includes(k)) takeSale(D, s, pi, id, true);
      else s.timberDiscard.push(id);
    });
    log(s, `${p.name} kept ${keep.length} scouted sale${keep.length === 1 ? '' : 's'}.`, 'action');
    s.pending = null;
  },

  referral(D, s, pend, move) {
    const p = s.players[pend.p];
    if (move.buy) {
      const why = canTakeSale(D, s, pend.p, pend.sale);
      if (why) throw new Error(why);
      takeSale(D, s, pend.p, pend.sale, false);
      log(s, `${p.name} took the referral (Landowner Referral).`, 'action');
    } else {
      s.timberDiscard.push(pend.sale);
      log(s, `${p.name} turned down the referral ${D.sale[pend.sale].name}.`, 'action');
    }
    s.pending = null;
  },

  work(D, s, pend, move) {
    const pi = pend.p;
    const p = s.players[pi];
    if (move.uid == null) {
      log(s, `${p.name} stays idle this month.`, 'work');
      s.pending = null;
      return;
    }
    const opt = pend.options.find((o) => o.uid === move.uid);
    if (!opt) throw new Error('That sale cannot be worked.');
    const sale = p.sales.find((x) => x.uid === move.uid);
    const card = D.sale[sale.id];
    let take = opt.loads;
    const cut = {};
    for (const sp of CUT_ORDER) {
      const k = Math.min(take, sale.logs[sp] || 0);
      if (!k) continue;
      sale.logs[sp] -= k;
      if (!sale.logs[sp]) delete sale.logs[sp];
      p.landing[sp] += k;
      cut[sp] = k;
      take -= k;
    }
    const loads = opt.loads - take;
    p.stats.harvested += loads;
    const fuel = fuelCost(D, s, p);
    pay(s, pi, fuel, 'fuel');
    const name = sale.hidden ? 'a scouted sale' : card.name;
    const cutText = Object.entries(cut).map(([sp, k]) => `${k} ${D.data.species[sp].name.toLowerCase()}`).join(', ');
    if (opt.status === 'shut') {
      p.rep = Math.max(s.rules.reputation.min, p.rep - opt.repLoss);
      p.workedShut = true;
      p.stats.shutMonths += 1;
      log(s, `${p.name} worked shut-down ground on ${name}: ${cutText} cut, $${fuel}k fuel, −${opt.repLoss} reputation.`, 'work');
    } else {
      log(s, `${p.name} worked ${name}: ${cutText} cut, $${fuel}k fuel.`, 'work');
    }
    if (!saleVolume(sale.logs)) {
      p.sales.splice(p.sales.indexOf(sale), 1);
      p.cash += sale.bond;
      p.stats.finished += 1;
      log(s, `${p.name} finished ${sale.hidden ? 'a scouted sale' : card.name}; bond of $${sale.bond}k returned.`, 'contract');
    }
    s.pending = null;
  },

  deliver(D, s, pend, move) {
    const pi = pend.p;
    const p = s.players[pi];
    const plan = (move.plan || []).filter((x) => x.loads > 0);
    if (!plan.length) {
      log(s, `${p.name} holds all wood at the landing.`, 'deliver');
      s.pending = null;
      return;
    }
    // Check the whole plan before changing anything.
    const left = { ...p.landing };
    const room = s.mills.map((ms) => millRoom(D, s, ms));
    for (const x of plan) {
      const ms = s.mills[x.mill];
      if (!ms) throw new Error('No such mill.');
      if (millPrice(D, s, ms, x.sp) === null) throw new Error(`${millCard(D, ms).name} doesn't buy ${D.data.species[x.sp].name}.`);
      if (!Number.isInteger(x.loads) || x.loads < 0) throw new Error('Deliver whole loads.');
      left[x.sp] -= x.loads;
      room[x.mill] -= x.loads;
      if (left[x.sp] < 0) throw new Error(`Not enough ${D.data.species[x.sp].name} at the landing.`);
      if (room[x.mill] < 0) throw new Error(`Not enough room at ${millCard(D, ms).name}.`);
    }
    for (const x of plan) {
      const ms = s.mills[x.mill];
      const price = millPrice(D, s, ms, x.sp);
      const bonus = x.sp === 'sw' ? Math.floor(x.loads / BUNDLE) * (millCard(D, ms).bundleBonus || 0) : 0;
      const paid = x.loads * price + bonus;
      p.landing[x.sp] -= x.loads;
      ms.used += x.loads;
      ms.wood = { ...(ms.wood || {}), [x.sp]: ((ms.wood || {})[x.sp] || 0) + x.loads }; // which wood sits in the slots (for the screen)
      p.cash += paid;
      p.stats.delivered += x.loads;
      if (x.sp === 'map' || x.sp === 'wal') p.stats.specialty += x.loads;
      p.deliveredThisSeason = true;
      log(s, `${p.name} delivered ${x.loads} ${D.data.species[x.sp].name.toLowerCase()} to ${millCard(D, ms).name} for $${paid}k${bonus ? ` (incl. $${bonus}k bundle bonus)` : ''}.`, 'deliver');
    }
    s.pending = null;
  },
};

function takeSale(D, s, pi, id, hidden) {
  const p = s.players[pi];
  const card = D.sale[id];
  pay(s, pi, saleCost(card), hidden ? 'a scouted sale' : card.name);
  p.sales.push({ uid: s.nextUid++, id, logs: { ...card.logs }, deadline: s.round + card.term - 1, bond: card.bond, hidden });
  if (!hidden) log(s, `${p.name} bought ${card.name} (${saleVolume(card.logs)} loads) for $${card.stumpage}k stumpage + $${card.bond}k bond.`, 'action');
}

// Apply one decision. Returns a new state; the old one is untouched (that's how undo works).
export function applyMove(D, s0, move) {
  if (!s0.pending) throw new Error('Nothing to decide right now.');
  const s = clone(s0);
  const pend = s.pending;
  if (FREE_MOVES.includes(move.kind) && pend.type !== 'action') throw new Error('Free actions are taken during your action turn.');
  HANDLERS[pend.type](D, s, pend, move);
  return advance(D, s);
}

// ---------------------------------------------------------------- scoring

const MEASURES = {
  loadsHarvested: (D, p) => p.stats.harvested,
  specialtyDelivered: (D, p) => p.stats.specialty,
  reputation: (D, p) => p.rep,
  fewestLoans: (D, p, s) => -debtOf(s, p),
  salesFinished: (D, p) => p.stats.finished,
  machineResale: (D, p) => totalResale(D, p),
};

export function awardMeasure(D, award, p, s) {
  return MEASURES[award.measure](D, p, s);
}

export function finalScores(D, s) {
  const out = s.players.map((p) => ({
    name: p.name,
    cash: p.cash,
    resale: totalResale(D, p),
    loanDebt: debtOf(s, p),
    awards: [],
    awardPoints: 0,
  }));
  for (const ai of s.awards) {
    const award = D.data.awards[ai];
    const vals = s.players.map((p) => awardMeasure(D, award, p, s));
    const best = Math.max(...vals);
    vals.forEach((v, i) => {
      if (v === best) {
        out[i].awards.push(award.title);
        out[i].awardPoints += s.rules.awards.points;
      }
    });
  }
  for (const f of out) f.total = f.cash + f.resale - f.loanDebt + f.awardPoints;
  return out;
}
