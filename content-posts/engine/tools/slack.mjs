#!/usr/bin/env node
// Slack de la máquina de contenido, como el bot de la marca (SLACK_BOT_TOKEN en $CONTENT_HOME/.env).
// Todo lo que publica la máquina sale por aquí, para que en Slack se vea como el bot y no como una persona.
//
//   node tools/slack.mjs post   [--thread <ts> [--broadcast 1]] (--text "<texto>" | --text-file <ruta>)   → imprime el ts
//   node tools/slack.mjs upload --thread <ts> --file <ruta> [--comment "<texto>"]
//   node tools/slack.mjs thread --thread <ts> [--since <ts>]   → una línea JSON por mensaje
//   node tools/slack.mjs download --file-id <id> --out <ruta>
//   node tools/slack.mjs permalink --channel <id> --ts <ts>   → imprime el enlace del mensaje
//
// Canal por defecto: config.json → slack.channel; --channel lo cambia.
import { readFileSync, writeFileSync, statSync, existsSync } from 'node:fs';
import { basename, join } from 'node:path';

const HOME = process.env.CONTENT_HOME || join(process.cwd(), '.content');
for (const f of ['config.json', '.env']) if (!existsSync(join(HOME, f))) { console.error(`Falta ${join(HOME, f)}: corre la skill content-setup (o define CONTENT_HOME).`); process.exit(2); }
const CONFIG = JSON.parse(readFileSync(join(HOME, 'config.json'), 'utf8'));
const env = Object.fromEntries(readFileSync(join(HOME, '.env'), 'utf8').split('\n')
  .filter((l) => /^[A-Z_]+=/.test(l)).map((l) => [l.slice(0, l.indexOf('=')), l.slice(l.indexOf('=') + 1).trim()]));
const TOKEN = env.SLACK_BOT_TOKEN;
const MACHINE_MARK = /Sent using/i; // mensajes viejos que la máquina publicó con una cuenta personal

const [cmd, ...rest] = process.argv.slice(2);
const args = {};
for (let i = 0; i < rest.length; i += 2) args[rest[i].replace(/^--/, '')] = rest[i + 1];
const channel = args.channel || CONFIG.slack?.channel;

async function api(method, params, { form = false } = {}) {
  const res = await fetch(`https://slack.com/api/${method}`, form
    ? { method: 'POST', headers: { Authorization: `Bearer ${TOKEN}` }, body: new URLSearchParams(params) }
    : { method: 'POST', headers: { Authorization: `Bearer ${TOKEN}`, 'Content-Type': 'application/json; charset=utf-8' }, body: JSON.stringify(params) });
  const data = await res.json();
  if (!data.ok) throw new Error(`${method}: ${data.error}${data.response_metadata?.messages ? ' ' + data.response_metadata.messages.join('; ') : ''}`);
  return data;
}

const commands = {
  async post() {
    const text = args['text-file'] ? readFileSync(args['text-file'], 'utf8') : args.text;
    if (!text) throw new Error('falta --text o --text-file');
    const r = await api('chat.postMessage', { channel, text, ...(args.thread && { thread_ts: args.thread }), ...(args.thread && args.broadcast && { reply_broadcast: true }), unfurl_links: false, unfurl_media: false });
    console.log(r.ts);
  },
  async upload() {
    if (!args.file || !args.thread) throw new Error('faltan --file y --thread');
    const length = statSync(args.file).size;
    const filename = basename(args.file);
    const { upload_url, file_id } = await api('files.getUploadURLExternal', { filename, length: String(length) }, { form: true });
    const up = await fetch(upload_url, { method: 'POST', body: readFileSync(args.file) });
    if (!up.ok) throw new Error(`subida falló: HTTP ${up.status}`);
    await api('files.completeUploadExternal', {
      files: [{ id: file_id, title: filename }], channel_id: channel, thread_ts: args.thread,
      ...(args.comment && { initial_comment: args.comment }),
    });
    console.log(file_id);
  },
  async thread() {
    if (!args.thread) throw new Error('falta --thread');
    const { user_id: me } = await api('auth.test', {});
    let cursor;
    do {
      const r = await api('conversations.replies', { channel, ts: args.thread, limit: '200', ...(cursor && { cursor }) }, { form: true });
      for (const m of r.messages) {
        if (args.since && Number(m.ts) <= Number(args.since)) continue;
        console.log(JSON.stringify({
          ts: m.ts, user: m.user, machine: m.user === me || Boolean(m.bot_id) || MACHINE_MARK.test(m.text || ''),
          text: m.text, files: (m.files || []).map((f) => ({ id: f.id, name: f.name, mimetype: f.mimetype, size: f.size })),
        }));
      }
      cursor = r.response_metadata?.next_cursor;
    } while (cursor);
  },
  async permalink() {
    if (!args.ts) throw new Error('falta --ts');
    const r = await api('chat.getPermalink', { channel, message_ts: args.ts }, { form: true });
    console.log(r.permalink);
  },
  async download() {
    if (!args['file-id'] || !args.out) throw new Error('faltan --file-id y --out');
    const { file } = await api('files.info', { file: args['file-id'] }, { form: true });
    const res = await fetch(file.url_private_download, { headers: { Authorization: `Bearer ${TOKEN}` } });
    if (!res.ok) throw new Error(`descarga falló: HTTP ${res.status}`);
    writeFileSync(args.out, Buffer.from(await res.arrayBuffer()));
    console.log(`${args.out} (${file.size} bytes, ${file.mimetype})`);
  },
};

if (!commands[cmd]) { console.error('uso: slack.mjs post|upload|thread|download|permalink ...'); process.exit(2); }
commands[cmd]().catch((e) => { console.error(e.message); process.exit(1); });
