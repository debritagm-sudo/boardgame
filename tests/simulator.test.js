// Checks the browser game's rules engine against the Python simulator (sim/game2.py).
//
// The simulator plays a simpler version of the game (no mill boards, bonds, events or weather cards),
// so whole games can't match. These tests check every rule the two share: for random inputs made
// from the same seed, the simulator's answer and the engine's answer must be identical.
// The engine is run with the simulator's settings (its upkeep table, interest, forwarder rule).
//
// Run with: npm test

import { test } from 'node:test';
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { D, RULES, ROOT } from './helpers.js';
import { crewRate, upkeepCost, fuelCost, totalResale, lowImpact, pay, finalScores, workOptions } from '../web/js/engine.js';
import { scoreSale, strategyByName } from '../web/js/ai.js';

const SEEDS = [1, 2, 3, 4, 5];

function simulator(seed) {
  try {
    return JSON.parse(execFileSync('python3', [`${ROOT}/tests/sim_reference.py`, String(seed)], { encoding: 'utf8', maxBuffer: 1 << 26 }));
  } catch (e) {
    return null;
  }
}

// The engine's rules with the simulator's numbers.
function simRules(ref) {
  const r = structuredClone(RULES);
  r.upkeepPerSeason = Object.fromEntries(Object.entries(ref.machines).map(([id, m]) => [id, m.upkeep]));
  r.loans = { size: 10, interestPerSeason: ref.rules.interest };
  r.awards = { drawn: 3, points: ref.rules.award };
  // Simulator default: half output on shut-down ground; forwarders work it free (fwd_free) at the same half output.
  r.wetGround = { output: ref.rules.push_rate, reputationLoss: 1, forwarderOutput: ref.rules.push_rate, forwarderReputationLoss: 0 };
  r.softwoodWork = null; // the simulator has no softwood speed-up
  return r;
}

let uid = 1;
// An engine player with this crew. The simulator's machines are used ones (a chainsaw crew is new).
function crew(slots) {
  const card = (id) => ({ id, side: D.machine[id].used ? 'used' : 'new', uid: uid++ });
  const out = { fell: card(slots.fell), extract: card(slots.extract), buck: null };
  out.buck = slots.fell === 'proc' ? out.fell : card(slots.buck);
  return out;
}

function stubState(rules, players = []) {
  return { rules, round: 0, n: players.length, conditions: [], activeEvents: [], players, log: [], weather: [], mills: [] };
}

const newPlayer = (slots, extra = {}) => ({
  name: 'P', slots: crew(slots), cash: 0, loans: 0, rep: 5, sales: [], landing: { map: 0, oak: 0, wal: 0, sw: 0 },
  stats: { harvested: 0, specialty: 0, finished: 0, delivered: 0, shutMonths: 0 }, ...extra,
});

