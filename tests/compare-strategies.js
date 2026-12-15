// Balance report (not a pass/fail test): how often each computer strategy wins,
// in the Python simulator and in the browser game's full rules, side by side.
//
//   npm run compare            (400 games each at 4 players)
//   npm run compare -- 1000 2  (1000 games at 2 players)
//
// The two won't agree exactly: the full rules add bonds, deadlines, mill boards, events
// and weather cards that the simulator doesn't have. Big gaps point at rules worth a look.

import { execFileSync } from 'node:child_process';
import { D, RULES, ROOT } from './helpers.js';
import { newGame } from '../web/js/engine.js';
import { STRATEGIES, playComputers } from '../web/js/ai.js';
import { rand, hashSeed } from '../web/js/rng.js';

const games = Number(process.argv[2] || 400);
const n = Number(process.argv[3] || 4);

function engineTournament() {
  const r = { rng: hashSeed('compare') };
  const stats = Object.fromEntries(STRATEGIES.map((s) => [s.name, { g: 0, w: 0, score: 0 }]));
  for (let g = 0; g < games; g++) {
    const pool = [...STRATEGIES];
    const pick = Array.from({ length: n }, () => pool.splice(Math.floor(rand(r) * pool.length), 1)[0]);
    const s = playComputers(D, newGame(D, RULES, pick.map((st, i) => ({ name: `P${i + 1}`, kind: 'ai', strategy: st.name })), `compare-${g}`));
    const top = Math.max(...s.final.map((f) => f.total));
    const winners = s.final.filter((f) => f.total === top).length;
    s.final.forEach((f, i) => {
      const st = stats[pick[i].name];
      st.g += 1;
      st.score += f.total;
      if (f.total === top) st.w += 1 / winners;
    });
  }
  return Object.fromEntries(Object.entries(stats).map(([k, v]) => [k, [v.w / v.g, v.score / v.g]]));
}

function simTournament() {
  const code = `import sys, json; sys.path.insert(0, ${JSON.stringify(`${ROOT}/sim`)}); import game2 as G
out, meta = G.tournament(G.RULES, games=${games}, n=${n}, seed=7)
print(json.dumps(out))`;
  try {
    return JSON.parse(execFileSync('python3', ['-c', code], { encoding: 'utf8' }));
  } catch (e) {
    return null;
  }
}

const pct = (x) => `${Math.round(x * 100)}%`.padStart(5);
const sim = simTournament();
const eng = engineTournament();
console.log(`${games} games each, ${n} players. Win rate (average score $k)\n`);
console.log(`${'Strategy'.padEnd(22)} ${'Simulator'.padStart(16)} ${'Browser game'.padStart(16)}`);
for (const st of STRATEGIES) {
  const a = sim && sim[st.name] ? `${pct(sim[st.name][0])} (${Math.round(sim[st.name][1])})` : 'n/a';
  const b = `${pct(eng[st.name][0])} (${Math.round(eng[st.name][1])})`;
  console.log(`${st.name.padEnd(22)} ${a.padStart(16)} ${b.padStart(16)}`);
}
if (!sim) console.log('\n(python3 not found: simulator column skipped)');
