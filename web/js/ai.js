// Computer players: the nine strategies from sim/game2.py, ported to the full rules.
//
// Each strategy has the same settings as in the simulator:
//   plan      machines to buy, in order ([slot, machine id])
//   adaptive  instead of a plan, buy whatever machine on the lot pays back best
//   pref      how sales are valued: 'rate' (volume), 'value' (margin) or 'premium' (sugarbush and walnut)
//   borrow    how many loan notes it's willing to carry to buy things
//   backlog   how many seasons of work it wants lined up
//   push      when to work shut-down ground: never, always, cash (when short), keep4 (if reputation stays 4+)
//   stop      no machine purchases from this season (0-based) on
//   scoutBias chance of scouting instead of buying from the market
//   swOnly    only takes sales that are mostly softwood
//   repay     pays loans back when cash allows
//
// Differences from the simulator, because the full rules need them: machines must be on the lot to be
// bought; plans that would break the system-fit rule buy the extractor first (cut-to-length and softwood);
// scouting must keep at least one sale; sales cost stumpage plus bond.

import { rand } from './rng.js';
import { applyMove } from './engine.js';
import {
  PROCESSES, crewRate, ownedMachines, machineOptions, workOptions, bestDelivery, bestPrice, saleCost, canTakeSale,
  lowImpact,
} from './engine.js';

const S = (name, o) => ({ name, plan: [], adaptive: false, pref: 'rate', borrow: 10, backlog: 1.5, push: 'keep4', stop: 5, scoutBias: 0, swOnly: false, repay: true, ...o });

export const STRATEGIES = [
  S('Small hand crew', { plan: [['extract', 'mskid']], pref: 'value', borrow: 2, push: 'never' }),
  S('Walnut hunter', { pref: 'premium', borrow: 2, push: 'never', scoutBias: 0.5, backlog: 2.0 }),
  S('Mid (Bell)', { plan: [['buck', 'slash'], ['fell', 'bell'], ['extract', 'mskid']], borrow: 10 }),
  S('Cut-to-length', { plan: [['extract', 'bfwd'], ['fell', 'proc']], borrow: 20 }),
  S('Big buncher', { plan: [['buck', 'slash'], ['extract', 'bskid'], ['fell', 'fb']], borrow: 20, push: 'cash' }),
  S('Adaptive', { adaptive: true, borrow: 10 }),
  S('Conservative', { adaptive: true, borrow: 0, push: 'never', stop: 4 }),
  S('Leveraged rush', { plan: [['fell', 'fb'], ['extract', 'bskid'], ['buck', 'slash']], borrow: 30, push: 'always', repay: false }),
  S('Softwood specialist', { plan: [['fell', 'fb'], ['extract', 'bskid'], ['buck', 'slash']], borrow: 20, swOnly: true }),
];

export const strategyByName = (name) => STRATEGIES.find((x) => x.name === name) || STRATEGIES[5];

const PREMIUM = ['sugar', 'walnut'];
const vol = (logs) => Object.values(logs).reduce((a, b) => a + b, 0);

function credit(s, p, st) {
  return p.cash + s.rules.loans.size * Math.max(0, st.borrow - p.loans);
}

// How much a strategy likes a sale (from sale_score in the simulator; prices are the best mill prices in this game).
export function saleScore(D, s, p, st, id) {
  return scoreSale(D, p, st, D.sale[id], (sp) => bestPrice(D, s, sp), s.rules.softwoodWork);
}

// The same formula with any prices: sale has logs, density, ground, type and stumpage; priceOf(species) gives a price.
export function scoreSale(D, p, st, card, priceOf, swWork = null) {
  const v = vol(card.logs);
  const gross = Object.entries(card.logs).reduce((a, [sp, n]) => a + priceOf(sp) * n, 0);
  const margin = (gross - card.stumpage) / v;
  let r = crewRate(D, p, card.density);
  if (swWork && (swWork.saleTypes || []).includes(card.type)) r = Math.max(1, Math.floor(r * swWork.rateMultiplier));
  if (st.swOnly && (card.logs.sw || 0) < v * 0.6) return -1;
  let score;
  if (st.pref === 'value') score = margin * 2 + r * margin * 0.5;
  else if (st.pref === 'premium') score = margin * 3 + (PREMIUM.includes(card.type) ? 6 : 0);
  else score = r * margin;
  score *= Math.min(1, v / Math.max(1, r * 3));
  if (card.ground === 'frozen') score *= 0.7;
  if (card.ground === 'wet' && !lowImpact(D, p)) score *= 0.8;
  return score;
}

function backlogVolume(p) {
  return p.sales.reduce((a, x) => a + vol(x.logs), 0);
}

