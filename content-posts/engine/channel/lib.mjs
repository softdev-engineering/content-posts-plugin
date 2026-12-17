import { readFileSync, readdirSync, existsSync, mkdirSync, appendFileSync, writeFileSync } from 'node:fs';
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

// Estados cuyo hilo sigue abierto. plan_draft = un plan de calendario en discusión (state/plan-<inicio>-<fin>.json).
export const LISTENING = new Set(['awaiting_choice', 'chosen', 'awaiting_recording', 'producing', 'awaiting_approval', 'approved', 'scheduled', 'plan_draft']);

export function loadStates() {
  const dir = join(HOME, 'state');
  if (!existsSync(dir)) return [];
  return readdirSync(dir).filter((f) => f.endsWith('.json')).flatMap((f) => {
    try { return [{ name: f.replace(/\.json$/, ''), ...JSON.parse(readFileSync(join(dir, f), 'utf8')) }]; } catch { return []; }
  });
}

export const openThreads = () => new Set(loadStates().filter((s) => s.thread_ts && LISTENING.has(s.status)).map((s) => String(s.thread_ts)));

// Mensajes sueltos: los de personas que no son del hilo de una pieza o un plan abiertos. El cursor guarda
// hasta dónde se atendieron; la primera vez arranca en "ahora" para no contestar el historial del canal.
const CURSOR = () => join(stateDir(), 'inbox-cursor');

export async function inboxCursor(ch) {
  if (!existsSync(CURSOR())) writeFileSync(CURSOR(), String(await ch.now()));
  return readFileSync(CURSOR(), 'utf8').trim();
}

export function ackInbox(ts) {
  writeFileSync(CURSOR(), String(ts));
}

export async function looseMessages(ch, config) {
  if (!ch.recent || config.channel?.loose_messages === false) return [];
  const since = await inboxCursor(ch);
  const open = openThreads();
  return (await ch.recent({ since })).filter((m) => !m.machine && !open.has(String(m.thread)));
}
