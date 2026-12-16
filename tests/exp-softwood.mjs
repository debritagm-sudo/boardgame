// Softwood balance experiment: node tests/exp-softwood.mjs GAMES PLAYERS PRICEBUMP MULT PLAN
import { DATA, RULES } from './helpers.js';
import { prepare, newGame } from '../web/js/engine.js';
import { STRATEGIES, playComputers } from '../web/js/ai.js';
import { rand, hashSeed } from '../web/js/rng.js';
const [games, n, bump, mult, plan] = [Number(process.argv[2]), Number(process.argv[3]), Number(process.argv[4]), Number(process.argv[5]), process.argv[6] || 'orig'];
const data = structuredClone(DATA);
for (const m of data.mills) if (m.kind === 'softwood' && m.prices.sw !== undefined) m.prices.sw += bump;
const D = prepare(data);
const R = structuredClone(RULES);
R.softwoodWork.rateMultiplier = mult;
const sw = STRATEGIES.find((x) => x.name === 'Softwood specialist');
sw.plan = { orig: [['extract', 'bfwd'], ['fell', 'proc']], ctl: [['extract', 'sfwd'], ['fell', 'proc'], ['extract', 'bfwd']], skid: [['fell', 'fb'], ['extract', 'bskid'], ['buck', 'slash']] }[plan];
const r = { rng: hashSeed(`sw-${bump}-${mult}-${plan}-${n}`) };
const stats = Object.fromEntries(STRATEGIES.map((s) => [s.name, { g: 0, w: 0, score: 0 }]));
for (let g = 0; g < games; g++) {
  const pool = [...STRATEGIES];
  const pick = Array.from({ length: n }, () => pool.splice(Math.floor(rand(r) * pool.length), 1)[0]);
  const s = playComputers(D, newGame(D, R, pick.map((st, i) => ({ name: `P${i + 1}`, kind: 'ai', strategy: st.name })), `s-${g}`));
  const top = Math.max(...s.final.map((f) => f.total));
  const w = s.final.filter((f) => f.total === top).length;
  s.final.forEach((f, i) => { const st = stats[pick[i].name]; st.g++; st.score += f.total; if (f.total === top) st.w += 1 / w; });
}
const out = Object.fromEntries(Object.entries(stats).map(([k, v]) => [k, [+(v.w / v.g * n).toFixed(3), Math.round(v.score / v.g)]]));
console.log(JSON.stringify({ bump, mult, plan, n, games, out }));
