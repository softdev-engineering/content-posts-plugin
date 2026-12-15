import { copyFileSync, mkdirSync, existsSync, statSync, readdirSync } from 'node:fs';
import { basename, join } from 'node:path';
import { stateDir, appendJsonl, readJsonl } from './lib.mjs';

let last = 0;
const nextId = () => { last = Math.max(Date.now(), last + 1); return String(last); };

export function createLocal() {
  const dir = (thread) => join(stateDir('local-channel'), thread);
  const log = (thread) => join(dir(thread), 'messages.jsonl');
  const record = (thread, rec) => appendJsonl(log(thread), rec);
  const keepFile = (thread, file) => {
    const files = join(dir(thread), 'files'); mkdirSync(files, { recursive: true });
    const name = `${Date.now()}-${basename(file)}`;
    copyFileSync(file, join(files, name));
    return { id: name, name: basename(file), size: statSync(file).size };
  };
  return {
    async post({ text, thread }) {
      const ts = nextId(); const t = thread || ts;
      record(t, { ts, machine: true, text, files: [] });
      console.error(`\n[canal local · hilo ${t}]\n${text}\n`);
      return ts;
    },
    async upload({ file, thread, comment }) {
      const f = keepFile(thread, file); const ts = nextId();
      record(thread, { ts, machine: true, text: comment || '', files: [f] });
      console.error(`\n[canal local · hilo ${thread}] archivo: ${join(dir(thread), 'files', f.id)}${comment ? `\n${comment}` : ''}\n`);
      return f.id;
    },
    async reply({ thread, text, file }) {
      if (!existsSync(log(thread))) throw new Error(`no existe el hilo ${thread}`);
      const ts = nextId();
      record(thread, { ts, user: 'tú', machine: false, text: text || '', files: file ? [keepFile(thread, file)] : [] });
      return ts;
    },
    async thread({ thread, since }) {
      return readJsonl(log(thread)).filter((m) => !since || Number(m.ts) > Number(since));
    },
    async download({ fileId, out }) {
      for (const t of readdirSync(stateDir('local-channel'))) {
        const p = join(dir(t), 'files', fileId);
        if (existsSync(p)) { copyFileSync(p, out); return out; }
      }
      throw new Error(`no encuentro el archivo ${fileId}`);
    },
    async permalink({ id }) { return log(id); },
    async check() { return { ok: true, detail: 'las opciones salen en el chat de Claude Code', live: false }; },
  };
}
