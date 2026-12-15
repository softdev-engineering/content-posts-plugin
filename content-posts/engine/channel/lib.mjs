import { readFileSync, existsSync, mkdirSync, appendFileSync, writeFileSync } from 'node:fs';
import { join, dirname } from 'node:path';

export const HOME = process.env.CONTENT_HOME || join(process.cwd(), '.content');

export function loadConfig() {
  const p = join(HOME, 'config.json');
  if (!existsSync(p)) { console.error(`Falta ${p}: corre la skill content-setup (o define CONTENT_HOME).`); process.exit(2); }
  return JSON.parse(readFileSync(p, 'utf8'));
}

export function loadEnv() {
  const p = join(HOME, '.env');
  if (!existsSync(p)) return {};
  return Object.fromEntries(readFileSync(p, 'utf8').split('\n')
    .filter((l) => /^[A-Z_]+=/.test(l)).map((l) => [l.slice(0, l.indexOf('=')), l.slice(l.indexOf('=') + 1).trim()]));
}

export function channelType(config) {
  return config.channel?.type || (config.slack?.channel ? 'slack' : 'local');
}

export function parseArgs(argv) {
  const args = {};
  for (let i = 0; i < argv.length; i++) {
    if (!argv[i].startsWith('--')) continue;
    const next = argv[i + 1];
    if (next === undefined || next.startsWith('--')) args[argv[i].slice(2)] = '1';
    else { args[argv[i].slice(2)] = next; i++; }
  }
  return args;
}

export function textArg(args) {
  const text = args['text-file'] ? readFileSync(args['text-file'], 'utf8') : args.text;
  if (!text) throw new Error('falta --text o --text-file');
  return text;
}

export function stateDir(...parts) {
  const d = join(HOME, 'state', ...parts);
  mkdirSync(d, { recursive: true });
  return d;
}

export function appendJsonl(path, obj) {
  mkdirSync(dirname(path), { recursive: true });
  appendFileSync(path, JSON.stringify(obj) + '\n');
}

export function readJsonl(path) {
  if (!existsSync(path)) return [];
  return readFileSync(path, 'utf8').split('\n').filter(Boolean).map((l) => JSON.parse(l));
}

export function readJson(path, fallback) {
  return existsSync(path) ? JSON.parse(readFileSync(path, 'utf8')) : fallback;
}

export function writeJson(path, obj) {
  mkdirSync(dirname(path), { recursive: true });
  writeFileSync(path, JSON.stringify(obj, null, 1));
}

export const LISTENING = new Set(['awaiting_choice', 'chosen', 'awaiting_recording', 'producing', 'awaiting_approval', 'approved']);
