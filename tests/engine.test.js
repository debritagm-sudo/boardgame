// Checks the rules engine on its own: whole games, seeds, undo safety, hidden cards, and the rules
// the simulator doesn't have (bonds and deadlines, system fit, full bundles, rules-config changes).
//
// Run with: npm test

import { test } from 'node:test';
import assert from 'node:assert/strict';
import { D, RULES } from './helpers.js';
import { newGame, applyMove, totalResale, saleCost } from '../web/js/engine.js';
import { STRATEGIES, playComputers, aiStep } from '../web/js/ai.js';

const computers = (n) => Array.from({ length: n }, (_, i) => ({ name: `P${i + 1}`, kind: 'ai', strategy: STRATEGIES[(i * 4 + n) % 9].name }));
const humans = (n) => Array.from({ length: n }, (_, i) => ({ name: `H${i + 1}`, kind: 'human' }));
const rules = (change = {}) => ({ ...structuredClone(RULES), ...change });
const vol = (logs) => Object.values(logs).reduce((a, b) => a + b, 0);

test('the same seed always gives the same game; a different seed gives a different one', () => {
  const a = playComputers(D, newGame(D, rules(), computers(4), 'same'));
  const b = playComputers(D, newGame(D, rules(), computers(4), 'same'));
  const c = playComputers(D, newGame(D, rules(), computers(4), 'other'));
  assert.deepEqual(a, b);
  assert.notDeepEqual(a.final, c.final);
});

test('a move never changes the state it started from (so undo is safe)', () => {
  let s = newGame(D, rules(), humans(3), 'undo');
  for (let i = 0; i < 200 && !s.over; i++) {
    const before = JSON.stringify(s);
    const next = aiStep(D, s);
    assert.equal(JSON.stringify(s), before);
    s = next;
  }
});

test('whole games finish with sensible numbers at 2, 3 and 4 players, with several rule variants', () => {
  const variants = [{}, { actionsPerSeason: 2 }, { systemFit: false }, { timberMarket: { size: 4, refreshPerSeason: 2, discard: 'newest' } },
    { scouting: { draw: 2, keepAtLeast: 1 } }, { startingCash: 60 }];
  let games = 0;
  for (const change of variants) {
    for (const n of [2, 3, 4]) {
      for (let k = 0; k < 5; k++) {
        const r = rules(change);
        const s = playComputers(D, newGame(D, r, computers(n), `v${games}`));
        games++;
        assert.ok(s.over, 'game ended');
        assert.equal(s.final.length, n);
        s.players.forEach((p, i) => {
          const f = s.final[i];
          assert.ok(p.rep >= r.reputation.min && p.rep <= r.reputation.max, 'reputation stays on the track');
          assert.ok(p.loans >= 0 && p.cash >= 0, 'no negative cash or loans');
          assert.ok(Number.isInteger(p.cash), 'cash is whole coins');
          assert.equal(f.resale, totalResale(D, p));
          assert.equal(f.total, f.cash + f.resale - f.loanDebt + f.awardPoints, 'score = cash + resale − loans + awards');
        });
        for (const ms of s.mills) assert.ok(ms.yard >= 0 && ms.yard < r.millYard.spaces, 'mill yard stays on the track');
      }
    }
  }
});

test('actionsPerSeason in rules-config sets how many actions each player gets', () => {
  for (const actions of [2, 3, 4]) {
    let s = newGame(D, rules({ actionsPerSeason: actions }), humans(2), 'actions');
    let count = 0;
    while (s.round === 0 && ['action', 'scoutKeep', 'referral'].includes(s.pending.type)) {
      if (s.pending.type === 'action') count++;
      s = applyMove(D, s, s.pending.type === 'action' ? { kind: 'pass' } : { kind: 'keep', indices: [0] });
    }
    assert.equal(count, actions * 2);
  }
});

