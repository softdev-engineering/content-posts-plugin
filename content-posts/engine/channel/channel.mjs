#!/usr/bin/env node
// Canal de la máquina de posts: el mismo comando para Slack, Telegram o local (config.json → channel.type).
//
//   node channel.mjs post     [--thread <id>] (--text "<texto>" | --text-file <ruta>)     → imprime el id del mensaje
//   node channel.mjs upload   --thread <id> --file <ruta> [--comment "<texto>"]
//   node channel.mjs thread   --thread <id> [--since <id>]   → una línea JSON por mensaje: ts, user, machine, text, files
//   node channel.mjs download --file-id <id> --out <ruta>
//   node channel.mjs permalink --ts <id>
//   node channel.mjs reply    --thread <id> (--text "<texto>" | --file <ruta>)   solo canal local: registra tu respuesta
//   node channel.mjs inbox    [--done <id>]   mensajes sueltos sin atender (JSON por línea); --done los da por atendidos hasta ese id
//   node channel.mjs test                                         manda un mensaje de prueba
//   node channel.mjs check                                        revisa llaves y canal sin publicar nada (JSON)
//   node channel.mjs telegram-chat-id                             lista los chats que le escribieron al bot
import { loadConfig, loadEnv, channelType, parseArgs, textArg, looseMessages, ackInbox } from './lib.mjs';
import { createSlack } from './slack.mjs';
import { createTelegram } from './telegram.mjs';
import { createLocal } from './local.mjs';

const ADAPTERS = { slack: createSlack, telegram: createTelegram, local: createLocal };

export function openChannel() {
  const config = loadConfig();
  const type = channelType(config);
  if (!ADAPTERS[type]) throw new Error(`channel.type desconocido: ${type} (slack, telegram o local)`);
  return { type, config, ch: ADAPTERS[type]({ config, env: loadEnv() }) };
}

const [cmd, ...rest] = process.argv.slice(2);
const a = parseArgs(rest);
const need = (...keys) => { for (const k of keys) if (!a[k]) throw new Error(`falta --${k}`); };

const commands = {
  async post({ ch }) { console.log(await ch.post({ text: textArg(a), thread: a.thread, broadcast: a.broadcast })); },
  async upload({ ch }) { need('file', 'thread'); console.log(await ch.upload({ file: a.file, thread: a.thread, comment: a.comment })); },
  async thread({ ch }) { need('thread'); for (const m of await ch.thread({ thread: a.thread, since: a.since })) console.log(JSON.stringify(m)); },
  async download({ ch }) { need('file-id', 'out'); console.log(await ch.download({ fileId: a['file-id'], out: a.out })); },
  async permalink({ ch }) { need('ts'); console.log(await ch.permalink({ id: a.ts })); },
  async reply({ ch, type }) {
    if (type !== 'local') throw new Error('reply es solo para el canal local: en Slack o Telegram se responde en la app');
    need('thread'); console.log(await ch.reply({ thread: a.thread, text: a.text, file: a.file }));
  },
  async inbox({ ch, config }) {
    if (a.done) return ackInbox(a.done);
    for (const m of await looseMessages(ch, config)) console.log(JSON.stringify(m));
  },
  async check({ ch, type }) { console.log(JSON.stringify({ type, ...(await ch.check()) })); },
  async test({ ch, type }) { console.log(`${type}: mensaje ${await ch.post({ text: 'Máquina de posts conectada ✅' })}`); },
  async 'telegram-chat-id'({ ch, type }) {
    if (type !== 'telegram') throw new Error('pon channel.type = "telegram" y TELEGRAM_BOT_TOKEN primero');
    const ids = await ch.chatIds();
    console.log(ids.length ? ids.join('\n') : 'Nadie le ha escrito al bot todavía: mándale "hola" (o agrégalo al grupo y escribe algo) y repite.');
  },
};

if (import.meta.url === `file://${process.argv[1]}`) {
  if (!commands[cmd]) { console.error('uso: channel.mjs post|upload|thread|download|permalink|reply|inbox|test|telegram-chat-id ...'); process.exit(2); }
  Promise.resolve().then(() => commands[cmd](openChannel())).catch((e) => { console.error(e.message); process.exit(1); });
}
