// The screens: setup, rules settings, the game itself, and the final scores.
// Every change redraws the screen from the game state (no hidden screen state to get out of step).

import {
  prepare, newGame, applyMove, turnOrder, seasonOf, yearOf, machineOptions, canTakeSale, saleCost, bestDelivery,
  millCard, PROCESSES, PROCESS_NAMES, totalResale, machineResale, fuelCost, crewRate, awardMeasure, millPrice,
} from './engine.js';
import { STRATEGIES, aiStep } from './ai.js';
import * as C from './cards.js';
import * as P from './pieces.js';

const { esc, money } = C;
const RULES_KEY = 'loggame.rules.v1';
const SAVE_KEY = 'loggame.save.v1';
const SEATS_KEY = 'loggame.seats.v1';

const app = {
  D: null,
  defaults: null, // rules-config.json as in the repo
  rules: null, // rules used for the next game (defaults + your settings)
  s: null, // current game state
  history: [], // states before each human move, for undo
  viewer: null, // which seat is looking at the screen (for hidden cards)
  screen: 'setup',
  error: '',
  deliverPlan: null,
  scoutPick: [],
  showLog: true,
  zoom: null, // which card is shown full size
};
const millPriceOf = (ms, sp) => millPrice(app.D, app.s, ms, sp);

const root = () => document.getElementById('app');
const humans = (s) => s.players.map((p, i) => (p.kind === 'human' ? i : -1)).filter((i) => i >= 0);

// ---------------------------------------------------------------- start up

async function load() {
  try {
    const [data, rules] = await Promise.all(['../data/game-data.json', '../data/rules-config.json'].map((u) => fetch(u, { cache: 'no-cache' }).then((r) => {
      if (!r.ok) throw new Error(`${u}: ${r.status}`);
      return r.json();
    })));
    app.D = prepare(data);
    app.defaults = rules;
    app.rules = mergeRules(rules, JSON.parse(localStorage.getItem(RULES_KEY) || 'null'));
  } catch (e) {
    root().innerHTML = `<div class="panel narrow"><h1>Couldn't load the game data</h1><p>${esc(e.message)}</p>
    <p>The game reads <code>data/game-data.json</code> and <code>data/rules-config.json</code>, so it has to be opened through a web server, not as a file.
    On GitHub Pages this just works. On your computer, run <code>python3 -m http.server</code> in the repository folder and open <code>http://localhost:8000/web/</code>.</p></div>`;
    return;
  }
  render();
}

// Your saved settings on top of the repo's rules-config.json (keys that no longer exist are dropped).
function mergeRules(base, saved) {
  if (saved === null || saved === undefined) return structuredClone(base);
  if (typeof base !== 'object' || base === null || Array.isArray(base)) return typeof saved === typeof base ? saved : base;
  const out = {};
  for (const k in base) out[k] = k in saved && !k.startsWith('_') ? mergeRules(base[k], saved[k]) : structuredClone(base[k]);
  return out;
}

function rulesChanged() {
  const strip = (o) => JSON.stringify(o, (k, v) => (k.startsWith('_') ? undefined : v));
  return strip(app.rules) !== strip(app.defaults);
}

// ---------------------------------------------------------------- drawing

function render() {
  const r = root();
  if (app.screen === 'setup') r.innerHTML = setupScreen();
  else if (app.screen === 'settings') r.innerHTML = settingsScreen();
  else r.innerHTML = gameScreen();
  if (app.screen === 'game') {
    const lg = document.querySelector('.log-list');
    if (lg) lg.scrollTop = lg.scrollHeight;
    fitTable();
  }
}

// Shrink the table a little (down to 80%) when the window is too short to show it all.
function fitTable() {
  const t = document.querySelector('.table');
  if (!t) return;
  t.style.zoom = '';
  if (window.innerWidth <= 1100) return;
  const z = Math.max(0.8, Math.min(1, t.clientHeight / t.scrollHeight));
  if (z < 0.995) t.style.zoom = z;
}
window.addEventListener('resize', fitTable);

// ---------------------------------------------------------------- setup screen

function defaultSeats() {
  const saved = JSON.parse(localStorage.getItem(SEATS_KEY) || 'null');
  if (saved) return saved;
  return [
    { name: 'Player 1', kind: 'human', strategy: 'Adaptive' },
    { name: 'Player 2', kind: 'ai', strategy: 'Small hand crew' },
    { name: 'Player 3', kind: 'ai', strategy: 'Mid (Bell)' },
    { name: 'Player 4', kind: 'ai', strategy: 'Big buncher' },
  ];
}

function randomSeed() {
  const words = ['maple', 'oak', 'walnut', 'pine', 'spruce', 'hemlock', 'birch', 'cedar', 'ash', 'cherry', 'tamarack', 'basswood'];
  return `${words[Math.floor(Math.random() * words.length)]}-${Math.floor(Math.random() * 9000 + 1000)}`;
}

