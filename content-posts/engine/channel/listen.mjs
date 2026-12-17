#!/usr/bin/env node
// Oyente en vivo: despierta al vigía cuando alguien responde en el hilo de una pieza o un plan abiertos, o escribe
// suelto en el canal (esto último se apaga con config.json → channel.loose_messages: false).
// Slack (Socket Mode, SLACK_APP_TOKEN) o Telegram (long polling). En el canal local no hace falta: respondes en el chat.
// Lo corre schedule.sh al iniciar el equipo. Comando del vigía: config.json → agent.watch_command.
import { spawn } from 'node:child_process';
import { join } from 'node:path';
import { HOME, openThreads, inboxCursor } from './lib.mjs';
import { openChannel } from './channel.mjs';

const DEBOUNCE_MS = 20_000;
const log = (...a) => console.log(new Date().toISOString(), ...a);
const { type, config, ch } = openChannel();
if (!ch.listen) { log(`el canal ${type} no necesita oyente`); process.exit(0); }

const WATCH = config.agent?.watch_command
  || `claude -p "Corre la skill content-watch" --allowedTools "Bash,Read,Write,Edit,Glob,Grep"`;

let timer; let running = false; let again = false;
function wake() {
  if (running) { again = true; return; }
  running = true; log('despierto al vigía');
  const p = spawn('/bin/sh', ['-c', `${WATCH} < /dev/null`], { cwd: join(HOME, '..'), stdio: 'inherit', env: { ...process.env, CONTENT_HOME: HOME } });
  p.on('exit', (code) => { running = false; log(`vigía terminó (${code})`); if (again) { again = false; wake(); } });
}

const LOOSE = config.channel?.loose_messages !== false;
if (LOOSE) await inboxCursor(ch);
log(`escuchando ${type}`);
await ch.listen(({ thread, text }) => {
  const open = openThreads().has(String(thread));
  if (!open && !LOOSE) return;
  log(`${open ? 'respuesta' : 'mensaje suelto'} en ${thread}: ${text.slice(0, 60)}`);
  clearTimeout(timer); timer = setTimeout(wake, DEBOUNCE_MS);
});
