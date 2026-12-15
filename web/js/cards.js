// How each card and board looks on screen. Pure functions that return HTML text.
//
// Art: each card tries ../art/<name>.jpg and falls back to a plain colored panel if the file isn't there.
//   timber sales  art/sale-<type>.jpg       (sale-pine.jpg, sale-bottom.jpg, ...)
//   machines      art/machine-<id>.jpg      (machine-fb.jpg, machine-bskid.jpg, ...)
//   mills         art/mill-<kind>.jpg       (mill-hardwood.jpg, mill-softwood.jpg)
//   weather       art/weather-<art>.jpg     (weather-mud.jpg, weather-freeze.jpg, ...)

import {
  millCard, millCapacity, millPrice, crewRate, processRates, PROCESSES, PROCESS_NAMES, BUNDLE, seasonOf, yearOf, awardMeasure,
} from './engine.js';

export const esc = (t) => String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
export const money = (n) => (n < 0 ? `−$${-n}k` : `$${n}k`);
const vol = (logs) => Object.values(logs).reduce((a, b) => a + b, 0);
const GROUND = { upland: 'Upland', wet: 'Wet', frozen: 'Frozen only' };
const DENS = { L: 'Low', M: 'Medium', H: 'High' };
const STATUS = { work: 'Workable', shut: 'Shut down', closed: 'Not workable' };

// Which art files exist: each is checked once; when one loads, the screen is redrawn to show it.
const artFound = {};
let artListener = () => {};
export function onArtFound(fn) {
  artListener = fn;
}
function checkArt(file) {
  if (file in artFound || typeof Image === 'undefined') return;
  artFound[file] = null;
  const img = new Image();
  img.onload = () => { artFound[file] = true; artListener(); };
  img.onerror = () => { artFound[file] = false; };
  img.src = `../art/${file}.jpg`;
}

export function art(file, color, label = '') {
  checkArt(file);
  const img = artFound[file] ? `<img src="../art/${file}.jpg" alt="">` : `<span class="art-label">${esc(label)}</span>`;
  return `<div class="art" style="background:${color}">${img}</div>`;
}

export function logChips(D, logs) {
  return ['wal', 'map', 'oak', 'sw']
    .filter((sp) => logs[sp])
    .map((sp) => `<span class="chip" title="${esc(D.data.species[sp].name)}"><i class="dot" style="background:${D.data.species[sp].color}"></i>${logs[sp]} ${esc(D.data.species[sp].name.split(' ').pop().toLowerCase())}</span>`)
    .join('');
}

export function seasonLabel(D, round) {
  return `Y${yearOf(round)} ${seasonOf(D, round).name}`;
}

// A timber sale. `owned` is the player's copy (remaining logs, deadline) when it belongs to someone.
export function saleCard(D, id, { owned = null, footer = '', selected = false, s = null } = {}) {
  const c = D.sale[id];
  const t = D.data.saleTypes[c.type];
  const logs = owned ? owned.logs : c.logs;
  const due = owned && s ? `<div class="due ${owned.deadline <= s.round ? 'due-now' : ''}">Due end of ${seasonLabel(D, owned.deadline)}</div>` : '';
  return `<div class="card sale ${selected ? 'selected' : ''}">
  ${art(`sale-${c.type}`, t.color, t.name)}
  <div class="ribbon" style="background:${t.color}">${esc(c.name)}</div>
  <div class="meds"><span class="med gold" title="Stumpage">${money(c.stumpage)}</span><span class="med" title="Contract term">${c.term} seas.</span><span class="med" title="Performance bond, returned when finished">bond ${money(c.bond)}</span></div>
  <div class="line">${esc(t.name)} · ${vol(logs)}${owned ? ` of ${vol(c.logs)}` : ''} loads</div>
  <div class="chips">${logChips(D, logs)}</div>
  <div class="line small">Density ${DENS[c.density]} · ${GROUND[c.ground]}${c.deerSeason ? ' · <b title="No work during deer season">Deer season</b>' : ''}${c.minReputation ? ` · <b>Rep ${c.minReputation}+</b>` : ''}</div>
  ${due}${footer}
</div>`;
}

export function hiddenSaleCard(owned, D, s) {
  return `<div class="card sale back"><div class="back-face">Scouted sale<br><small>hidden</small></div>
  ${s ? `<div class="due">Due end of ${seasonLabel(D, owned.deadline)}</div>` : ''}</div>`;
}

export function machineCard(D, card, { footer = '', compact = false, s = null } = {}) {
  const m = D.machine[card.id];
  const side = m[card.side];
  const color = { fell: '#B4521C', extract: '#2E5F6B', buck: '#6B4E8A' }[m.processes[0]];
  const dm = m.densityModifier ? `L ${sign(m.densityModifier.L)} · M ${sign(m.densityModifier.M)} · H ${sign(m.densityModifier.H)}` : 'no density effect';
  const upkeep = s ? s.rules.upkeepPerSeason[card.id] : null;
  return `<div class="card machine ${compact ? 'compact' : ''}">
  ${art(`machine-${card.id}`, card.side === 'used' ? '#8A7E6A' : color)}
  <div class="ribbon" style="background:${m.ribbonColor}">${esc(m.name)}</div>
  <div class="line small">${card.side === 'new' ? 'New' : m.new ? 'Used' : 'Used only'} · ${m.size} · ${m.processes.map((p) => PROCESS_NAMES[p]).join(m.covers === 'either' ? ' or ' : ' + ')}</div>
  <div class="line"><b class="big">${m.rate}</b> loads/month · ${esc(dm)}</div>
  <div class="meds"><span class="med gold" title="Price">${money(side.price)}</span><span class="med" title="Resale">resale ${money(side.resale)}</span>${upkeep !== null ? `<span class="med" title="Upkeep per season">upkeep ${money(upkeep)}</span>` : ''}<span class="med" title="Fuel per working month">fuel ${money(m.fuelPerMonth)}</span></div>
  ${footer}
</div>`;
}