function setupScreen() {
  const seats = app.seats || (app.seats = defaultSeats());
  const count = app.count || (app.count = 4);
  const saved = localStorage.getItem(SAVE_KEY);
  const seatRows = seats.slice(0, count).map((seat, i) => `<div class="seat">
    <span class="seat-n">Seat ${i + 1}</span>
    <input data-seat="${i}" data-field="name" value="${esc(seat.name)}" aria-label="Seat ${i + 1} name">
    <select data-seat="${i}" data-field="who" aria-label="Seat ${i + 1} player">
      <option value="human" ${seat.kind === 'human' ? 'selected' : ''}>Human (pass and play)</option>
      ${STRATEGIES.map((st) => `<option value="ai:${esc(st.name)}" ${seat.kind === 'ai' && seat.strategy === st.name ? 'selected' : ''}>Computer: ${esc(st.name)}</option>`).join('')}
    </select></div>`).join('');
  return `<div class="panel narrow setup">
  <h1>Northeast Logging</h1>
  <p class="sub">Playtest version · 2 years, 8 seasons · rules from <code>docs/design-document.md</code>, numbers from <code>data/</code></p>
  <h2>Players</h2>
  <div class="row">${[2, 3, 4].map((n) => `<button class="${n === count ? 'on' : ''}" data-do="count" data-n="${n}">${n} players</button>`).join('')}</div>
  ${seatRows}
  <h2>Seed</h2>
  <p class="small">The seed decides every shuffle. Play the same seed again after changing a rule to compare.</p>
  <div class="row"><input id="seed" value="${esc(app.seed || (app.seed = randomSeed()))}" aria-label="Seed"><button data-do="reseed">New random seed</button></div>
  <h2>Rules</h2>
  <p class="small">${rulesChanged() ? '<b>You have changed some rule numbers</b> from <code>data/rules-config.json</code>.' : 'Using <code>data/rules-config.json</code> as it is.'}</p>
  <div class="row"><button data-do="settings">Rules settings</button></div>
  <div class="row big-row"><button class="primary" data-do="start">Start game</button>${saved ? '<button data-do="resume">Continue saved game</button>' : ''}</div>
</div>`;
}

// ---------------------------------------------------------------- settings screen

function settingsScreen() {
  const field = (path, value, base, note) => {
    const id = path.join('.');
    let input;
    if (typeof value === 'boolean') input = `<input type="checkbox" data-rule="${id}" ${value ? 'checked' : ''}>`;
    else if (typeof value === 'number') input = `<input type="number" step="any" data-rule="${id}" value="${value}">`;
    else if (path[path.length - 1] === 'discard') input = `<select data-rule="${id}">${['oldest', 'newest'].map((o) => `<option ${o === value ? 'selected' : ''}>${o}</option>`).join('')}</select>`;
    else if (path[0] === 'startingCrew') input = `<select data-rule="${id}">${app.D.data.machines.filter((m) => m.processes.includes(path[1])).map((m) => `<option value="${m.id}" ${m.id === value ? 'selected' : ''}>${esc(m.name)}</option>`).join('')}</select>`;
    else if (Array.isArray(value)) input = `<input data-rule="${id}" data-list="1" value="${value.join(', ')}">`;
    else input = `<input data-rule="${id}" value="${esc(value)}">`;
    const changed = JSON.stringify(value) !== JSON.stringify(base);
    return `<label class="field ${changed ? 'changed' : ''}"><span>${esc(path.slice(1).join(' › ') || path[0])}</span>${input}${changed ? `<small>file: ${esc(JSON.stringify(base))}</small>` : ''}</label>`;
  };
  const group = (key) => {
    const value = app.rules[key];
    const base = app.defaults[key];
    const note = app.defaults[`_${key}`] || '';
    let body;
    if (typeof value === 'object' && !Array.isArray(value)) {
      const walk = (obj, b, path) => Object.keys(obj).map((k) => (typeof obj[k] === 'object' && !Array.isArray(obj[k]) ? walk(obj[k], b[k], [...path, k]) : field([...path, k], obj[k], b[k]))).join('');
      body = walk(value, base, [key]);
    } else body = field([key], value, base);
    return `<fieldset><legend>${esc(key)}</legend><p class="small">${esc(note)}</p>${body}</fieldset>`;
  };
  return `<div class="panel settings">
  <h1>Rules settings</h1>
  <p class="small">These start as <code>data/rules-config.json</code>. Changes here are saved in this browser and used for the next game you start; they don't change the file. To make a change permanent for everyone (and the printed cards), download the file and replace <code>data/rules-config.json</code> in the repository.</p>
  <div class="row"><button class="primary" data-do="settings-done">Done</button><button data-do="settings-reset">Reset to the file</button><button data-do="settings-download">Download rules-config.json</button></div>
  ${app.error ? `<p class="error">${esc(app.error)}</p>` : ''}
  <div class="fields">${Object.keys(app.rules).filter((k) => !k.startsWith('_')).map(group).join('')}</div>
</div>`;
}

function readSettings() {
  for (const el of document.querySelectorAll('[data-rule]')) {
    const path = el.dataset.rule.split('.');
    let obj = app.rules;
    for (const k of path.slice(0, -1)) obj = obj[k];
    const last = path[path.length - 1];
    if (el.type === 'checkbox') obj[last] = el.checked;
    else if (el.type === 'number') obj[last] = Number(el.value);
    else if (el.dataset.list) obj[last] = el.value.split(',').map((x) => x.trim()).filter(Boolean).map((x) => (isNaN(x) ? x : Number(x)));
    else obj[last] = el.value;
  }
}

// ---------------------------------------------------------------- game screen

function phaseLabel(s) {
  if (s.over) return 'Game over';
  const p = s.pending;
  if (!p) return '';
  if (p.type === 'action' || p.type === 'scoutKeep') return 'Actions';
  if (p.type === 'referral') return 'Season setup';
  return `Production · month ${p.m + 1}`;
}

