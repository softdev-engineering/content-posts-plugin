import { readFileSync, writeFileSync, existsSync, mkdirSync, rmdirSync } from 'node:fs';
import { basename, extname, join } from 'node:path';
import { stateDir, appendJsonl, readJsonl, readJson, writeJson } from './lib.mjs';

const CAPTION_MAX = 1024;
const SENDERS = { '.mp4': ['sendVideo', 'video'], '.mov': ['sendVideo', 'video'], '.jpg': ['sendPhoto', 'photo'], '.jpeg': ['sendPhoto', 'photo'],
  '.png': ['sendDocument', 'document'], '.mp3': ['sendAudio', 'audio'], '.m4a': ['sendAudio', 'audio'], '.ogg': ['sendVoice', 'voice'] };

export function createTelegram({ config, env }) {
  const TOKEN = env.TELEGRAM_BOT_TOKEN;
  const chat = config.channel?.chat_id;
  if (!TOKEN) throw new Error('falta TELEGRAM_BOT_TOKEN en .content/.env');
  if (!chat) throw new Error('falta channel.chat_id en config.json (corre: channel.mjs telegram-chat-id)');
  const dir = stateDir('telegram');
  const LOG = join(dir, 'messages.jsonl');
  const ROOTS = join(dir, 'roots.json');
  const OFFSET = join(dir, 'offset');
  const LOCK = join(dir, '.sync.lock');

  async function api(method, params, files) {
    let body;
    if (files) {
      body = new FormData();
      for (const [k, v] of Object.entries(params)) if (v !== undefined) body.append(k, String(v));
      for (const [k, path] of Object.entries(files)) body.append(k, new Blob([readFileSync(path)]), basename(path));
    }
    const res = await fetch(`https://api.telegram.org/bot${TOKEN}/${method}`, files ? { method: 'POST', body }
      : { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(params) });
    const data = await res.json();
    if (!data.ok) { const e = new Error(`${method}: ${data.description}`); e.code = data.error_code; throw e; }
    return data.result;
  }

  const roots = () => readJson(ROOTS, {});
  function remember(id, root, rec) {
    const r = roots(); r[id] = root; writeJson(ROOTS, r);
    appendJsonl(LOG, { root, ...rec });
  }
  const fileOf = (m) => {
    const f = m.voice || m.audio || m.document || m.video || (m.photo && m.photo[m.photo.length - 1]);
    return f ? [{ id: f.file_id, name: f.file_name || (m.voice ? 'nota-de-voz.ogg' : m.photo ? 'foto.jpg' : 'archivo'), mimetype: f.mime_type || (m.photo ? 'image/jpeg' : ''), size: f.file_size }] : [];
  };

  async function send(method, params, files) {
    try { return await api(method, { ...params, parse_mode: 'Markdown' }, files); }
    catch (e) { if (e.code === 400 && /parse/i.test(e.message)) return api(method, params, files); throw e; }
  }

  function ingest(updates) {
    let r = roots();
    for (const u of updates) {
      const m = u.message;
      if (!m || String(m.chat.id) !== String(chat) || m.from?.is_bot) continue;
      const parent = m.reply_to_message?.message_id;
      const root = parent ? (r[parent] ?? parent) : m.message_id;
      r[m.message_id] = root;
      appendJsonl(LOG, { root, ts: String(m.message_id), user: m.from?.username || m.from?.first_name || String(m.from?.id), machine: false,
        text: m.text || m.caption || '', files: fileOf(m) });
    }
    writeJson(ROOTS, r);
  }

  async function sync(timeout = 0) {
    try { mkdirSync(LOCK); } catch { return false; }
    try {
      const offset = existsSync(OFFSET) ? Number(readFileSync(OFFSET, 'utf8')) : undefined;
      const updates = await api('getUpdates', { offset, timeout, allowed_updates: ['message'] });
      ingest(updates);
      if (updates.length) writeFileSync(OFFSET, String(updates[updates.length - 1].update_id + 1));
      return updates;
    } finally { rmdirSync(LOCK); }
  }

  const pull = () => sync().catch((e) => { if (e.code !== 409) throw e; });

  return {
    async now() { await pull(); return readJsonl(LOG).reduce((max, m) => Math.max(max, Number(m.ts)), 0); },
    async recent({ since }) {
      await pull();
      return readJsonl(LOG).filter((m) => Number(m.ts) > Number(since)).map(({ root, ...m }) => ({ thread: String(root), ...m }));
    },
    async post({ text, thread }) {
      const m = await send('sendMessage', { chat_id: chat, text, ...(thread && { reply_to_message_id: thread, allow_sending_without_reply: true }), link_preview_options: { is_disabled: true } });
      remember(m.message_id, thread || String(m.message_id), { ts: String(m.message_id), machine: true, text, files: [] });
      return String(m.message_id);
    },
    async upload({ file, thread, comment = '' }) {
      const [method, field] = SENDERS[extname(file).toLowerCase()] || ['sendDocument', 'document'];
      const fits = comment.length <= CAPTION_MAX;
      const m = await send(method, { chat_id: chat, ...(thread && { reply_to_message_id: thread, allow_sending_without_reply: true }), ...(fits && comment && { caption: comment }), ...(method === 'sendVideo' && { supports_streaming: true }) }, { [field]: file });
      remember(m.message_id, thread || String(m.message_id), { ts: String(m.message_id), machine: true, text: fits ? comment : '', files: fileOf(m) });
      if (!fits) await this.post({ text: comment, thread });
      return String(m.message_id);
    },
    async thread({ thread, since }) {
      await pull();
      return readJsonl(LOG).filter((m) => String(m.root) === String(thread) && (!since || Number(m.ts) > Number(since))).map(({ root, ...m }) => m);
    },
    async download({ fileId, out }) {
      const f = await api('getFile', { file_id: fileId });
      const res = await fetch(`https://api.telegram.org/file/bot${TOKEN}/${f.file_path}`);
      if (!res.ok) throw new Error(`descarga falló: HTTP ${res.status} (Telegram solo deja bajar archivos de hasta 20 MB)`);
      writeFileSync(out, Buffer.from(await res.arrayBuffer()));
      return `${out} (${f.file_size} bytes)`;
    },
    async permalink({ id }) {
      const c = String(chat);
      return c.startsWith('-100') ? `https://t.me/c/${c.slice(4)}/${id}` : `mensaje ${id} del chat con el bot`;
    },
    async listen(onMessage) {
      for (;;) {
        try {
          const updates = await sync(50);
          if (updates) for (const u of updates) {
            const m = u.message;
            if (!m || String(m.chat.id) !== String(chat) || m.from?.is_bot) continue;
            onMessage({ thread: String(roots()[m.message_id]), ts: String(m.message_id), text: m.text || m.caption || '' });
          } else await new Promise((r) => setTimeout(r, 2000));
        } catch (err) { console.error(new Date().toISOString(), err.message); await new Promise((r) => setTimeout(r, 5000)); }
      }
    },
    async check() {
      const me = await api('getMe', {});
      const c = await api('getChat', { chat_id: chat }).catch((e) => ({ error: e.message }));
      if (c.error) return { ok: false, detail: `bot @${me.username}, pero no encuentro el chat ${chat} (${c.error}): escríbele al bot y corre telegram-chat-id` };
      const group = c.type !== 'private';
      const privacy = group && me.can_read_all_group_messages === false;
      return { ok: true, detail: `bot @${me.username}, chat ${c.title || c.first_name || chat}${privacy ? ': en grupos solo verá respuestas directas a sus mensajes; en @BotFather /setprivacy → Disable' : ''}`, live: true };
    },
    async chatIds() {
      const updates = await api('getUpdates', { timeout: 0 });
      const seen = new Map();
      for (const u of updates) { const c = u.message?.chat; if (c) seen.set(c.id, c.title || c.username || c.first_name); }
      return [...seen].map(([id, name]) => `${id}\t${name}`);
    },
  };
}