test('scouted sales stay hidden: their names never appear in the game log', () => {
  for (let g = 0; g < 12; g++) {
    let s = newGame(D, rules(), computers(4).map((x) => ({ ...x, strategy: 'Walnut hunter' })), `scout${g}`);
    const hidden = new Set();
    while (!s.over) {
      const pend = s.pending;
      s = aiStep(D, s);
      if (pend.type === 'scoutKeep') for (const p of s.players) for (const x of p.sales) if (x.hidden) hidden.add(D.sale[x.id].name);
    }
    assert.ok(hidden.size > 0, 'someone scouted');
    for (const l of s.log) for (const name of hidden) assert.ok(!l.text.includes(name), `log reveals ${name}: ${l.text}`);
  }
});

test('buying a sale costs stumpage plus bond and sets its deadline from the term', () => {
  let s = newGame(D, rules(), humans(2), 'buy');
  while (s.pending.type !== 'action') s = applyMove(D, s, { kind: 'referral', buy: false });
  const pi = s.pending.p;
  const id = s.market.find((x) => !D.sale[x].minReputation);
  const cash = s.players[pi].cash;
  s.players[pi].cash = 500;
  s = applyMove(D, s, { kind: 'buySale', index: s.market.indexOf(id) });
  const card = D.sale[id];
  const p = s.players[pi];
  assert.equal(p.cash, 500 - card.stumpage - card.bond);
  assert.equal(p.sales[0].deadline, card.term - 1, 'bought in season 1 (round 0), due at the end of season term');
  assert.equal(s.market.length, RULES.timberMarket.size, 'the market refills');
  assert.ok(cash >= 0);
});

test('short of cash, a purchase takes loan notes automatically', () => {
  let s = newGame(D, rules(), humans(2), 'loan');
  const pi = s.pending.p;
  const index = s.market.findIndex((x) => !D.sale[x].minReputation);
  const cost = saleCost(D.sale[s.market[index]]);
  s.players[pi].cash = 0;
  s = applyMove(D, s, { kind: 'buySale', index });
  const p = s.players[pi];
  assert.equal(p.loans, Math.ceil(cost / RULES.loans.size));
  assert.equal(p.cash, p.loans * RULES.loans.size - cost);
});

test('a missed deadline loses the bond and reputation, and the sale goes back', () => {
  let s = newGame(D, rules(), humans(2), 'deadline');
  const frozen = D.data.timberSales.find((x) => x.ground === 'frozen'); // can't be worked in spring
  const p0 = s.players[0];
  p0.sales.push({ uid: 9999, id: frozen.id, logs: { ...frozen.logs }, deadline: 0, bond: 5, hidden: false });
  const cash = p0.cash;
  const rep = p0.rep;
  while (s.round === 0) s = applyMove(D, s, s.pending.type === 'action' ? { kind: 'pass' } : { kind: 'work', uid: null });
  const p = s.players[0];
  assert.equal(p.sales.length, 0, 'the landowner took the sale back');
  assert.equal(p.rep, rep - RULES.contracts.missedDeadlineReputationLoss);
  assert.ok(p.cash < cash, 'upkeep paid, bond not returned');
  assert.ok(s.log.some((l) => l.text.includes('missed the deadline')));
});

test('finishing a sale returns its bond', () => {
  let s = newGame(D, rules(), humans(2), 'finish');
  const sale = D.data.timberSales.find((x) => x.ground === 'upland' && !x.deerSeason);
  const pi = s.first;
  s.players[pi].sales.push({ uid: 9999, id: sale.id, logs: { map: 1 }, deadline: 5, bond: 7, hidden: false });
  while (!(s.pending && s.pending.type === 'work' && s.pending.p === pi)) s = applyMove(D, s, s.pending.type === 'action' ? { kind: 'pass' } : { kind: 'work', uid: null });
  assert.ok(s.pending.options.length, 'this seed has workable weather in month 1');
  const before = s.players[pi].cash;
  s = applyMove(D, s, { kind: 'work', uid: 9999 });
  const p = s.players[pi];
  assert.equal(p.sales.length, 0);
  assert.equal(p.stats.finished, 1);
  assert.ok(s.log.some((l) => l.text.includes('bond of $7k returned')));
  assert.ok(p.cash >= before + 7 - 10, 'bond back, minus at most the fuel');
});