function gameScreen() {
  const { D, s } = app;
  const season = seasonOf(D, s.round);
  const pend = s.pending;
  const hs = humans(s);
  // Hand-off screen between human seats so nobody sees another seat's hidden cards.
  if (pend && s.players[pend.p].kind === 'human' && hs.length > 1 && app.viewer !== pend.p) {
    return `<div class="handoff"><div class="panel narrow"><h1>${esc(s.players[pend.p].name)}'s turn</h1>
      <p>Pass the device to ${esc(s.players[pend.p].name)}. Their scouted sales will show once they continue.</p>
      <button class="primary" data-do="reveal">I'm ${esc(s.players[pend.p].name)}, show my turn</button>
      <p class="small">Year ${yearOf(s.round)}, ${season.name} · ${phaseLabel(s)}</p></div></div>`;
  }
  if (hs.length === 1) app.viewer = hs[0];
  if (hs.length === 0) app.viewer = null;

  const track = Array.from({ length: s.rules.seasons }, (_, r) => `<span class="track-cell ${r === s.round ? 'on' : r < s.round ? 'past' : ''}" style="background:${seasonOf(D, r).color}" title="Year ${yearOf(r)} ${seasonOf(D, r).name}">${r === s.round && !s.over ? P.cube('#FFC83D') : ''}Y${yearOf(r)} ${seasonOf(D, r).name.slice(0, 3)}</span>`).join('');
  const top = `<header class="topbar">
    <div class="title">Northeast Logging <span class="small">seed <code>${esc(s.seed)}</code>${rulesChanged() ? ' · custom rules' : ''}</span></div>
    <div class="track">${track}</div>
    <div class="phase">${esc(phaseLabel(s))}</div>
    <div class="tools">
      <button data-do="undo" ${app.history.length ? '' : 'disabled'} title="Take back the last human move">Undo</button>
      <button data-do="toggle-log">${app.showLog ? 'Hide' : 'Show'} log</button>
      <button data-do="download-log">Download log</button>
      <button data-do="replay" title="Start again with the same seed and players">Replay seed</button>
      <button data-do="quit">New game</button>
    </div></header>`;
  const me = seatAtBottom();
  const others = s.players.map((_, i) => i).filter((i) => i !== me);
  return `${top}<div class="layout">
  <main class="table">
    <section class="opponents n${others.length}">${others.map((i) => playerMat(i, false)).join('')}</section>
    ${centralBoard()}
    <section class="mills">${s.mills.map((ms, mi) => C.millBoard(D, s, ms, mi)).join('')}</section>
    ${playerMat(me, true)}
  </main>
  <aside class="side">${s.over ? finalPanel() : decisionPanel()}${app.showLog ? logPanel() : ''}</aside>
</div>${app.zoom ? zoomModal() : ''}`;
}

// The company drawn big at the bottom of the table: the seat that is looking at the screen.
function seatAtBottom() {
  const { s } = app;
  if (app.viewer !== null && app.viewer !== undefined) return app.viewer;
  const hs = humans(s);
  return hs.length ? hs[0] : 0;
}

const isMyAction = (type) => {
  const p = app.s.pending;
  return p && p.type === type && app.s.players[p.p].kind === 'human' && app.viewer === p.p;
};

function centralBoard() {
  const { D, s } = app;
  const act = isMyAction('action');
  const pi = act ? s.pending.p : null;
  const market = s.market.map((id, index) => {
    let footer = '';
    if (act) {
      const why = canTakeSale(D, s, pi, id);
      footer = why ? `<div class="why">${esc(why)}</div>` : `<button class="buy" data-do="buySale" data-index="${index}">Buy ${money(saleCost(D.sale[id]))}</button>`;
    }
    return C.miniSale(D, id, { footer });
  }).join('');
  const opts = act ? machineOptions(D, s, pi) : [];
  const lot = s.lot.map((card, index) => {
    const mine = opts.filter((o) => o.source === 'lot' && o.index === index);
    return C.miniMachine(D, card, { s, footer: act ? mine.map((o) => machineButton(o, true)).join('') : '' });
  }).join('');

  const season = seasonOf(D, s.round);
  const deck = s.weatherDecks[season.id];
  const left = {};
  for (const wi of deck) left[D.data.weather[wi].title] = (left[D.data.weather[wi].title] || 0) + 1;
  const weather = [0, 1, 2].map((m) => C.miniWeather(D, s.weather[m], m)).join('');
  const events = [
    ...s.activeEvents.map((ei) => C.tile(D.data.marketEvents[ei].kind, D.data.marketEvents[ei].title, D.data.marketEvents[ei].text, `event:${ei}:${D.data.marketEvents[ei].kind === 'forecast' ? 'In effect this season' : 'Breaking news · this season'}`, `<div class="tile-tag">${D.data.marketEvents[ei].kind === 'forecast' ? 'now' : 'breaking'}</div>`)),
    ...(s.forecast !== null ? [C.tile('forecast next', D.data.marketEvents[s.forecast].title, D.data.marketEvents[s.forecast].text, `event:${s.forecast}:Forecast · next season`, '<div class="tile-tag">next season</div>')] : []),
  ].join('');
  const conditions = s.conditions.map((ci) => C.chip('condition', D.data.marketConditions[ci].title, `cond:${ci}`, '<span class="tile-tag">all game</span>')).join('');
  const awards = s.awards.map((ai) => {
    const a = D.data.awards[ai];
    const vals = s.players.map((p) => awardMeasure(D, a, p, s));
    const best = Math.max(...vals);
    const lead = s.players.map((p, i) => (vals[i] === best ? P.disc(P.PLAYER_COLORS[i]) : '')).join('');
    return C.chip('award', a.title, `award:${ai}`, `<span class="tile-tag">+${money(s.rules.awards.points)} ${lead}</span>`);
  }).join('');
  const dealer = s.rules.dealerOrder && s.rules.dealerOrder.enabled !== false ? ` · dealer orders +${money(s.rules.dealerOrder.premium)}` : '';
  return `<section class="central"><div class="crow">
  <div class="zone market"><h2>Timber market <span class="small">deck ${s.timberDeck.length}</span></h2><div class="minis">${market}</div></div>
  <div class="zone lot"><h2>Equipment lot <span class="small">deck ${s.equipDeck.length}${dealer}</span></h2><div class="minis">${lot || '<p class="small">Empty.</p>'}</div></div></div>
  <div class="crow">
  <div class="zone weather"><h2>${esc(season.name)} weather</h2><div class="minis">${weather}</div><div class="small deckleft">Still in deck: ${Object.entries(left).map(([t, k]) => `${k} ${esc(t)}`).join(', ') || 'none'}</div></div>
  <div class="zone events"><h2>Market events</h2><div class="tiles">${events || '<span class="small">None yet.</span>'}</div></div>
  <div class="zone conds"><h2>Conditions</h2><div class="chips-col">${conditions}</div></div>
  <div class="zone awards"><h2>Awards <span class="small">leader</span></h2><div class="chips-col">${awards}</div></div>
</div></section>`;
}

