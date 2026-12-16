import { D, RULES } from './helpers.js';
import { newGame } from '../web/js/engine.js';
import { STRATEGIES, playComputers } from '../web/js/ai.js';
import { rand, hashSeed } from '../web/js/rng.js';
const [games, n, variant] = [Number(process.argv[2]), Number(process.argv[3]), process.argv[4]];
const R = structuredClone(RULES);
const V = {
  none: () => { R.equipmentFinancing = null; R.dealerOrder = null; },
  current: () => {},
  dealerOnly: () => { R.equipmentFinancing = null; },
  finOnly: () => { R.dealerOrder = null; },
  int2: () => { R.equipmentFinancing.interestPerSeason = 2; },
  down50: () => { R.equipmentFinancing.downPayment = 0.5; },
  prem10: () => { R.dealerOrder.premium = 10; },
  int2prem10: () => { R.equipmentFinancing.interestPerSeason = 2; R.dealerOrder.premium = 10; },
  int2down50: () => { R.equipmentFinancing.interestPerSeason = 2; R.equipmentFinancing.downPayment = 0.5; },
};
V[variant]();
const r = { rng: hashSeed('exp-' + variant) };
const stats = Object.fromEntries(STRATEGIES.map((s) => [s.name, { g: 0, w: 0, score: 0 }]));
for (let g = 0; g < games; g++) {
  const pool = [...STRATEGIES];
  const pick = Array.from({ length: n }, () => pool.splice(Math.floor(rand(r) * pool.length), 1)[0]);
  const s = playComputers(D, newGame(D, R, pick.map((st, i) => ({ name: `P${i + 1}`, kind: 'ai', strategy: st.name })), `x-${g}`));
  const top = Math.max(...s.final.map((f) => f.total));
  const w = s.final.filter((f) => f.total === top).length;
  s.final.forEach((f, i) => { const st = stats[pick[i].name]; st.g++; st.score += f.total; if (f.total === top) st.w += 1 / w; });
}
const out = Object.fromEntries(Object.entries(stats).map(([k, v]) => [k, [+(v.w / v.g * n / 1).toFixed(3), Math.round(v.score / v.g)]]));
console.log(JSON.stringify({ variant, n, games, out }));