test('system fit: a forwarder crew can\'t buy a slasher (and can when the rule is off)', () => {
  for (const systemFit of [true, false]) {
    let s = newGame(D, rules({ systemFit }), humans(2), 'fit');
    const pi = s.pending.p;
    s.players[pi].slots.extract = { id: 'bfwd', side: 'used', uid: 900 };
    s.lot = [{ id: 'slash', side: 'used', uid: 901 }];
    const move = { kind: 'buyMachine', source: 'lot', index: 0, slot: null };
    if (systemFit) assert.throws(() => applyMove(D, s, move), /Forwarder crews/);
    else assert.equal(applyMove(D, s, move).players[pi].slots.buck.id, 'slash');
  }
});

test('buying a machine sells the one in its slot for its resale value', () => {
  let s = newGame(D, rules(), humans(2), 'swap');
  const pi = s.pending.p;
  s.players[pi].cash = 100;
  s.lot = [{ id: 'mskid', side: 'used', uid: 900 }];
  s = applyMove(D, s, { kind: 'buyMachine', source: 'lot', index: 0, slot: null });
  const p = s.players[pi];
  assert.equal(p.slots.extract.id, 'mskid');
  assert.equal(p.cash, 100 + D.machine.sskid.used.resale - D.machine.mskid.used.price);
  assert.ok(s.lot.some((c) => c.id === 'sskid' && c.side === 'used'), 'the old skidder goes to the lot, used side up');
});

test('a processor fills fell and buck; both chainsaw crews are sold', () => {
  let s = newGame(D, rules({ systemFit: false }), humans(2), 'proc');
  const pi = s.pending.p;
  s.players[pi].cash = 200;
  s.lot = [{ id: 'proc', side: 'used', uid: 900 }];
  s = applyMove(D, s, { kind: 'buyMachine', source: 'lot', index: 0, slot: null });
  const p = s.players[pi];
  assert.equal(p.slots.fell.uid, p.slots.buck.uid);
  assert.equal(p.cash, 200 + 2 * D.machine.saw.new.resale - D.machine.proc.used.price);
  assert.equal(s.supply.saw, D.machine.saw.startingCards - 4 + 2, 'chainsaw crews go back to the supply');
});

test('a full-bundles-only mill refuses part bundles', () => {
  let s = newGame(D, rules(), humans(2), 'bundles');
  const adk = D.data.mills.findIndex((m) => m.fullBundlesOnly);
  s.mills = [{ i: adk, yard: 0, covered: 0, adjust: 0, used: 0 }];
  s.players.forEach((p) => { p.landing.sw = 7; });
  while (s.pending.type !== 'deliver') s = applyMove(D, s, s.pending.type === 'action' ? { kind: 'pass' } : { kind: 'work', uid: null });
  const opt = s.pending.options.find((o) => o.sp === 'sw');
  assert.equal(opt.max, 5, 'only whole bundles are offered');
  assert.throws(() => applyMove(D, s, { kind: 'deliver', plan: [{ mill: 0, sp: 'sw', loads: 7 }] }), /full bundles/);
  const after = applyMove(D, s, { kind: 'deliver', plan: [{ mill: 0, sp: 'sw', loads: 5 }] });
  assert.equal(after.players[s.pending.p].landing.sw, 2);
});

test('every card in data/ can be dealt and played (the decks are complete)', () => {
  const s = newGame(D, rules(), computers(4), 'decks');
  assert.equal(s.timberDeck.length + s.market.length, D.data.timberSales.length);
  assert.equal(s.equipDeck.length + s.lot.length, D.data.machines.reduce((a, m) => a + m.inDeck, 0));
  for (const season of D.data.seasons) assert.equal(s.weatherDecks[season.id].length + (season.id === 'spring' ? 1 : 0), D.data.weather.filter((w) => w.season === season.id).reduce((a, w) => a + w.count, 0));
  assert.ok(D.data.timberSales.every((x) => vol(x.logs) > 0));
});
