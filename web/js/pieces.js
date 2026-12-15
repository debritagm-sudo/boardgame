// The wooden pieces, coins and paper notes, drawn as small pictures (SVG), so the screen looks like the table.
//   logs      hardwood: a round log in its species color, 1 load each
//   softwood  a square stick (1 load) and a bundle (5 loads, five sticks strapped together)
//   coins     gold $10k coins and silver $1k coins
//   notes     operating loan notes and equipment notes
//   markers   reputation disc, mill yard cube, season marker, first-player chainsaw

import { BUNDLE } from './engine.js';

const INK = '#3B2A1E';
const svg = (w, h, body, cls = '', title = '') => `<svg class="pc ${cls}" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" aria-hidden="${title ? 'false' : 'true'}">${title ? `<title>${title}</title>` : ''}${body}</svg>`;

// A hardwood log seen from the end (the pieces are round cylinders standing on the table): bark ring and growth rings.
export function logPiece(color, title = '') {
  return svg(13, 13, `<circle cx="6.5" cy="6.5" r="5.6" fill="${color}" stroke="${INK}" stroke-width="1.3"/><circle cx="6.5" cy="6.5" r="3.3" fill="none" stroke="rgba(255,240,210,.75)" stroke-width="1"/><circle cx="6.5" cy="6.5" r="1.1" fill="rgba(255,240,210,.85)"/>`, 'log', title);
}

export function stickPiece(title = '') {
  return svg(9, 13, `<rect x="1" y="1" width="7" height="11" rx="1" fill="#3FA34D" stroke="${INK}" stroke-width="1.3"/><path d="M4.5,2.5 V10.5" stroke="#C8B27A" stroke-width=".9"/>`, 'stick', title);
}

export function bundlePiece(title = '') {
  return svg(26, 14, `<rect x="1" y="2" width="24" height="10" fill="#3FA34D" stroke="${INK}" stroke-width="1.3"/><path d="M5.8,2 V12 M10.6,2 V12 M15.4,2 V12 M20.2,2 V12" stroke="#C8B27A" stroke-width="1"/><rect x="10.5" y="1" width="5" height="12" fill="#E0712B" stroke="${INK}" stroke-width="1"/>`, 'bundle', title);
}

// Wood as pieces: hardwood logs one by one, softwood as bundles and sticks. Long rows end in "+n".
export function woodPieces(D, logs, { max = 14 } = {}) {
  const out = [];
  for (const sp of ['wal', 'map', 'oak']) {
    const k = logs[sp] || 0;
    if (!k) continue;
    const name = D.data.species[sp].name;
    const shown = Math.min(k, max);
    out.push(`<span class="wood" title="${k} ${name}">${logPiece(D.data.species[sp].color).repeat(shown)}${k > shown ? `<b class="more">+${k - shown}</b>` : ''}<b class="wn">${k}</b></span>`);
  }
  const sw = logs.sw || 0;
  if (sw) {
    const b = Math.floor(sw / BUNDLE);
    const st = sw % BUNDLE;
    const shownB = Math.min(b, Math.ceil(max / 2));
    out.push(`<span class="wood" title="${sw} softwood: ${b} bundle${b === 1 ? '' : 's'} and ${st} stick${st === 1 ? '' : 's'}">${bundlePiece().repeat(shownB)}${b > shownB ? `<b class="more">+${b - shownB}</b>` : ''}${stickPiece().repeat(st)}<b class="wn">${sw}</b></span>`);
  }
  return out.join('');
}

export function coin(value) {
  const gold = value >= 10;
  return svg(gold ? 20 : 15, gold ? 20 : 15, `<circle cx="${gold ? 10 : 7.5}" cy="${gold ? 10 : 7.5}" r="${gold ? 9 : 6.5}" fill="${gold ? '#F2C14E' : '#D9D4C7'}" stroke="${INK}" stroke-width="1.3"/>
<circle cx="${gold ? 10 : 7.5}" cy="${gold ? 10 : 7.5}" r="${gold ? 6.3 : 4.4}" fill="none" stroke="${gold ? '#B8862B' : '#9C9585'}" stroke-width=".9"/>
<text x="${gold ? 10 : 7.5}" y="${gold ? 13.3 : 10.2}" text-anchor="middle" font-size="${gold ? 8.5 : 7}" font-weight="800" fill="${INK}" font-family="Alegreya Sans, sans-serif">${gold ? 10 : 1}</text>`, gold ? 'coin gold' : 'coin');
}