function machineButton(o, short = false) {
  const { D } = app;
  const where = o.slot ? ` as ${PROCESS_NAMES[o.slot].toLowerCase()}` : '';
  const extra = [o.replaces.length ? `sells ${o.replaces.join(', ')} for ${money(o.refund)}` : '', o.emptied.length ? `leaves ${o.emptied.join(' and ')} empty` : ''].filter(Boolean).join('; ');
  if (o.problem) return `<div class="why" title="${esc(o.problem)}">${short ? 'Doesn’t fit your crew' : esc(o.problem)}</div>`;
  const args = o.source === 'lot' ? `data-index="${o.index}"` : `data-id="${o.id}"`;
  const label = o.source === 'dealer' ? `Order ${esc(D.machine[o.id].name)}${where} · ${money(o.price)}` : `${short ? 'Buy' : 'Buy'}${where} ${money(o.price)}${o.source === 'supply' ? ` (${esc(D.machine[o.id].name)})` : ''}`;
  return `<button class="buy" data-do="buyMachine" data-source="${o.source}" ${args} data-slot="${o.slot || ''}" title="${esc(extra)}">${label}</button>${extra && !short ? `<div class="small">${esc(extra)}</div>` : ''}`;
}

// A company's mat: coins, notes, reputation track, crew slots, landing and timber sales.
function playerMat(pi, big) {
  const { D, s } = app;
  const p = s.players[pi];
  const color = P.PLAYER_COLORS[pi];
  const act = big && isMyAction('action') && s.pending.p === pi;
  const active = s.pending && s.pending.p === pi && !s.over;
  const first = turnOrder(s)[0] === pi;
  const R = s.rules.reputation;
  const rep = Array.from({ length: R.max - R.min + 1 }, (_, i) => i + R.min).map((v) => `<span class="rep">${v === p.rep ? P.disc(color) : v}</span>`).join('');
  const F = s.rules.equipmentFinancing;
  const purse = `<div class="purse">${P.cashPile(p.cash)}${P.notesPile('loan', p.loans, s.rules.loans.size)}${F ? P.notesPile('eq', p.eqNotes || 0, F.noteSize) : ''}</div>`;
  const seen = new Set();
  const crew = PROCESSES.map((proc) => {
    const mc = p.slots[proc];
    const label = `<div class="slot-name">${PROCESS_NAMES[proc]}</div>`;
    if (mc && seen.has(mc.uid)) return big ? `<div class="cslot same">${label}<div class="small">↖ same machine</div></div>` : '';
    if (mc) seen.add(mc.uid);
    if (!mc) return big ? `<div class="cslot">${label}<div class="empty-slot">empty</div></div>` : `<span class="crew-chip empty"><i>${PROCESS_NAMES[proc]}</i> empty</span>`;
    if (!big) return `<span class="crew-chip" data-zoom="machine:${mc.id}:${mc.side}" style="border-color:${D.machine[mc.id].ribbonColor}" title="${PROCESS_NAMES[proc]}: ${esc(D.machine[mc.id].name)}, ${D.machine[mc.id].rate} a month"><i>${PROCESS_NAMES[proc]}</i> ${esc(D.machine[mc.id].name)}${mc.id === 'proc' ? ' (fell + buck)' : ''}</span>`;
    return `<div class="cslot">${label}${C.miniMachine(D, mc, { s, footer: act ? `<button data-do="sellMachine" data-slot="${proc}">Sell ${money(machineResale(D, mc))}</button>` : '' })}</div>`;
  }).join('');
  const rateM = crewRate(D, p, 'M');
  const showHidden = app.viewer === pi;
  const sales = p.sales.map((sale) => {
    if (sale.hidden && !showHidden) return big ? C.miniBack(D, sale, s) : `<span class="sale-chip back" title="Scouted sale, hidden">Scouted · due ${C.seasonLabel(D, sale.deadline)}</span>`;
    if (!big) {
      const c = D.sale[sale.id];
      const v = Object.values(sale.logs).reduce((a, b) => a + b, 0);
      return `<span class="sale-chip ${sale.deadline <= s.round ? 'due-now' : ''}" data-zoom="owned:${pi}:${sale.uid}" style="border-left-color:${D.data.saleTypes[c.type].color}">${esc(c.name)} · ${v} loads · due ${C.seasonLabel(D, sale.deadline)}</span>`;
    }
    const footer = act ? `<button data-do="extend" data-uid="${sale.uid}">Extend +${s.rules.contracts.extensionSeasons} · ${money(s.rules.contracts.extensionFee)}</button>` : '';
    return C.miniSale(D, sale.id, { owned: sale, s, footer, zoom: `owned:${pi}:${sale.uid}` });
  }).join('') || '<span class="small">No timber sales.</span>';
  const landing = Object.values(p.landing).some(Boolean) ? P.woodPieces(D, p.landing, { max: big ? 12 : 8 }) : '<span class="small">empty</span>';
  const who = `${p.kind === 'human' ? 'Human' : esc(p.strategy)}`;
  const acts = s.pending && s.pending.type === 'action' && !s.over ? `<span class="pips" title="${p.actionsLeft} action${p.actionsLeft === 1 ? '' : 's'} left">${Array.from({ length: s.rules.actionsPerSeason }, (_, i) => `<i class="${i < p.actionsLeft ? 'on' : ''}"></i>`).join('')}</span>` : '';
  return `<div class="mat ${big ? 'mine' : 'theirs'} ${active ? 'active' : ''}" style="--pc:${color}">
  <div class="mat-head">${P.disc(color)}<h3>${esc(p.name)}</h3><span class="small">${who}</span>${first ? P.chainsaw() : ''}${acts}
    <span class="mat-rate" title="Crew output per month: low / medium / high density">${crewRate(D, p, 'L')} / <b>${rateM}</b> / ${crewRate(D, p, 'H')} loads/mo</span></div>
  <div class="mat-body">
    <div class="mat-left">
      <div class="purse-row">${purse}<div class="reptrack" title="Reputation ${p.rep}"><span class="small">Rep</span>${rep}</div>${big ? '' : `<div class="landing"><span class="small">Landing</span>${landing}</div>`}</div>
      ${big ? `<div class="landing"><span class="small">Landing</span>${landing}</div>` : ''}
      ${big ? `<div class="small stats">Cut ${p.stats.harvested} · delivered ${p.stats.delivered} · maple+walnut ${p.stats.specialty} · finished ${p.stats.finished} · resale ${money(totalResale(D, p))}</div>` : ''}
    </div>
    <div class="crew">${crew}</div>
    <div class="sales ${big ? 'minis' : ''}">${sales}</div>
  </div>
</div>`;
}