for (const seed of SEEDS) {
  const ref = simulator(seed);
  const skip = ref ? false : 'python3 is not available, so the simulator could not be asked';

  test(`seed ${seed}: crew production matches the simulator on every density`, { skip }, () => {
    for (const c of ref.crews) {
      const p = newPlayer(c.slots);
      for (const d of 'LMH') assert.equal(crewRate(D, p, d), c.rate[d], `${JSON.stringify(c.slots)} on density ${d}`);
    }
  });

  test(`seed ${seed}: output on shut-down ground matches the simulator`, { skip }, () => {
    const rules = simRules(ref);
    const mud = D.data.weather.findIndex((w) => w.season === 'spring' && w.wet === 'shut' && w.upland === 'shut');
    for (const c of ref.crews) {
      for (const d of 'LMH') {
        const card = D.data.timberSales.find((x) => x.density === d && x.ground !== 'frozen');
        const p = newPlayer(c.slots, { sales: [{ uid: 1, id: card.id, logs: { sw: 999 } }] });
        const s = stubState(rules, [p]);
        s.weather = [mud];
        const [opt] = workOptions(D, s, 0, 0);
        assert.equal(opt.status, 'shut');
        assert.equal(opt.loads, c.half[d], `${JSON.stringify(c.slots)} on density ${d}`);
        assert.equal(opt.repLoss, c.lowImpact ? 0 : 1, 'reputation loss (forwarders free in the simulator)');
      }
    }
  });

  test(`seed ${seed}: upkeep, fuel, resale and ground impact match the simulator`, { skip }, () => {
    const rules = simRules(ref);
    for (const c of ref.crews) {
      const p = newPlayer(c.slots);
      const s = stubState(rules, [p]);
      const what = JSON.stringify(c.slots);
      assert.equal(upkeepCost(D, s, p), c.upkeep, `upkeep for ${what}`);
      assert.equal(fuelCost(D, s, p), c.fuel, `fuel for ${what}`);
      assert.equal(totalResale(D, p), c.resale, `resale for ${what}`);
      assert.equal(lowImpact(D, p), c.lowImpact, `low ground impact for ${what}`);
    }
  });

  test(`seed ${seed}: paying with too little cash takes loans like the simulator`, { skip }, () => {
    const rules = simRules(ref);
    for (const c of ref.pay) {
      const p = newPlayer({ fell: 'saw', extract: 'sskid', buck: 'saw' }, { cash: c.cash, loans: c.loans });
      const s = stubState(rules, [p]);
      pay(s, 0, c.amount, 'a test');
      assert.deepEqual([p.cash, p.loans], [c.cashAfter, c.loansAfter], `cash ${c.cash}, ${c.loans} loans, paying ${c.amount}`);
    }
  });

  test(`seed ${seed}: final scores and awards match the simulator`, { skip }, () => {
    const rules = simRules(ref);
    const AWARD = { harvested: 'loadsHarvested', spec: 'specialtyDelivered', rep: 'reputation', debt: 'fewestLoans', finished: 'salesFinished', iron: 'machineResale' };
    for (const g of ref.scores) {
      const players = g.players.map((x) => newPlayer(x.slots, {
        cash: x.cash, loans: x.loans, rep: x.rep, stats: { harvested: x.harvested, specialty: x.spec, finished: x.finished },
      }));
      const s = stubState(rules, players);
      s.awards = g.awards.map((a) => D.data.awards.findIndex((x) => x.measure === AWARD[a]));
      assert.deepEqual(finalScores(D, s).map((f) => f.total), g.score, `awards ${g.awards.join(', ')}`);
    }
  });

  test(`seed ${seed}: computer players value sales like the simulator`, { skip }, () => {
    for (const c of ref.saleScores) {
      const p = newPlayer(c.slots);
      const sale = { logs: c.sale.logs, density: c.sale.dens, ground: c.sale.ground, type: c.sale.type, stumpage: c.sale.cost };
      const got = scoreSale(D, p, strategyByName(c.strategy), sale, (sp) => ref.price[sp]);
      assert.ok(Math.abs(got - c.score) < 1e-9, `${c.strategy} on ${c.sale.type}: engine ${got}, simulator ${c.score}`);
    }
  });
}

// Not a pass/fail check: lists where the card data in data/ differs from the simulator's built-in numbers,
// so you can see when the two drift apart. Shown in the test output.
test('report: card data compared with the simulator', (t) => {
  const ref = simulator(1);
  if (!ref) return t.skip('python3 is not available');
  const diffs = [];
  for (const [id, m] of Object.entries(ref.machines)) {
    const card = D.machine[id];
    const side = card.used || card.new;
    const rate = Math.max(...Object.values(m.rates));
    if (card.rate !== rate) diffs.push(`${card.name}: rate ${card.rate} on the card, ${rate} in the simulator`);
    if (side.price !== m.price) diffs.push(`${card.name}: ${card.used ? 'used' : 'new'} price $${side.price}k on the card, $${m.price}k in the simulator`);
    if (side.resale !== m.resale) diffs.push(`${card.name}: resale $${side.resale}k on the card, $${m.resale}k in the simulator`);
    if (card.fuelPerMonth !== m.fuel) diffs.push(`${card.name}: fuel $${card.fuelPerMonth}k on the card, $${m.fuel}k in the simulator`);
    if (RULES.upkeepPerSeason[id] !== m.upkeep) diffs.push(`${card.name}: upkeep $${RULES.upkeepPerSeason[id]}k in rules-config, $${m.upkeep}k in the simulator`);
  }
  if (RULES.startingCash !== ref.rules.start_cash) diffs.push(`starting cash $${RULES.startingCash}k in rules-config, $${ref.rules.start_cash}k in the simulator`);
  if (RULES.loans.interestPerSeason !== ref.rules.interest) diffs.push(`loan interest $${RULES.loans.interestPerSeason}k in rules-config, $${ref.rules.interest}k in the simulator`);
  for (const [type, , [lo, hi], , dens, ground] of ref.saleTypes) {
    for (const c of D.data.timberSales.filter((x) => x.type === type)) {
      const v = Object.values(c.logs).reduce((a, b) => a + b, 0);
      if (v < lo || v > hi) diffs.push(`${c.name}: ${v} loads, outside the simulator's ${lo}–${hi} for ${type}`);
      if (c.density !== dens || c.ground !== ground) diffs.push(`${c.name}: ${c.density}/${c.ground}, simulator ${dens}/${ground}`);
    }
  }
  t.diagnostic(diffs.length ? `${diffs.length} differences from the simulator:` : 'Card data matches the simulator.');
  for (const d of diffs) t.diagnostic(`  ${d}`);
});