const sign = (n) => (n > 0 ? `+${n}` : n < 0 ? `−${-n}` : '0');

export function weatherCard(D, wi, month) {
  if (wi === undefined) return `<div class="card weather empty"><div class="back-face">Month ${month + 1}<br><small>not yet revealed</small></div></div>`;
  const w = D.data.weather[wi];
  const season = D.data.seasons.find((x) => x.id === w.season);
  const row = (g) => `<div class="wrow"><span>${GROUND[g]}</span><span class="st st-${w[g]}">${STATUS[w[g]]}</span></div>`;
  return `<div class="card weather">
  ${art(`weather-${w.art}`, season.color, w.title)}
  <div class="banner" style="background:${season.weatherBanner};color:${season.weatherBannerText}">Month ${month + 1} · ${esc(w.month)}</div>
  <div class="title">${esc(w.title)}</div>${row('upland')}${row('wet')}${row('frozen')}
  ${w.millYardBonus ? '<div class="note good">Good weather: every mill yard +1</div>' : ''}
</div>`;
}

export function eventCard(D, ei, label) {
  const e = D.data.marketEvents[ei];
  return `<div class="card text-card ${e.kind}"><div class="tag">${esc(label)}</div><div class="title">${esc(e.title)}</div><div class="text">${e.text}</div></div>`;
}

export function conditionCard(D, ci) {
  const c = D.data.marketConditions[ci];
  return `<div class="card text-card condition"><div class="tag">Market condition · whole game</div><div class="title">${esc(c.title)}</div><div class="text">${c.text}</div></div>`;
}

export function awardCard(D, s, ai) {
  const a = D.data.awards[ai];
  const vals = s.players.map((p) => awardMeasure(D, a, p, s));
  const best = Math.max(...vals);
  const leaders = s.players.filter((_, i) => vals[i] === best).map((p) => p.name).join(', ');
  return `<div class="card text-card award"><div class="tag">End-game award · +${money(s.rules.awards.points)}</div><div class="title">${esc(a.title)}</div><div class="text">${esc(a.text)}</div><div class="small">Leading: ${esc(leaders)}</div></div>`;
}

export function millBoard(D, s, ms) {
  const m = millCard(D, ms);
  const cap = millCapacity(D, s, ms);
  const soft = m.kind === 'softwood';
  const prices = Object.keys(m.prices).map((sp) => {
    const now = millPrice(D, s, ms, sp);
    const base = m.prices[sp];
    const diff = now !== base ? ` <small class="${now > base ? 'up' : 'down'}">(${sign(now - base)})</small>` : '';
    return `<span class="price"><i class="dot" style="background:${D.data.species[sp].color}"></i>${esc(D.data.species[sp].name)} <b>${money(now)}</b>${diff}</span>`;
  }).join('');
  const Y = s.rules.millYard;
  const yard = m.quota
    ? `<div class="yard">${Array.from({ length: Y.spaces }, (_, i) => `<span class="ys ${i >= Y.quotaAt ? 'red' : ''} ${i === ms.yard ? 'on' : ''}">${i}</span>`).join('')}</div>`
    : '<div class="small">No yard track: never on quota.</div>';
  const unit = soft ? BUNDLE : 1;
  const slots = Math.ceil(cap / unit);
  const usedSlots = ms.used / unit;
  const dots = Array.from({ length: slots }, (_, i) => `<span class="slot ${soft ? 'bundle' : ''} ${i < Math.floor(usedSlots) ? 'full' : i < usedSlots ? 'part' : ''}"></span>`).join('');
  return `<div class="mill">
  ${art(`mill-${m.kind}`, m.color, '')}
  <div class="ribbon" style="background:${m.color}">${esc(m.name)}</div>
  <div class="prices">${prices}</div>
  <div class="small"><b>${soft ? 'Bundle slots' : 'Delivery slots'}:</b> ${soft ? `${ms.used} of ${cap} loads` : `${ms.used} of ${cap}`} used this season${ms.covered ? ` · <b class="down">${s.rules.millYard.slotsCovered} covered by quota</b>` : ''}</div>
  <div class="slots">${dots || '<span class="small">no slots open</span>'}</div>
  <div class="small"><b>Yard</b> (red = quota next season)</div>${yard}
  <div class="quirk">${esc(m.quirk)}</div>
</div>`;
}

export function crewSummary(D, p) {
  const r = processRates(D, p, 'M');
  return `${PROCESSES.map((x) => `${PROCESS_NAMES[x]} ${r[x]}`).join(' · ')} → <b>${crewRate(D, p, 'M')}</b>/month (medium density; low ${crewRate(D, p, 'L')}, high ${crewRate(D, p, 'H')})`;
}