// Pick a machine purchase, or null.
function chooseMachine(D, s, pi, st) {
  const p = s.players[pi];
  if (s.round >= st.stop) return null;
  const opts = machineOptions(D, s, pi).filter((o) => !o.problem && o.emptied.length === 0 && o.price - o.refund <= credit(s, p, st));
  if (!st.adaptive) {
    // Drop plan steps already done.
    while (p.plan.length && p.slots[p.plan[0][0]] && p.slots[p.plan[0][0]].id === p.plan[0][1]) p.plan.shift();
    if (!p.plan.length) return null;
    const [slot, id] = p.plan[0];
    const fit = opts.filter((o) => o.id === id && o.fills.includes(slot)).sort((a, b) => a.price - b.price);
    return fit[0] || null;
  }
  // Adaptive: the purchase with the best payback over the rest of the game.
  const seasonsLeft = s.rules.seasons - s.round;
  const months = seasonsLeft * 3 * 0.7;
  const cur = crewRate(D, p, 'M');
  let best = null;
  let bestGain = 0;
  for (const o of opts) {
    const slots = { ...p.slots };
    for (const proc of PROCESSES) if (o.fills.includes(proc)) slots[proc] = { id: o.id, side: o.side };
    const now = crewRate(D, { slots }, 'M');
    const m = D.machine[o.id];
    const oldUpkeep = ownedMachines(p).filter((mc) => o.fills.some((f) => p.slots[f] && p.slots[f].uid === mc.uid)).reduce((a, mc) => a + s.rules.upkeepPerSeason[mc.id], 0);
    const oldFuel = ownedMachines(p).filter((mc) => o.fills.some((f) => p.slots[f] && p.slots[f].uid === mc.uid)).reduce((a, mc) => a + D.machine[mc.id].fuelPerMonth, 0);
    const gain = (now - cur) * 3.3 * months - (o.price - o.refund) + m[o.side].resale
      - (s.rules.upkeepPerSeason[o.id] - oldUpkeep) * seasonsLeft - (m.fuelPerMonth - oldFuel) * months;
    if (gain > bestGain) {
      best = o;
      bestGain = gain;
    }
  }
  return best;
}

// One decision for a computer player. Returns a move for applyMove.
export function aiMove(D, s) {
  const pend = s.pending;
  const p = s.players[pend.p];
  const st = strategyByName(p.strategy);
  if (!p.plan) p.plan = st.plan.map((x) => [...x]); // note: p is a copy inside applyMove, see initPlans
  switch (pend.type) {
    case 'action': {
      // Free actions first.
      if (st.repay && p.loans && p.cash >= s.rules.loans.size + 10) return { kind: 'repay' };
      if (st.repay && p.eqNotes && s.rules.equipmentFinancing && p.cash >= s.rules.equipmentFinancing.noteSize + 10) return { kind: 'repayEq' };
      const due = p.sales.find((x) => x.deadline === s.round && vol(x.logs) > crewRate(D, p, D.sale[x.id].density) * 3 * 0.5);
      if (due && p.cash >= s.rules.contracts.extensionFee && pend.n === 1) return { kind: 'extend', uid: due.uid };

      const up = chooseMachine(D, s, pend.p, st);
      if (up) return { kind: 'buyMachine', source: up.source, index: up.index, id: up.id, slot: up.slot };

      const need = crewRate(D, p, 'M') * 3 * st.backlog;
      if (backlogVolume(p) < need && s.round < s.rules.seasons - 1) {
        const cands = s.market.map((id, index) => ({ id, index }))
          .filter((x) => !canTakeSale(D, s, pend.p, x.id) && saleCost(D.sale[x.id]) <= credit(s, p, st));
        let best = null;
        for (const c of cands) {
          c.score = saleScore(D, s, p, st, c.id);
          if (!best || c.score > best.score) best = c;
        }
        const scout = rand(s) < st.scoutBias;
        if (best && best.score > 0 && !scout) return { kind: 'buySale', index: best.index };
        if (s.timberDeck.length + s.timberDiscard.length > 0 && credit(s, p, st) > 0) return { kind: 'scout' };
      }
      return { kind: 'pass' };
    }
    case 'scoutKeep': {
      let best = -1;
      let bestScore = -Infinity;
      pend.cards.forEach((id, k) => {
        if (canTakeSale(D, s, pend.p, id)) return;
        const sc = saleScore(D, s, p, st, id);
        if (sc > bestScore) {
          best = k;
          bestScore = sc;
        }
      });
      return { kind: 'keep', indices: best >= 0 && s.rules.scouting.keepAtLeast > 0 ? [best] : [] };
    }
    case 'referral': {
      const ok = !canTakeSale(D, s, pend.p, pend.sale) && saleCost(D.sale[pend.sale]) <= credit(s, p, st) && saleScore(D, s, p, st, pend.sale) > 0;
      return { kind: 'referral', buy: ok };
    }
    case 'work': {
      const opts = workOptions(D, s, pend.p, pend.m);
      const good = opts.find((o) => o.status === 'work');
      if (good) return { kind: 'work', uid: good.uid };
      const shut = opts.find((o) => o.status === 'shut');
      if (!shut || st.push === 'never') return { kind: 'work', uid: null };
      const free = shut.repLoss === 0;
      const go = free || st.push === 'always' || (st.push === 'cash' && p.cash < 15) || (st.push === 'keep4' && p.rep - shut.repLoss >= 4);
      return { kind: 'work', uid: go ? shut.uid : null };
    }
    case 'deliver':
      return { kind: 'deliver', plan: bestDelivery(D, s, pend.p) };
    default:
      throw new Error(`Computer player can't handle ${pend.type}.`);
  }
}

// Give every computer player its machine plan at the start of the game.
export function initPlans(s) {
  for (const p of s.players) if (p.kind === 'ai' && !p.plan) p.plan = strategyByName(p.strategy).plan.map((x) => [...x]);
  return s;
}

// Let the computer player whose turn it is make one decision. Works on a copy, so undo history is safe.
export function aiStep(D, s) {
  const copy = JSON.parse(JSON.stringify(s));
  return applyMove(D, copy, aiMove(D, copy));
}

// Play every computer decision until a human must decide (or the game ends).
export function playComputers(D, s) {
  let guard = 0;
  while (s.pending && s.players[s.pending.p].kind === 'ai') {
    s = aiStep(D, s);
    if (++guard > 5000) throw new Error('Computer players are stuck.');
  }
  return s;
}