// Cash as coins: stacks of $10k coins and a row of $1k coins.
export function cashPile(n) {
  const tens = Math.floor(n / 10);
  const ones = n % 10;
  const shown = Math.min(tens, 12);
  const stacks = [];
  for (let i = 0; i < shown; i += 4) stacks.push(`<span class="stack">${coin(10).repeat(Math.min(4, shown - i))}</span>`);
  return `<span class="cash" title="$${n}k cash: ${tens} × $10k coins, ${ones} × $1k coins">${stacks.join('')}${tens > shown ? `<b class="more">+${tens - shown}</b>` : ''}<span class="ones">${coin(1).repeat(ones)}</span><b class="cash-n">$${n}k</b></span>`;
}

export function notePiece(kind, value) {
  const loan = kind === 'loan';
  const color = loan ? '#B3261E' : '#2E5F6B';
  return svg(30, 19, `<rect x="1" y="1" width="28" height="17" rx="2" fill="${loan ? '#FBE9E2' : '#E2EEF0'}" stroke="${INK}" stroke-width="1.2"/>
<rect x="3" y="3" width="24" height="13" rx="1" fill="none" stroke="${color}" stroke-width="1" stroke-dasharray="2 1.2"/>
<text x="15" y="10" text-anchor="middle" font-size="5.6" font-weight="800" fill="${color}" font-family="Alegreya Sans, sans-serif">${loan ? 'LOAN' : 'EQUIP'}</text>
<text x="15" y="15.2" text-anchor="middle" font-size="5.6" font-weight="800" fill="${INK}" font-family="Alegreya Sans, sans-serif">$${value}k</text>`, `note ${kind}`);
}

export function notesPile(kind, count, value) {
  if (!count) return '';
  const shown = Math.min(count, 4);
  const name = kind === 'loan' ? 'loan note' : 'equipment note';
  return `<span class="notes" title="${count} ${name}${count === 1 ? '' : 's'} ($${count * value}k owed)">${notePiece(kind, value).repeat(shown)}${count > shown ? `<b class="more">+${count - shown}</b>` : ''}<b class="wn">${count}</b></span>`;
}

export function disc(color, label = '') {
  return svg(18, 18, `<circle cx="9" cy="10" r="7" fill="rgba(0,0,0,.25)"/><circle cx="9" cy="8.5" r="7" fill="${color}" stroke="${INK}" stroke-width="1.4"/>${label ? `<text x="9" y="11.5" text-anchor="middle" font-size="8" font-weight="800" fill="#fff" font-family="Alegreya Sans, sans-serif">${label}</text>` : ''}`, 'disc');
}

export function cube(color = '#3B2A1E') {
  return svg(14, 14, `<path d="M2,4.5 L7,2 L12,4.5 L12,10 L7,12.5 L2,10 Z" fill="${color}" stroke="${INK}" stroke-width="1"/><path d="M2,4.5 L7,7 L12,4.5 M7,7 V12.5" stroke="rgba(255,255,255,.35)" stroke-width="1" fill="none"/>`, 'cube');
}

// The first-player marker is a chainsaw.
export function chainsaw(title = 'First player') {
  return svg(30, 16, `<rect x="11" y="4" width="18" height="6" rx="3" fill="#C8CCD0" stroke="${INK}" stroke-width="1.2"/><path d="M12,4 h16 M12,10 h16" stroke="${INK}" stroke-width=".8" stroke-dasharray="1.5 1.5"/>
<rect x="1" y="2" width="12" height="11" rx="2" fill="#E0712B" stroke="${INK}" stroke-width="1.2"/><path d="M3,13 q4,3 8,0" stroke="${INK}" stroke-width="1.3" fill="none"/>`, 'saw', title);
}

// Player colors: the wooden discs and the mat edges.
export const PLAYER_COLORS = ['#C0392B', '#2266AA', '#D79B00', '#6B3FA0'];
