// Seeded random numbers, so the same seed always deals the same game.
// The generator's whole state is one number kept in the game state (state.rng),
// which also makes undo and saved games repeat exactly.

export function hashSeed(text) {
  let h = 1779033703 ^ text.length;
  for (let i = 0; i < text.length; i++) {
    h = Math.imul(h ^ text.charCodeAt(i), 3432918353);
    h = (h << 13) | (h >>> 19);
  }
  h = Math.imul(h ^ (h >>> 16), 2246822507);
  h = Math.imul(h ^ (h >>> 13), 3266489909);
  return (h ^ (h >>> 16)) >>> 0;
}

// A number from 0 (included) to 1 (excluded). Advances s.rng.
export function rand(s) {
  let t = (s.rng = (s.rng + 0x6d2b79f5) >>> 0);
  t = Math.imul(t ^ (t >>> 15), t | 1);
  t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
}

export function randInt(s, n) {
  return Math.floor(rand(s) * n);
}

export function shuffle(s, list) {
  for (let i = list.length - 1; i > 0; i--) {
    const j = randInt(s, i + 1);
    [list[i], list[j]] = [list[j], list[i]];
  }
  return list;
}
