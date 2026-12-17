import { readFileSync, writeFileSync, statSync } from 'node:fs';
import { basename } from 'node:path';

const MACHINE_MARK = /Sent using/i;
const HUMAN_SUBTYPES = [undefined, 'file_share', 'thread_broadcast'];
const THREAD_WINDOW_S = 7 * 24 * 3600;

export function createSlack({ config, env }) {
  const TOKEN = env.SLACK_BOT_TOKEN;
  const channel = config.channel?.id || config.slack?.channel;
  if (!TOKEN) throw new Error('falta SLACK_BOT_TOKEN en .content/.env');
  if (!channel) throw new Error('falta channel.id en config.json');

  async function api(method, params, { form = false } = {}) {
    const res = await fetch(`https://slack.com/api/${method}`, form
      ? { method: 'POST', headers: { Authorization: `Bearer ${TOKEN}` }, body: new URLSearchParams(params) }
      : { method: 'POST', headers: { Authorization: `Bearer ${TOKEN}`, 'Content-Type': 'application/json; charset=utf-8' }, body: JSON.stringify(params) });
    const data = await res.json();
    if (!data.ok) throw new Error(`${method}: ${data.error}${data.response_metadata?.messages ? ' ' + data.response_metadata.messages.join('; ') : ''}`);
    return data;
  }

  let me;
  const botUser = async () => (me ??= (await api('auth.test', {})).user_id);

  const view = (m, bot) => ({ ts: m.ts, user: m.user, machine: m.user === bot || Boolean(m.bot_id) || MACHINE_MARK.test(m.text || ''), text: m.text,
    files: (m.files || []).map((f) => ({ id: f.id, name: f.name, mimetype: f.mimetype, size: f.size })) });

  return {
    async now() { return (Date.now() / 1000).toFixed(6); },
    async recent({ since }) {
      const bot = await botUser();
      const out = [];
      let cursor;
      do {
        const r = await api('conversations.history', { channel, oldest: String(Number(since) - THREAD_WINDOW_S), limit: '200', ...(cursor && { cursor }) }, { form: true });
        for (const m of r.messages) {
          if (HUMAN_SUBTYPES.includes(m.subtype) && Number(m.ts) > Number(since)) out.push({ thread: m.thread_ts || m.ts, ...view(m, bot) });
          if (m.reply_count && Number(m.latest_reply) > Number(since))
            for (const x of await this.thread({ thread: m.ts, since })) if (x.ts !== m.ts) out.push({ thread: m.ts, ...x });
        }
        cursor = r.response_metadata?.next_cursor;
      } while (cursor);
      return [...new Map(out.map((m) => [m.ts, m])).values()].sort((x, y) => Number(x.ts) - Number(y.ts));
    },
    async post({ text, thread, broadcast }) {
      const r = await api('chat.postMessage', { channel, text, ...(thread && { thread_ts: thread }), ...(thread && broadcast && { reply_broadcast: true }), unfurl_links: false, unfurl_media: false });
      return r.ts;
    },
    async upload({ file, thread, comment }) {
      const filename = basename(file);
      const { upload_url, file_id } = await api('files.getUploadURLExternal', { filename, length: String(statSync(file).size) }, { form: true });
      const up = await fetch(upload_url, { method: 'POST', body: readFileSync(file) });
      if (!up.ok) throw new Error(`subida falló: HTTP ${up.status}`);
      await api('files.completeUploadExternal', { files: [{ id: file_id, title: filename }], channel_id: channel, thread_ts: thread, ...(comment && { initial_comment: comment }) });
      return file_id;
    },
    async thread({ thread, since }) {
      const bot = await botUser();
      const out = [];
      let cursor;
      do {
        const r = await api('conversations.replies', { channel, ts: thread, limit: '200', ...(cursor && { cursor }) }, { form: true });
        for (const m of r.messages) {
          if (since && Number(m.ts) <= Number(since)) continue;
          out.push(view(m, bot));
        }
        cursor = r.response_metadata?.next_cursor;
      } while (cursor);
      return out;
    },
    async download({ fileId, out }) {
      const { file } = await api('files.info', { file: fileId }, { form: true });
      const res = await fetch(file.url_private_download, { headers: { Authorization: `Bearer ${TOKEN}` } });
      if (!res.ok) throw new Error(`descarga falló: HTTP ${res.status}`);
      writeFileSync(out, Buffer.from(await res.arrayBuffer()));
      return `${out} (${file.size} bytes, ${file.mimetype})`;
    },
    async check() {
      const who = await api('auth.test', {});
      const info = await api('conversations.info', { channel }, { form: true }).catch((e) => ({ error: e.message }));
      if (info.error) return { ok: false, detail: `bot ${who.user} en ${who.team}, pero no veo el canal ${channel} (${info.error}): invita el bot con /invite` };
      const member = info.channel.is_member;
      return { ok: member, detail: `bot ${who.user} en ${who.team}, canal #${info.channel.name}${member ? '' : ': el bot NO está en el canal, escribe /invite @' + who.user}`, live: Boolean(env.SLACK_APP_TOKEN) };
    },
    async permalink({ id }) {
      return (await api('chat.getPermalink', { channel, message_ts: id }, { form: true })).permalink;
    },
    async listen(onMessage) {
      if (!env.SLACK_APP_TOKEN) throw new Error('falta SLACK_APP_TOKEN (xapp-…, Socket Mode) en .content/.env para escuchar en vivo');
      const bot = await botUser();
      for (;;) {
        try {
          const r = await fetch('https://slack.com/api/apps.connections.open', { method: 'POST', headers: { Authorization: `Bearer ${env.SLACK_APP_TOKEN}` } }).then((x) => x.json());
          if (!r.ok) throw new Error(`apps.connections.open: ${r.error}`);
          await new Promise((resolve) => {
            const ws = new WebSocket(r.url);
            ws.onmessage = (ev) => {
              const msg = JSON.parse(ev.data);
              if (msg.envelope_id) ws.send(JSON.stringify({ envelope_id: msg.envelope_id }));
              const e = msg.payload?.event;
              if (msg.type === 'disconnect') ws.close();
              if (e?.type === 'message' && e.channel === channel && !e.bot_id && e.user !== bot && e.subtype !== 'message_changed')
                onMessage({ thread: e.thread_ts || e.ts, ts: e.ts, text: e.text || '' });
            };
            ws.onclose = resolve;
            ws.onerror = () => ws.close();
          });
        } catch (err) { console.error(new Date().toISOString(), err.message); }
        await new Promise((r) => setTimeout(r, 5000));
      }
    },
  };
}