// Click a card to see it full size.
function zoomModal() {
  const { D, s } = app;
  const [kind, a, b, ...rest] = app.zoom.split(':');
  let html = '';
  if (kind === 'sale') html = C.saleCard(D, a);
  else if (kind === 'owned') {
    const sale = s.players[Number(a)].sales.find((x) => x.uid === Number(b));
    html = sale ? C.saleCard(D, sale.id, { owned: sale, s }) : '';
  } else if (kind === 'machine') html = C.machineCard(D, { id: a, side: b }, { s });
  else if (kind === 'weather') html = C.weatherCard(D, Number(a), Number(b));
  else if (kind === 'event') html = C.eventCard(D, Number(a), [b, ...rest].join(':'));
  else if (kind === 'cond') html = C.conditionCard(D, Number(a));
  else if (kind === 'award') html = C.awardCard(D, s, Number(a));
  else if (kind === 'mill') {
    const ms = s.mills[Number(a)];
    const m = millCard(D, ms);
    const rows = Object.keys(m.prices).map((sp) => `<tr><td><i class="dot" style="background:${D.data.species[sp].color}"></i> ${esc(D.data.species[sp].name)}</td><td>${money(m.prices[sp])} printed</td><td><b>${money(millPriceOf(ms, sp))}</b> now</td></tr>`).join('');
    html = `<div class="mill-zoom">${C.millBoard(D, s, ms, a)}<table>${rows}</table><p class="small">${m.kind === 'softwood' ? 'Each slot holds 1 bundle or 5 sticks.' : 'Each slot holds 1 log.'} ${ms.used} loads delivered this season${ms.covered ? `; ${s.rules.millYard.slotsCovered} slots covered by quota` : ''}.</p></div>`;
  }
  return `<div class="zoom" data-do="unzoom"><div class="zoom-card">${html}<p class="small">Click anywhere to close.</p></div></div>`;
}

// ---------------------------------------------------------------- decisions

