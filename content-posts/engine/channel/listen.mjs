#!/usr/bin/env node
// Oyente en vivo: cuando alguien responde en el hilo de una pieza que espera algo, despierta al vigía.
// Slack (Socket Mode, SLACK_APP_TOKEN) o Telegram (long polling). En el canal local no hace falta: respondes en el chat.
// Lo corre schedule.sh al iniciar el equipo. Comando del vigía: config.json → agent.watch_command.
import { readdirSync, readFileSync, existsSync } from 'node:fs';
import { spawn } from 'node:child_process';
import { join } from 'node:path';
import { HOME, LISTENING } from './lib.mjs';
import { openChannel } from './channel.mjs';

const DEBOUNCE_MS = 20_000;
const log = (...a) => console.log(new Date().toISOString(), ...a);
const { type, config, ch } = openChannel();
if (!ch.listen) { log(`el canal ${type} no necesita oyente`); process.exit(0); }

const WATCH = config.agent?.watch_command
  || `claude -p "Corre la skill content-watch" --allowedTools "Bash,Read,Write,Edit,Glob,Grep"`;

function listening() {
  const dir = join(HOME, 'state'); const ids = new Set();
  if (!existsSync(dir)) return ids;
  for (const f of readdirSync(dir)) {
    if (!f.endsWith('.json')) continue;
    try { const s = JSON.parse(readFileSync(join(dir, f), 'utf8')); if (s.thread_ts && LISTENING.has(s.status)) ids.add(String(s.thread_ts)); } catch {}
  }
  return ids;
}

let timer; let running = false; let again = false;
function wake() {
  if (running) { again = true; return; }
  running = true; log('despierto al vigía');
  const p = spawn('/bin/sh', ['-c', `${WATCH} < /dev/null`], { cwd: join(HOME, '..'), stdio: 'inherit', env: { ...process.env, CONTENT_HOME: HOME } });
  p.on('exit', (code) => { running = false; log(`vigía terminó (${code})`); if (again) { again = false; wake(); } });
}

log(`escuchando ${type}`);
await ch.listen(({ thread, text }) => {
  if (!listening().has(String(thread))) return;
  log(`respuesta en ${thread}: ${text.slice(0, 60)}`);
  clearTimeout(timer); timer = setTimeout(wake, DEBOUNCE_MS);
});
