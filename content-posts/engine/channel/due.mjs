#!/usr/bin/env node
// ¿Tiene trabajo el vigía? Sin IA: sale con 0 si algún hilo pendiente tiene respuestas nuevas de personas,
// si un plazo de aprobación ya venció o si llegó la hora de publicar algo aprobado; si no, con 1.
// La corrida programada del vigía solo abre Claude cuando esto da 0.
import { readdirSync, readFileSync, existsSync } from 'node:fs';
import { join } from 'node:path';
import { HOME, LISTENING } from './lib.mjs';
import { openChannel } from './channel.mjs';

const { config, ch } = openChannel();
const tz = config.timezone || Intl.DateTimeFormat().resolvedOptions().timeZone;
const parts = Object.fromEntries(new Intl.DateTimeFormat('en-CA', { timeZone: tz, year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', hourCycle: 'h23' })
  .formatToParts(new Date()).map((p) => [p.type, p.value]));
const today = `${parts.year}-${parts.month}-${parts.day}`;
const now = `${today} ${parts.hour}:${parts.minute}`;
const deadline = config.publish?.auto_publish_hour || '11:00';

const dir = join(HOME, 'state');
const states = existsSync(dir) ? readdirSync(dir).filter((f) => f.endsWith('.json')).map((f) => { try { return JSON.parse(readFileSync(join(dir, f), 'utf8')); } catch { return null; } }).filter(Boolean) : [];
const why = [];
for (const s of states) {
  if (s.status === 'awaiting_approval' && s.prod_date <= today && now >= `${s.prod_date} ${deadline}`) why.push(`${s.prod_date}-${s.piece}: plazo`);
  if (s.status === 'approved' && s.publish?.at && now >= s.publish.at && !s.publish.reminded_at) why.push(`${s.prod_date}-${s.piece}: hora de publicar`);
  if (!s.thread_ts || !(LISTENING.has(s.status) || s.status === 'scheduled')) continue;
  try {
    const msgs = await ch.thread({ thread: String(s.thread_ts), since: s.last_seen_ts });
    if (msgs.some((m) => !m.machine)) why.push(`${s.prod_date}-${s.piece}: respuesta nueva`);
  } catch (e) { why.push(`${s.prod_date}-${s.piece}: no pude leer el hilo (${e.message})`); }
}
if (why.length) { console.log(why.join('\n')); process.exit(0); }
process.exit(1);