function decisionPanel() {
  const { D, s } = app;
  const pend = s.pending;
  if (!pend) return '<div class="panel decision">Working…</div>';
  const p = s.players[pend.p];
  const err = app.error ? `<p class="error">${esc(app.error)}</p>` : '';
  const head = (t) => `<h2>${esc(p.name)}: ${t}</h2>`;
  if (p.kind !== 'human') return '<div class="panel decision">Computer players are moving…</div>';
  const R = s.rules;
  switch (pend.type) {
    case 'action':
      return `<div class="panel decision">${head(`action ${pend.n} of ${R.actionsPerSeason}`)}${err}
      <p class="small">Buy a timber sale or a machine with the buttons on the cards, sell a machine from your crew, or:</p>
      <div class="row"><button data-do="scout">Scout (draw ${R.scouting.draw}, keep ${R.scouting.keepAtLeast}+)</button><button data-do="pass">Pass</button></div>
      ${dealerSection(pend.p)}
      <h3>Free actions</h3>
      <div class="row"><button data-do="loan">Take a loan (+${money(R.loans.size)})</button><button data-do="repay" ${p.loans && p.cash >= R.loans.size ? '' : 'disabled'}>Repay a loan (−${money(R.loans.size)})</button>${R.equipmentFinancing ? `<button data-do="repayEq" ${p.eqNotes && p.cash >= R.equipmentFinancing.noteSize ? '' : 'disabled'}>Repay an equipment note (−${money(R.equipmentFinancing.noteSize)})</button>` : ''}</div>
      <p class="small">Extend a contract with the button on your sale. Short of cash? ${R.equipmentFinancing ? `A machine you can't pay for is financed: ${Math.round(R.equipmentFinancing.downPayment * 100)}% down, the rest in ${money(R.equipmentFinancing.noteSize)} equipment notes (${money(R.equipmentFinancing.interestPerSeason)} interest each per season). ` : ''}Other payments take loan notes (${money(R.loans.interestPerSeason)} interest each per season) automatically.</p></div>`;
    case 'scoutKeep': {
      const cards = pend.cards.map((id, k) => {
        const why = canTakeSale(D, s, pend.p, id);
        const on = app.scoutPick.includes(k);
        return C.saleCard(D, id, { selected: on, footer: why ? `<div class="why">${esc(why)}</div>` : `<button data-do="scout-pick" data-k="${k}">${on ? 'Kept ✓' : `Keep for ${money(saleCost(D.sale[id]))}`}</button>` });
      }).join('');
      return `<div class="panel decision">${head('scouting')}${err}<p class="small">Keep at least ${R.scouting.keepAtLeast}. Kept sales stay hidden from the other players. Each costs its stumpage plus bond.</p>
      <div class="cards">${cards}</div><div class="row"><button class="primary" data-do="scout-keep">Keep ${app.scoutPick.length}</button></div></div>`;
    }
    case 'referral':
      return `<div class="panel decision">${head('Landowner Referral')}${err}<p class="small">You may buy this sale now at its printed stumpage plus bond.</p>
      <div class="cards">${C.saleCard(D, pend.sale)}</div>
      <div class="row"><button class="primary" data-do="referral" data-buy="1" ${canTakeSale(D, s, pend.p, pend.sale) ? 'disabled' : ''}>Buy for ${money(saleCost(D.sale[pend.sale]))}</button><button data-do="referral" data-buy="0">No thanks</button></div></div>`;
    case 'work': {
      const w = D.data.weather[s.weather[pend.m]];
      const rows = pend.options.map((o) => {
        const sale = p.sales.find((x) => x.uid === o.uid);
        const name = D.sale[sale.id].name;
        const text = o.status === 'work' ? `Work ${esc(name)}: ${o.loads} loads` : `Work shut-down ground on ${esc(name)}: ${o.loads} loads, −${o.repLoss} reputation`;
        return `<button class="${o.status === 'work' ? 'primary' : 'warn'}" data-do="work" data-uid="${o.uid}">${text}</button>`;
      }).join('');
      return `<div class="panel decision">${head(`month ${pend.m + 1}, ${w ? esc(w.title) : ''}`)}${err}
      <p class="small">Your crew works one sale this month. Fuel: ${money(fuelOf(pend.p))}.</p><div class="col">${rows}<button data-do="work" data-uid="">Stay idle</button></div></div>`;
    }
    case 'deliver': {
      if (!app.deliverPlan) app.deliverPlan = Object.fromEntries(bestDelivery(D, s, pend.p).map((x) => [`${x.mill}:${x.sp}`, x.loads]));
      let total = 0;
      const rows = pend.options.map((o) => {
        const key = `${o.mill}:${o.sp}`;
        const k = app.deliverPlan[key] || 0;
        total += k * o.price + (o.sp === 'sw' ? Math.floor(k / 5) * o.bundleBonus : 0);
        return `<tr><td>${esc(millCard(D, s.mills[o.mill]).name)}</td><td>${esc(D.data.species[o.sp].name)}</td><td>${money(o.price)}</td><td>${o.max}</td>
          <td><input type="number" min="0" max="${o.max}" value="${k}" data-plan="${key}" aria-label="Loads"></td></tr>`;
      }).join('');
      const landing = Object.entries(p.landing).filter(([, k]) => k).map(([sp, k]) => `${k} ${D.data.species[sp].name.toLowerCase()}`).join(', ');
      return `<div class="panel decision">${head(`deliveries, month ${pend.m + 1}`)}${err}
      <p class="small">At your landing: ${landing}. Wood you don't deliver stays decked for later.</p>
      <table class="deliver"><tr><th>Mill</th><th>Wood</th><th>Price</th><th>Up to</th><th>Loads</th></tr>${rows}</table>
      <p>Total: <b>${money(total)}</b></p>
      <div class="row"><button class="primary" data-do="deliver">Deliver</button><button data-do="deliver-best">Best prices</button><button data-do="deliver-none">Hold everything</button></div></div>`;
    }
    default:
      return '';
  }
}

