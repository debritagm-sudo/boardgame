// Shared by the tests: loads data/ the same way the browser game does.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { prepare } from '../web/js/engine.js';

export const ROOT = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
export const DATA = JSON.parse(fs.readFileSync(path.join(ROOT, 'data', 'game-data.json'), 'utf8'));
export const RULES = JSON.parse(fs.readFileSync(path.join(ROOT, 'data', 'rules-config.json'), 'utf8'));
export const D = prepare(DATA);