// Dealer orders: any machine still in the equipment deck, at its price plus the premium.
function dealerSection(pi) {
  const { D, s } = app;
  if (!s.rules.dealerOrder || s.rules.dealerOrder.enabled === false) return '';
  const opts = machineOptions(D, s, pi).filter((o) => o.source === 'dealer');
  if (!opts.length) return '';
  const open = app.showDealer;
  const counts = {};
  for (const c of s.equipDeck) counts[c.id] = (counts[c.id] || 0) + 1;
  const rows = opts.filter((o) => !o.problem).map((o) => `<div class="dealer-row"><span class="dealer-name" data-zoom="machine:${o.id}:${o.side}">${esc(D.machine[o.id].name)} <small>(${o.side}, ${counts[o.id]} in deck, ${D.machine[o.id].rate}/mo)</small></span>${machineButton(o, true)}</div>`).join('');
  const blocked = opts.filter((o) => o.problem).map((o) => D.machine[o.id].name);
  return `<h3>Dealer order <span class="small">any machine left in the deck, +${money(s.rules.dealerOrder.premium)}</span></h3>
  <div class="row"><button data-do="toggle-dealer">${open ? 'Hide' : 'Show'} the dealer's list (${Object.keys(counts).length} machines)</button></div>
  ${open ? `<div class="dealer">${rows}${blocked.length ? `<p class="small">Don't fit your crew now: ${esc([...new Set(blocked)].join(', '))}.</p>` : ''}</div>` : ''}`;
}

// Fuel this player pays for a working month (same formula the engine charges).
const fuelOf = (pi) => fuelCost(app.D, app.s, app.s.players[pi]);

function finalPanel() {
  const { D, s } = app;
  const rows = [...s.final].map((f, i) => ({ ...f, i })).sort((a, b) => b.total - a.total);
  const best = rows[0].total;
  return `<div class="panel decision final"><h2>Final scores</h2>
  <table class="scores"><tr><th>Company</th><th>Cash</th><th>Machine resale</th><th>Debt</th><th>Awards</th><th>Total</th></tr>
  ${rows.map((f) => `<tr class="${f.total === best ? 'winner' : ''}"><td>${esc(f.name)}${f.total === best ? ' 🏆' : ''}<br><small>${s.players[f.i].kind === 'ai' ? esc(s.players[f.i].strategy) : 'Human'}</small></td><td>${money(f.cash)}</td><td>${money(f.resale)}</td><td>${money(-f.loanDebt)}</td><td>${money(f.awardPoints)}<br><small>${esc(f.awards.join(', ') || '–')}</small></td><td><b>${money(f.total)}</b></td></tr>`).join('')}
  </table>
  <p class="small">Score = cash + machine resale − ${money(s.rules.loans.size)} per loan note${s.rules.equipmentFinancing ? ` − ${money(s.rules.equipmentFinancing.noteSize)} per equipment note` : ''} + ${money(s.rules.awards.points)} per award (ties: each tied player scores it).</p>
  <div class="row"><button class="primary" data-do="replay">Replay same seed</button><button data-do="quit">New game</button><button data-do="download-log">Download log</button></div></div>`;
}

function logPanel() {
  const { s } = app;
  const items = s.log.map((l) => `<li class="lk-${l.kind}">${esc(l.text)}</li>`).join('');
  return `<div class="panel log"><h2>Game log</h2><ol class="log-list">${items}</ol></div>`;
}

// ---------------------------------------------------------------- playing

function startGame(seats, seed) {
  const { D } = app;
  app.history = [];
  app.viewer = null;
  app.error = '';
  app.deliverPlan = null;
  app.scoutPick = [];
  app.lastSeats = seats;
  app.s = newGame(D, app.rules, seats, seed);
  app.screen = 'game';
  runComputers();
}

// Let computer players move until a human must decide.
function runComputers() {
  let s = app.s;
  let guard = 0;
  while (s.pending && s.players[s.pending.p].kind === 'ai' && guard++ < 5000) s = aiStep(app.D, s);
  app.s = s;
  save();
  render();
}

function humanMove(move) {
  try {
    const next = applyMove(app.D, app.s, move);
    app.history.push(app.s);
    if (app.history.length > 300) app.history.shift();
    app.s = next;
    app.error = '';
    app.deliverPlan = null;
    if (!next.pending || next.pending.type !== 'scoutKeep') app.scoutPick = [];
    runComputers();
  } catch (e) {
    app.error = e.message;
    render();
  }
}

function save() {
  try {
    localStorage.setItem(SAVE_KEY, JSON.stringify({ s: app.s, seats: app.lastSeats }));
  } catch (e) { /* storage full or blocked: the game still works, it just isn't saved */ }
}

function download(name, text, type = 'text/plain') {
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([text], { type }));
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}

// ---------------------------------------------------------------- clicks

const ACTIONS = {
  count: (el) => { app.count = Number(el.dataset.n); },
  reseed: () => { app.seed = randomSeed(); },
  settings: () => { app.screen = 'settings'; app.error = ''; },
  'settings-done': () => {
    readSettings();
    localStorage.setItem(RULES_KEY, JSON.stringify(app.rules));
    app.screen = 'setup';
  },
  'settings-reset': () => { app.rules = structuredClone(app.defaults); localStorage.removeItem(RULES_KEY); },
  'settings-download': () => { readSettings(); download('rules-config.json', `${JSON.stringify(app.rules, null, 2)}\n`, 'application/json'); },
  start: () => {
    const seats = app.seats.slice(0, app.count).map((x) => ({ ...x }));
    localStorage.setItem(SEATS_KEY, JSON.stringify(app.seats));
    app.seed = document.getElementById('seed').value.trim() || randomSeed();
    startGame(seats, app.seed);
    return 'rendered';
  },
  resume: () => {
    const saved = JSON.parse(localStorage.getItem(SAVE_KEY));
    app.s = saved.s;
    app.lastSeats = saved.seats;
    app.history = [];
    app.viewer = null;
    app.screen = 'game';
  },
  reveal: () => { app.viewer = app.s.pending.p; },
  undo: () => {
    if (!app.history.length) return;
    app.s = app.history.pop();
    app.error = '';
    app.deliverPlan = null;
    app.scoutPick = [];
    app.viewer = app.s.pending ? app.s.pending.p : null;
    save();
  },
  'toggle-log': () => { app.showLog = !app.showLog; },
  'toggle-dealer': () => { app.showDealer = !app.showDealer; },
  unzoom: () => { app.zoom = null; },
  repayEq: () => humanMove({ kind: 'repayEq' }),
  'download-log': () => {
    const { D, s } = app;
    const text = [`Northeast Logging · seed ${s.seed}`, ...s.log.map((l) => (l.kind === 'season' ? `\n== ${l.text} ==` : `${seasonLabelOf(l.round)}  ${l.text}`))].join('\n');
    download(`logging-game-${s.seed}.txt`, text);
  },
  replay: () => {
    if (!confirm('Start this seed again from the beginning, with the current rules settings?')) return;
    startGame(app.lastSeats || app.s.players.map((p) => ({ name: p.name, kind: p.kind, strategy: p.strategy })), app.s.seed);
    return 'rendered';
  },
  quit: () => {
    if (!app.s.over && !confirm('Leave this game? It stays saved: "Continue saved game" brings it back.')) return;
    app.screen = 'setup';
    app.seed = randomSeed();
  },
  buySale: (el) => humanMove({ kind: 'buySale', index: Number(el.dataset.index) }),
  buyMachine: (el) => humanMove({ kind: 'buyMachine', source: el.dataset.source, index: el.dataset.index !== undefined ? Number(el.dataset.index) : null, id: el.dataset.id, slot: el.dataset.slot || null }),
  sellMachine: (el) => humanMove({ kind: 'sellMachine', slot: el.dataset.slot }),
  extend: (el) => humanMove({ kind: 'extend', uid: Number(el.dataset.uid) }),
  scout: () => humanMove({ kind: 'scout' }),
  pass: () => humanMove({ kind: 'pass' }),
  loan: () => humanMove({ kind: 'loan' }),
  repay: () => humanMove({ kind: 'repay' }),
  'scout-pick': (el) => {
    const k = Number(el.dataset.k);
    app.scoutPick = app.scoutPick.includes(k) ? app.scoutPick.filter((x) => x !== k) : [...app.scoutPick, k];
  },
  'scout-keep': () => humanMove({ kind: 'keep', indices: app.scoutPick }),
  referral: (el) => humanMove({ kind: 'referral', buy: el.dataset.buy === '1' }),
  work: (el) => humanMove({ kind: 'work', uid: el.dataset.uid ? Number(el.dataset.uid) : null }),
  deliver: () => humanMove({ kind: 'deliver', plan: Object.entries(app.deliverPlan || {}).map(([key, loads]) => ({ mill: Number(key.split(':')[0]), sp: key.split(':')[1], loads })) }),
  'deliver-best': () => { app.deliverPlan = null; },
  'deliver-none': () => humanMove({ kind: 'deliver', plan: [] }),
};

const seasonLabelOf = (round) => C.seasonLabel(app.D, round);

document.addEventListener('click', (ev) => {
  const el = ev.target.closest('[data-do]');
  if (!el) {
    const z = ev.target.closest('[data-zoom]');
    if (z && app.screen === 'game') {
      app.zoom = z.dataset.zoom;
      render();
    }
    return;
  }
  if (el.disabled) return;
  const result = ACTIONS[el.dataset.do](el);
  if (result !== 'rendered' && !['buySale', 'buyMachine', 'sellMachine', 'extend', 'scout', 'pass', 'loan', 'repay', 'scout-keep', 'referral', 'work', 'deliver', 'deliver-none', 'repayEq'].includes(el.dataset.do)) render();
});

document.addEventListener('keydown', (ev) => {
  if (ev.key === 'Escape' && app.zoom) {
    app.zoom = null;
    render();
  }
});

document.addEventListener('change', (ev) => {
  const el = ev.target;
  if (el.dataset.seat !== undefined) {
    const seat = app.seats[Number(el.dataset.seat)];
    if (el.dataset.field === 'name') seat.name = el.value;
    else if (el.value === 'human') seat.kind = 'human';
    else { seat.kind = 'ai'; seat.strategy = el.value.slice(3); }
  }
  if (el.dataset.plan) {
    app.deliverPlan[el.dataset.plan] = Math.max(0, Math.min(Number(el.max), Math.floor(Number(el.value) || 0)));
    render();
  }
});

let artTimer = null;
C.onArtFound(() => {
  clearTimeout(artTimer);
  artTimer = setTimeout(() => { if (app.screen === 'game' && !document.activeElement.matches('input')) render(); }, 150);
});

load();
