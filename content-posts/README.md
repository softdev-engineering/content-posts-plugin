# content-posts · Claude Code plugin

**[English](#english) · [Español](#español) · [Português](#português)**

---

## English

An Instagram post machine packaged as a Claude Code plugin. It plans the calendar with your team, researches real customer pains with sources, proposes 3 options per piece, produces carousels, stories and reels with music (voice is optional), runs QA, tells you when to publish and learns from every correction. You choose and approve from **Telegram**, **Slack** or **right here in Claude Code** (local channel).

### Install

```bash
claude plugin marketplace add softdev-engineering/content-posts-plugin
claude plugin install content-posts@tripii-plugins
```

### First run (at the root of your brand's project)

1. `/content-setup`: interviews you, creates `.content/` (brand, strategy, pains, demos, music, config), connects the channel step by step and, if you want, schedules the runs.
2. `/content-research`: 3 options per piece, each in its own thread.
3. You choose in the thread. `/content-watch` (or the live listener) records your reply.
4. `/content-production`: produces the chosen option (or option 1 if nobody chose) and posts it to the thread for approval.
5. You approve with a time; at that time the watcher posts the video, cover and caption to the thread so you can publish.
6. `/content-reel`: the video format, also usable on its own ("make me a reel about…").

Anytime:
- `/content-connect`: connect or switch the channel (local, Telegram, Slack) step by step, without redoing the brand setup.
- `/content-doctor`: checks everything without posting (config, brand files, keys, channel, live listener, schedule, tools, voice, log errors, stuck pieces) and tells you how to fix each problem.

### Connect the channel

Pick one in `config.json → channel.type`. `/content-connect` walks you through it one step at a time (and `/content-setup` calls it); this is the same guide. When done, test it:

```bash
CONTENT_HOME=.content node <ENGINE>/channel/channel.mjs test
```

**Local (nothing to connect).** `"channel": {"type": "local"}`. Options and videos show up in the Claude Code chat and you reply right there ("la 2", "aprobado a las 6"). Best for trying it out. There is no live listener: the watcher runs when you reply.

**Telegram (5 minutes).**
1. In Telegram open **@BotFather**, send `/newbot`, give it a name and a username ending in `bot`. Paste the token it gives you into `.content/.env` as `TELEGRAM_BOT_TOKEN=...`.
2. **Just you:** open the chat with your bot and send "hi". **With your team:** create a group, add the bot and write something; then in @BotFather `/setprivacy` → your bot → **Disable**, so the bot can read every reply in the group.
3. `node <ENGINE>/channel/channel.mjs telegram-chat-id` lists the chats that wrote to the bot. Copy the id: `"channel": {"type": "telegram", "chat_id": -100123...}`.
4. Always **reply** (swipe or "Reply") to the piece's message, so it knows which piece you mean. Voice notes work for "la grabo yo".

Telegram limits: bots upload files up to 50 MB and download up to 20 MB. If nothing reads the bot for 24 hours (listener off and computer asleep), Telegram drops those replies: send them again.

**Slack (15 minutes).**
1. At **api.slack.com/apps** → *Create New App* → *From scratch* → your workspace.
2. *OAuth & Permissions* → *Bot Token Scopes*: `chat:write`, `files:write`, `files:read`, `channels:history`, `channels:read` (and `groups:history`, `groups:read` for a private channel). *Install to Workspace* and copy the `xoxb-...` token into `.content/.env` as `SLACK_BOT_TOKEN=`.
3. For instant reactions: *Socket Mode* → enable → create a token with `connections:write` and copy it as `SLACK_APP_TOKEN=xapp-...`. Then *Event Subscriptions* → enable → *Subscribe to bot events*: `message.channels` (and `message.groups` if private). Reinstall the app if Slack asks.
4. In the channel type `/invite @your-app`. The channel id is at the bottom of *View channel details* (`C0...`): `"channel": {"type": "slack", "id": "C0..."}`.

### Using each channel

The flow is the same in all three: one message per piece with 3 options, you reply in that thread, the piece arrives for approval and, at the set time, everything you need to publish. What changes is where it happens and what wakes the watcher.

| | Local | Telegram | Slack |
|---|---|---|---|
| Where options arrive | in the Claude Code chat where you ran `/content-research` (and in `.content/state/local-channel/`) | one bot message per piece, in your chat with the bot or in the group | one bot message per piece in the channel; each piece is a thread |
| How you choose or correct | write in the same chat: "la 2 del carrusel, cambia el gancho" | **reply** (swipe or "Reply") to that piece's message | reply **inside that piece's thread** |
| Videos and covers | file path in the chat (open it from there) | arrive as video and photo in the chat | arrive as files in the thread |
| Your own voice ("la grabo yo") | give the audio file path in the chat | voice note replying to the piece's message | voice note or audio file in the thread |
| Who reacts | Claude, in the same chat, as soon as you reply | the live listener, about 20 s later; if it is off, the next scheduled run | same as Telegram (Socket Mode); without `SLACK_APP_TOKEN`, the scheduled run |
| Scheduling | not needed: run the commands whenever you want | `schedule.sh install` | `schedule.sh install` |
| Best for | trying the plugin, or someone who works from Claude Code | a solo owner or small team, from the phone | teams already working in Slack |

**Local, a morning example**

```text
You:    /content-research
Claude: Carrusel del jue 18: 3 opciones
        1. [paseadores] ¿Tu agenda no da más? · demasiados paseos
        2. [paseadores] ¿Te deben paseos? · clientes que no pagan
        3. [guarderías] ¿Caminas de más? · rutas largas
You:    la 2, cambia el gancho por "¿Cuántos paseos te deben?"
Claude: Anotado: opción 2 con el gancho nuevo.
You:    /content-production
Claude: Carrusel listo para aprobar: .content/out/2026-12-18/carrusel/ (5 imágenes + caption)
You:    aprobado, 6 pm
Claude: Aprobado. A las 6 pm te aviso para publicarlo.
```

In local, the watcher runs when you reply: Claude records your reply in the thread (`channel.mjs reply`) and acts. At publish time, run `/content-watch` (or keep the session open and ask for it).

**Telegram example**

```text
Bot:  Story del mar 16: 3 opciones … Responde a este mensaje con el número.
  ↳ You (replying): 2, sin voz
Bot:  Anotado: opción 2, sale solo con música y subtítulos.
Bot:  [video] Story lista para aprobar, con voz y música. ¿Otra música? Pídela y te paso opciones.
  ↳ You (replying): aprobado, 7 pm
Bot:  Aprobado. A las 7 pm te mando todo para publicar.
Bot:  [video + cover] Hora de publicar: súbela con este caption … Responde *publicada* cuando quede.
  ↳ You (replying): publicada
```

If you write without replying to a message, the bot treats it as a general message (a question, an idea, the calendar). To choose or approve a piece, always reply to its message.

**Slack example**

```text
#content
  bot: Reel del mié 17: 3 opciones … Responde en este hilo con el número y tus correcciones.
    └ thread · you: la 1, pero el personaje es una paseadora
    └ thread · bot: Anotado: opción 1. Libreto: … [voz.mp3] *sin voz*, *otra voz* o *la grabo yo*
    └ thread · you: la grabo yo  [voice note]
    └ thread · bot: Recibí tu audio. Armo el video con tu voz.
```

### Plan the calendar and teach it your taste

Your normal week lives in `config.json → calendar`. For specific dates, anyone on the team just talks to the watcher in the channel (in local, in the chat):

```text
You: planeemos la próxima semana, con un reel extra
Bot: 8 piezas: 3 reels, 2 carruseles, 3 stories …
     lun 21 · carrusel 12:00 · educación · paseadores · clientes que no pagan
     mié 23 · reel 18:00 · producto · guarderías · rutas largas …
     Ajusten lo que quieran aquí. Cuando esté, respondan *aprobado*.
You: el viernes no publiquemos, y el reel del miércoles a las 10
Bot: Cambié: mié 23 reel 10:00 · vie 25 no se publica
You: aprobado
Bot: Quedó en el calendario: 7 piezas del 21 al 25.
```

- Plan a day, a week or a month. Small changes work too: "mueve el reel del 23 al 24", "agrega una story el sábado a las 10", "¿qué sale mañana?".
- Planning produces nothing in advance: each piece is researched and produced on its day, following what was agreed (`.content/calendar.json`).
- **Memory:** when the team corrects, rejects or sets a rule ("de ahora en adelante…"), the watcher writes the lesson in `.content/feedback.md`, and research and production follow it from then on. You can edit that file by hand.
- In a channel where people also chat among themselves, set `channel.loose_messages: false`: the bot then only reacts in the threads of pieces and plans.

### Two video styles and the promo story

- **`animado`** (default): illustrated people act out each line, drawn in code. Nothing else to install. Examples in `engine/historia/ejemplo-personas/` and `ejemplo-personas-story/`.
- **`realista`**: a 3D scene rendered in Blender, one continuous shot of about 16 s. It needs Blender 5+, a GPU (tested on Apple silicon) and about 30 minutes of render per video. Guide: `engine/realista/LEEME.md`.
- `config.json → video_styles`: `["animado"]`, `["realista"]`, or both to alternate them from one video to the next. In a piece's thread you can ask for the other one.
- `config.json → promo_story: true`: on a day with a carousel or a reel, the story promotes that post (a 10-second preview) instead of being a separate topic. It is approved together with the post and goes out `promo_story_offset_min` minutes later.
- A calendar plan can have a deadline: if you agree on one and nobody replies by then, the draft is approved as it stands. Say "wait" to hold it.

### Carousels with music

Instagram does not accept audio on a photo carousel uploaded as files, so each slide also comes out as an 8-second video with the next stretch of the same track (`con-musica/slide-01.mp4`…). At publish time you get those files in order. If you prefer photos, use the PNGs and add the music in the Instagram app.

### Schedule the runs

```bash
bash <ENGINE>/tools/schedule.sh print     # shows what will be scheduled
bash <ENGINE>/tools/schedule.sh install   # installs it in crontab (Mac and Linux)
bash <ENGINE>/tools/schedule.sh remove    # removes it
```

It schedules research (`schedule.research`) and production (`publish.auto_choice_hour`) every day, a backup watcher every `schedule.watch_every_minutes` and, with Telegram or Slack, the live listener that wakes the watcher as soon as someone writes. Research and production only open Claude when the agreed calendar has work for that day. **Coming from 0.2?** Run `schedule.sh install` again so the runs follow the calendar. The scheduled watcher only opens Claude when there is something to do (new replies, a passed deadline or a time to publish), so it costs nothing when nothing happens. The computer must be on and `claude` signed in. The Claude commands can be changed in `config.json → agent`.

### Usage examples

Commands and replies are in Spanish because the skills are written in Spanish.

```text
/content-research                      # researches what is due today, per the calendar
/content-research 2026-12-18           # researches the pieces of one production date
/content-production                    # produces everything chosen or due today
/content-production 2026-12-18-story   # produces only that piece (<date>-<piece>)
/content-watch                         # reads the threads and acts (local channel: after you reply)
/content-watch planeemos enero          # plan the calendar (or say it in the channel)
/content-connect telegram              # connect or switch the channel
/content-doctor                        # check everything and get fixes
/content-doctor no me llegan las opciones del jueves   # diagnose a specific symptom
/content-reel una story sobre clientes que preguntan precios por DM, palabra PRECIO
/content-reel un reel de 9 frases sobre reservas perdidas, solo música
```

**Replies in each piece's thread**

| You write | What happens |
|---|---|
| `2` | option 2 is chosen |
| `2, cambia el gancho por "¿Te pasa esto?"` | option 2 with your corrections |
| `ninguna` / `otras` | 3 new options (up to 2 rounds) |
| `sin voz` / `solo música` | the video comes out with music and subtitles only, no TTS |
| `otra voz` / `con jorge` | another Azure voice |
| `la grabo yo`, then a voice note or audio file | waits for your recording and syncs the subtitles to it; if it does not arrive by production time, it uses the default voice |
| `aprobado` / `aprobado, 6 pm` / `dale, mañana a las 9` | approved; at that time (or `publish.default_time`) it posts what you need to publish |
| `otra música` / `sin música` | sends you tracks to pick from, or removes it |
| `reprograma a las 7` / `cancela` | changes the time or drops it |
| `publicada` | marks it published and logs it in `published.md` |

If nobody chooses by `publish.auto_choice_hour`, option 1 is produced. If nobody approves by `publish.auto_publish_hour` that day, it is approved automatically.

**Video pipeline by hand** (`ENGINE` = the plugin's `engine/` folder; the skills resolve it for you)

```bash
export CONTENT_HOME=$PWD/.content
ENGINE/historia/hacer.sh out/mi-story voz                         # default voice (config.json → voice)
VOZ=jorge RATE=-4% ENGINE/historia/hacer.sh out/mi-story voz        # another voice and speed
ENGINE/historia/hacer.sh out/mi-story grabada ~/nota-de-voz.m4a     # your own recording
ENGINE/historia/hacer.sh out/mi-story muda                        # music only, no TTS
ENGINE/historia/hacer.sh out/mi-story armar                       # build + lint + contact sheet; warns if phrases/length don't match the type
MUSICA=pista.mp3 ENGINE/historia/hacer.sh out/mi-story render     # final video + a -sin-musica twin
SIN_MUSICA=1 ENGINE/historia/hacer.sh out/mi-story render         # voice only
ENGINE/historia/hacer.sh out/mi-story portada                     # cover image + cover on frame 0
ENGINE/tools/music.sh preview pista.mp3 muestra.mp3 10            # 25 s sample from second 10
ENGINE/tools/music.sh carrusel out/mi-carrusel pista.mp3 20       # each slide-NN.png as a video with music, from second 20
python3 ENGINE/tools/content-calendar.py show                     # agreed calendar for the next 2 weeks
```

| Parameter | Where | Default |
|---|---|---|
| `"tipo"` | the video's `meta.json` | `reel` (`reel`, `reel-demo`, `story`) |
| `VOZ`, `RATE` | env, step `voz` | `config.json → voice`, `-8%` |
| `VOZ_SENTENCE_MS`, `VOZ_COMMA_MS` | env, step `voz` | `650`, `250` |
| `MUSICA`, `SIN_VOZ=1`, `SIN_MUSICA=1` | env, step `render` | music is required unless `SIN_MUSICA=1` |
| `channel.type`, `channel.id`, `channel.chat_id` | `config.json` | `local` |
| `calendar`, `research_days`, `lead_days` | `config.json` | the normal week, which days research runs and how many days ahead each piece is researched (`default`: 1) |
| `channel.loose_messages` | `config.json` | `true`: also answers messages outside the pieces' threads |
| `schedule.research`, `schedule.watch_every_minutes` | `config.json` | `16:00`, `30` |
| `publish.auto_choice_hour`, `publish.auto_publish_hour`, `publish.default_time` | `config.json` | `04:00`, `11:00`, `18:00` |
| `timezone` | `config.json` | your team's |
| `niches`, `vague_audience_regex` | `config.json` | used by the caption lint |
| `agent.allowed_tools`, `agent.watch_command` | `config.json` | tools for scheduled runs and the listener's command |

### The publication type decides the structure

| | Reel | Story |
|---|---|---|
| Phrases | 9 (story circle) | 4 |
| Length | 30–40 s | 12–20 s |
| Narrator | third person, a named character | second person, talks to your customer |
| Closing | "Comment WORD and I'll show you…" | "Reply WORD and I'll show you…" (stories can't be saved or commented) |

### Engine vs. brand

| In the plugin (same for everyone) | In each project's `.content/` |
|---|---|
| skills, `engine/channel` (Slack, Telegram, local, listener), `engine/realista` (3D, Blender), `engine/historia` (video template and pipeline), `engine/tools` (voice, music, caption lint, reel timer, scheduling), `engine/carrusel` | `config.json`, `brand.md`, `strategy.md`, `pains.md`, `demos.md`, `music-style.md`, `pronunciation.json`, `feedback.md`, `calendar.json`, `LEARNINGS.md`, `brand/logo.*`, `.env` (keys, never in git), `state/`, `out/`, `videos/`, `logs/` |

### Requirements

`node` ≥ 20, `ffmpeg`, `python3`. Voice: Azure AI Speech (optional; without keys videos come out with music only). `realista` style: Blender 5+ and Chrome (optional). Channel: see "Connect the channel".

### Not included yet

Automatic Instagram publishing through the Meta API (today it reminds you at the time and you publish), daily analytics, WhatsApp, Discord and Teams.

---

## Español

Máquina de posts para Instagram empaquetada como plugin de Claude Code. Planea el calendario con tu equipo, investiga dolores reales con fuente, propone 3 opciones por pieza, produce carruseles, stories y reels con música (la voz es opcional), hace QA, te avisa a qué hora publicar y aprende de cada corrección. Escoges y apruebas desde **Telegram**, **Slack** o **aquí mismo en Claude Code** (canal local).

### Instalar

```bash
claude plugin marketplace add softdev-engineering/content-posts-plugin
claude plugin install content-posts@tripii-plugins
```

### Primer uso (en la raíz del proyecto de la marca)

1. `/content-setup`: te entrevista, crea `.content/` (marca, estrategia, dolores, demos, música, config), conecta el canal paso a paso y, si quieres, programa las corridas.
2. `/content-research`: 3 opciones por pieza, cada una en su hilo.
3. Escoges en el hilo. `/content-watch` (o el oyente en vivo) registra lo que respondes.
4. `/content-production`: produce la opción escogida (o la 1 si nadie escogió) y la sube al hilo para aprobar.
5. Apruebas con la hora; a esa hora el vigía te sube al hilo el video, la portada y el caption para publicar.
6. `/content-reel`: el formato de video, también suelto ("hazme un reel de…").

Cuando quieras:
- `/content-connect`: conecta o cambia el canal (local, Telegram, Slack) paso a paso, sin repetir la configuración de la marca.
- `/content-doctor`: revisa todo sin publicar nada (configuración, archivos de la marca, llaves, canal, oyente en vivo, programación, herramientas, voz, errores en los logs, piezas trabadas) y te dice cómo arreglar cada problema.

### Conectar el canal

Elige uno en `config.json → channel.type`. `/content-connect` te acompaña paso a paso (y `/content-setup` la usa); aquí está la misma guía. Al terminar, prueba con:

```bash
CONTENT_HOME=.content node <ENGINE>/channel/channel.mjs test
```

**Local (sin conectar nada).** `"channel": {"type": "local"}`. Las opciones y los videos salen en el chat de Claude Code y respondes ahí mismo ("la 2", "aprobado a las 6"). Ideal para probar. No hay oyente en vivo: el vigía corre cuando respondes.

**Telegram (5 minutos).**
1. En Telegram abre **@BotFather**, escribe `/newbot`, ponle nombre y un usuario que termine en `bot`. Te da un token: pégalo en `.content/.env` como `TELEGRAM_BOT_TOKEN=...`.
2. **Solo tú:** abre el chat con tu bot y mándale "hola". **Con tu equipo:** crea un grupo, agrega el bot y escribe algo; luego en @BotFather `/setprivacy` → tu bot → **Disable**, para que el bot lea todas las respuestas del grupo.
3. `node <ENGINE>/channel/channel.mjs telegram-chat-id` lista los chats que le escribieron al bot. Copia el id: `"channel": {"type": "telegram", "chat_id": -100123...}`.
4. Responde siempre **respondiendo** (deslizar o "Responder") al mensaje de la pieza: así sabe de qué pieza hablas. Las notas de voz sirven para "la grabo yo".

Límites de Telegram: los bots suben archivos de hasta 50 MB y bajan hasta 20 MB. Si nada lee el bot en 24 horas (oyente apagado y equipo dormido), Telegram descarta esas respuestas: vuelve a escribirlas.

**Slack (15 minutos).**
1. En **api.slack.com/apps** → *Create New App* → *From scratch* → tu workspace.
2. *OAuth & Permissions* → *Bot Token Scopes*: `chat:write`, `files:write`, `files:read`, `channels:history`, `channels:read` (y `groups:history`, `groups:read` si el canal es privado). *Install to Workspace* y copia el token `xoxb-...` a `.content/.env` como `SLACK_BOT_TOKEN=`.
3. Para que el vigía reaccione al instante: *Socket Mode* → activar → crea un token con `connections:write` y cópialo como `SLACK_APP_TOKEN=xapp-...`. Luego *Event Subscriptions* → activar → *Subscribe to bot events*: `message.channels` (y `message.groups` si es privado). Reinstala la app si Slack lo pide.
4. En el canal escribe `/invite @tu-app`. El id del canal está en *Ver detalles del canal*, al final (`C0...`): `"channel": {"type": "slack", "id": "C0..."}`.

### Usar cada canal

El flujo es el mismo en los tres: llega un mensaje por pieza con 3 opciones, respondes en ese hilo, llega la pieza para aprobar y, a la hora, lo necesario para publicar. Lo que cambia es dónde ocurre y qué despierta al vigía.

| | Local | Telegram | Slack |
|---|---|---|---|
| Dónde llegan las opciones | en el chat de Claude Code donde corriste `/content-research` (y en `.content/state/local-channel/`) | un mensaje del bot por pieza, en tu chat con el bot o en el grupo | un mensaje del bot por pieza en el canal; cada pieza es un hilo |
| Cómo escoges o corriges | escribes en el mismo chat: "la 2 del carrusel, cambia el gancho" | **respondes** (deslizar o "Responder") al mensaje de esa pieza | respondes **dentro del hilo** de esa pieza |
| Videos y portadas | ruta del archivo en el chat (ábrelo desde ahí) | llegan como video y foto en el chat | llegan como archivos en el hilo |
| Tu voz ("la grabo yo") | pasa la ruta del audio en el chat | nota de voz respondiendo al mensaje de la pieza | nota de voz o archivo de audio en el hilo |
| Quién reacciona | Claude, en el mismo chat, apenas respondes | el oyente en vivo, unos 20 s después; si está apagado, la siguiente corrida programada | igual que Telegram (Socket Mode); sin `SLACK_APP_TOKEN`, la corrida programada |
| Programación | no hace falta: corres los comandos cuando quieras | `schedule.sh install` | `schedule.sh install` |
| Ideal para | probar el plugin o una persona que trabaja desde Claude Code | dueño solo o equipo pequeño, desde el celular | equipos que ya trabajan en Slack |

**Local, ejemplo de una mañana**

```text
Tú:     /content-research
Claude: Carrusel del jue 18: 3 opciones
        1. [paseadores] ¿Tu agenda no da más? · demasiados paseos
        2. [paseadores] ¿Te deben paseos? · clientes que no pagan
        3. [guarderías] ¿Caminas de más? · rutas largas
Tú:     la 2, cambia el gancho por "¿Cuántos paseos te deben?"
Claude: Anotado: opción 2 con el gancho nuevo.
Tú:     /content-production
Claude: Carrusel listo para aprobar: .content/out/2026-12-18/carrusel/ (5 imágenes + caption)
Tú:     aprobado, 6 pm
Claude: Aprobado. A las 6 pm te aviso para publicarlo.
```

En local, el vigía corre cuando respondes: Claude registra tu respuesta en el hilo (`channel.mjs reply`) y actúa. A la hora de publicar, corre `/content-watch` (o deja la sesión abierta y pídeselo).

**Telegram, ejemplo**

```text
Bot:  Story del mar 16: 3 opciones … Responde a este mensaje con el número.
  ↳ Tú (respondiendo): 2, sin voz
Bot:  Anotado: opción 2, sale solo con música y subtítulos.
Bot:  [video] Story lista para aprobar, con voz y música. ¿Otra música? Pídela y te paso opciones.
  ↳ Tú (respondiendo): aprobado, 7 pm
Bot:  Aprobado. A las 7 pm te mando todo para publicar.
Bot:  [video + portada] Hora de publicar: súbela con este caption … Responde *publicada* cuando quede.
  ↳ Tú (respondiendo): publicada
```

Si escribes sin responder a un mensaje, el bot lo toma como un mensaje general (una pregunta, una idea, el calendario). Para escoger o aprobar una pieza, responde siempre a su mensaje.

**Slack, ejemplo**

```text
#contenido
  bot: Reel del mié 17: 3 opciones … Responde en este hilo con el número y tus correcciones.
    └ hilo · tú: la 1, pero el personaje es una paseadora
    └ hilo · bot: Anotado: opción 1. Libreto: … [voz.mp3] *sin voz*, *otra voz* o *la grabo yo*
    └ hilo · tú: la grabo yo  [nota de voz]
    └ hilo · bot: Recibí tu audio. Armo el video con tu voz.
```

### Planear el calendario y enseñarle tu gusto

La semana normal vive en `config.json → calendar`. Para fechas concretas, cualquiera del equipo le habla al vigía en el canal (en local, en el chat):

```text
Tú:  planeemos la próxima semana, con un reel extra
Bot: 8 piezas: 3 reels, 2 carruseles, 3 stories …
     lun 21 · carrusel 12:00 · educación · paseadores · clientes que no pagan
     mié 23 · reel 18:00 · producto · guarderías · rutas largas …
     Ajusten lo que quieran aquí. Cuando esté, respondan *aprobado*.
Tú:  el viernes no publiquemos, y el reel del miércoles a las 10
Bot: Cambié: mié 23 reel 10:00 · vie 25 no se publica
Tú:  aprobado
Bot: Quedó en el calendario: 7 piezas del 21 al 25.
```

- Planea un día, una semana o un mes. También sirven los cambios sueltos: "mueve el reel del 23 al 24", "agrega una story el sábado a las 10", "¿qué sale mañana?".
- Planear no produce nada por adelantado: cada pieza se investiga y se produce en su día, según lo acordado (`.content/calendar.json`).
- **Memoria:** cuando el equipo corrige, rechaza o pone una regla ("de ahora en adelante…"), el vigía anota la lección en `.content/feedback.md`, y la investigación y la producción la siguen desde ahí. Puedes editar ese archivo a mano.
- Si en el canal la gente también conversa de otras cosas, pon `channel.loose_messages: false`: el bot solo reacciona en los hilos de las piezas y los planes.

### Dos estilos de video y la story que promociona

- **`animado`** (por defecto): personas ilustradas actúan cada frase, dibujadas en código. No hay que instalar nada más. Ejemplos en `engine/historia/ejemplo-personas/` y `ejemplo-personas-story/`.
- **`realista`**: una escena 3D hecha en Blender, una sola toma de unos 16 s. Necesita Blender 5 o más nuevo, tarjeta gráfica (probado en Mac con chip Apple) y unos 30 minutos de render por video. Guía: `engine/realista/LEEME.md`.
- `config.json → video_styles`: `["animado"]`, `["realista"]` o los dos, para que se turnen de un video al siguiente. En el hilo de una pieza puedes pedir el otro.
- `config.json → promo_story: true`: en un día con carrusel o reel, la story promociona ese post (un adelanto de 10 segundos) en vez de ser otro tema. Se aprueba junto con el post y sale `promo_story_offset_min` minutos después.
- Un plan de calendario puede llevar plazo: si lo acuerdan y nadie responde a tiempo, el borrador queda aprobado como está. Con "esperen" se frena.

### Carruseles con música

Instagram no acepta audio en un carrusel de fotos subido por archivo, así que cada lámina sale también como un video de 8 segundos con el tramo siguiente de la misma pista (`con-musica/slide-01.mp4`…). A la hora de publicar te llegan esos archivos en orden. Si prefieres fotos, usa los PNG y ponle la música desde la app de Instagram.

### Programar las corridas

```bash
bash <ENGINE>/tools/schedule.sh print     # muestra qué se va a programar
bash <ENGINE>/tools/schedule.sh install   # lo instala en crontab (Mac y Linux)
bash <ENGINE>/tools/schedule.sh remove    # lo quita
```

Programa todos los días la investigación (`schedule.research`) y la producción (`publish.auto_choice_hour`), el vigía de respaldo cada `schedule.watch_every_minutes` y, con Telegram o Slack, el oyente en vivo, que despierta al vigía apenas alguien escribe. La investigación y la producción solo abren Claude si el calendario acordado trae trabajo para ese día. **¿Vienes de la 0.2?** Corre otra vez `schedule.sh install` para que las corridas sigan el calendario. El vigía programado solo abre Claude si hay algo que hacer (respuestas nuevas, un plazo vencido o una hora de publicar), así que no gasta cuando no pasa nada. El equipo tiene que estar prendido y `claude` con sesión iniciada. Los comandos de Claude se pueden cambiar en `config.json → agent`.

### Ejemplos de uso

Los comandos y las respuestas van en español porque las skills están en español.

```text
/content-research                      # investiga lo que toca hoy, según el calendario
/content-research 2026-12-18           # investiga las piezas de una fecha de producción
/content-production                    # produce todo lo escogido o lo que vence hoy
/content-production 2026-12-18-story   # produce solo esa pieza (<fecha>-<pieza>)
/content-watch                         # lee los hilos y actúa (canal local: después de responder)
/content-watch planeemos enero          # planear el calendario (o dilo en el canal)
/content-connect telegram              # conecta o cambia el canal
/content-doctor                        # revisa todo y dice cómo arreglarlo
/content-doctor no me llegan las opciones del jueves   # diagnostica un síntoma
/content-reel una story sobre clientes que preguntan precios por DM, palabra PRECIO
/content-reel un reel de 9 frases sobre reservas perdidas, solo música
```

**Respuestas en el hilo de cada pieza**

| Escribes | Qué pasa |
|---|---|
| `2` | queda escogida la opción 2 |
| `2, cambia el gancho por "¿Te pasa esto?"` | la opción 2 con tus correcciones |
| `ninguna` / `otras` | 3 opciones nuevas (hasta 2 rondas) |
| `sin voz` / `solo música` | el video sale solo con música y subtítulos, sin TTS |
| `otra voz` / `con jorge` | otra voz de Azure |
| `la grabo yo`, y luego una nota de voz o un audio | espera tu grabación y sincroniza los subtítulos; si no llega a la hora de producción, sale con la voz por defecto |
| `aprobado` / `aprobado, 6 pm` / `dale, mañana a las 9` | aprobada; a esa hora (o a `publish.default_time`) te sube al hilo lo necesario para publicar |
| `otra música` / `sin música` | te pasa pistas para escoger, o la quita |
| `reprograma a las 7` / `cancela` | cambia la hora o no la publica |
| `publicada` | la marca como publicada y la anota en `published.md` |

Si nadie escoge antes de `publish.auto_choice_hour`, se produce la opción 1. Si nadie aprueba antes de `publish.auto_publish_hour` del día, queda aprobada sola.

**El pipeline de video a mano** (`ENGINE` = la carpeta `engine/` del plugin; las skills la encuentran solas)

```bash
export CONTENT_HOME=$PWD/.content
ENGINE/historia/hacer.sh out/mi-story voz                         # voz por defecto (config.json → voice)
VOZ=jorge RATE=-4% ENGINE/historia/hacer.sh out/mi-story voz        # otra voz y velocidad
ENGINE/historia/hacer.sh out/mi-story grabada ~/nota-de-voz.m4a     # tu propia grabación
ENGINE/historia/hacer.sh out/mi-story muda                        # solo música, sin TTS
ENGINE/historia/hacer.sh out/mi-story armar                       # arma + lint + hoja de cuadros; avisa si frases o duración no cuadran con el tipo
MUSICA=pista.mp3 ENGINE/historia/hacer.sh out/mi-story render     # video final + su gemelo -sin-musica
SIN_MUSICA=1 ENGINE/historia/hacer.sh out/mi-story render         # solo voz
ENGINE/historia/hacer.sh out/mi-story portada                     # portada + portada en el cuadro 0
ENGINE/tools/music.sh preview pista.mp3 muestra.mp3 10            # muestra de 25 s desde el segundo 10
ENGINE/tools/music.sh carrusel out/mi-carrusel pista.mp3 20       # cada slide-NN.png como video con música, desde el segundo 20
python3 ENGINE/tools/content-calendar.py show                     # calendario acordado de las próximas 2 semanas
```

| Parámetro | Dónde | Por defecto |
|---|---|---|
| `"tipo"` | el `meta.json` del video | `reel` (`reel`, `reel-demo`, `story`) |
| `VOZ`, `RATE` | variable de entorno, paso `voz` | `config.json → voice`, `-8%` |
| `VOZ_SENTENCE_MS`, `VOZ_COMMA_MS` | variable de entorno, paso `voz` | `650`, `250` |
| `MUSICA`, `SIN_VOZ=1`, `SIN_MUSICA=1` | variable de entorno, paso `render` | la música es obligatoria salvo con `SIN_MUSICA=1` |
| `channel.type`, `channel.id`, `channel.chat_id` | `config.json` | `local` |
| `calendar`, `research_days`, `lead_days` | `config.json` | la semana normal, qué días se investiga y con cuántos días de anticipación cada pieza (`default`: 1) |
| `channel.loose_messages` | `config.json` | `true`: también contesta los mensajes fuera de los hilos de las piezas |
| `schedule.research`, `schedule.watch_every_minutes` | `config.json` | `16:00`, `30` |
| `publish.auto_choice_hour`, `publish.auto_publish_hour`, `publish.default_time` | `config.json` | `04:00`, `11:00`, `18:00` |
| `timezone` | `config.json` | la del equipo |
| `niches`, `vague_audience_regex` | `config.json` | los usa el lint de captions |
| `agent.allowed_tools`, `agent.watch_command` | `config.json` | herramientas de las corridas programadas y comando del oyente |

### El tipo de publicación decide la estructura

| | Reel | Story |
|---|---|---|
| Frases | 9 (círculo de la historia) | 4 |
| Duración | 30 a 40 s | 12 a 20 s |
| Narrador | tercera persona, un personaje con nombre | segunda persona, le habla a tu cliente |
| Cierre | "Comenta PALABRA y te muestro…" | "Respóndeme PALABRA y te muestro…" (las stories no se guardan ni se comentan) |

### Motor vs. marca

| En el plugin (igual para todos) | En `.content/` de cada proyecto |
|---|---|
| skills, `engine/channel` (Slack, Telegram, local, oyente), `engine/realista` (3D, Blender), `engine/historia` (plantilla y pipeline de video), `engine/tools` (voz, música, lint de captions, cronómetro de reels, programación), `engine/carrusel` | `config.json`, `brand.md`, `strategy.md`, `pains.md`, `demos.md`, `music-style.md`, `pronunciation.json`, `feedback.md`, `calendar.json`, `LEARNINGS.md`, `brand/logo.*`, `.env` (llaves, nunca en git), `state/`, `out/`, `videos/`, `logs/` |

### Requisitos

`node` ≥ 20, `ffmpeg`, `python3`. Voz: Azure AI Speech (opcional; sin llaves, los videos salen solo con música). Estilo `realista`: Blender 5 o más nuevo y Chrome (opcional). Canal: ver "Conectar el canal".

### Lo que todavía no trae

Publicación automática en Instagram por la API de Meta (hoy te avisa a la hora y publicas tú), analítica diaria, WhatsApp, Discord y Teams.

---

## Português

Uma máquina de posts para Instagram empacotada como plugin do Claude Code. Planeja o calendário com a sua equipe, pesquisa dores reais com fonte, propõe 3 opções por peça, produz carrosséis, stories e reels com música (a voz é opcional), faz QA, avisa a hora de publicar e aprende com cada correção. Você escolhe e aprova pelo **Telegram**, pelo **Slack** ou **aqui mesmo no Claude Code** (canal local).

### Instalar

```bash
claude plugin marketplace add softdev-engineering/content-posts-plugin
claude plugin install content-posts@tripii-plugins
```

### Primeiro uso (na raiz do projeto da marca)

1. `/content-setup`: entrevista você, cria `.content/` (marca, estratégia, dores, demos, música, config), conecta o canal passo a passo e, se quiser, agenda as execuções.
2. `/content-research`: 3 opções por peça, cada uma na sua thread.
3. Você escolhe na thread. `/content-watch` (ou o ouvinte ao vivo) registra a sua resposta.
4. `/content-production`: produz a opção escolhida (ou a 1 se ninguém escolher) e envia na thread para aprovação.
5. Você aprova com um horário; nessa hora o vigia envia na thread o vídeo, a capa e a legenda para você publicar.
6. `/content-reel`: o formato de vídeo, também avulso ("faça um reel sobre…").

Quando quiser:
- `/content-connect`: conecta ou troca o canal (local, Telegram, Slack) passo a passo, sem refazer a configuração da marca.
- `/content-doctor`: revisa tudo sem publicar nada (config, arquivos da marca, chaves, canal, ouvinte ao vivo, agendamento, ferramentas, voz, erros nos logs, peças travadas) e diz como corrigir cada problema.

### Conectar o canal

Escolha um em `config.json → channel.type`. O `/content-connect` acompanha você passo a passo (e o `/content-setup` usa ele); este é o mesmo guia. No final, teste:

```bash
CONTENT_HOME=.content node <ENGINE>/channel/channel.mjs test
```

**Local (nada para conectar).** `"channel": {"type": "local"}`. As opções e os vídeos aparecem no chat do Claude Code e você responde ali mesmo ("la 2", "aprobado a las 6"). Ideal para testar. Não há ouvinte ao vivo: o vigia roda quando você responde.

**Telegram (5 minutos).**
1. No Telegram abra o **@BotFather**, envie `/newbot`, dê um nome e um usuário terminado em `bot`. Cole o token em `.content/.env` como `TELEGRAM_BOT_TOKEN=...`.
2. **Só você:** abra o chat com o bot e mande "oi". **Com a equipe:** crie um grupo, adicione o bot e escreva algo; depois no @BotFather `/setprivacy` → seu bot → **Disable**, para o bot ler todas as respostas do grupo.
3. `node <ENGINE>/channel/channel.mjs telegram-chat-id` lista os chats que escreveram para o bot. Copie o id: `"channel": {"type": "telegram", "chat_id": -100123...}`.
4. Sempre **responda** (deslizar ou "Responder") à mensagem da peça, para ele saber de qual peça você fala. Áudios servem para "la grabo yo".

Limites do Telegram: bots enviam arquivos de até 50 MB e baixam até 20 MB. Se nada ler o bot por 24 horas (ouvinte desligado e computador dormindo), o Telegram descarta essas respostas: envie de novo.

**Slack (15 minutos).**
1. Em **api.slack.com/apps** → *Create New App* → *From scratch* → seu workspace.
2. *OAuth & Permissions* → *Bot Token Scopes*: `chat:write`, `files:write`, `files:read`, `channels:history`, `channels:read` (e `groups:history`, `groups:read` se o canal for privado). *Install to Workspace* e copie o token `xoxb-...` para `.content/.env` como `SLACK_BOT_TOKEN=`.
3. Para reagir na hora: *Socket Mode* → ativar → crie um token com `connections:write` e copie como `SLACK_APP_TOKEN=xapp-...`. Depois *Event Subscriptions* → ativar → *Subscribe to bot events*: `message.channels` (e `message.groups` se for privado). Reinstale o app se o Slack pedir.
4. No canal digite `/invite @seu-app`. O id do canal fica no fim de *Ver detalhes do canal* (`C0...`): `"channel": {"type": "slack", "id": "C0..."}`.

### Usar cada canal

O fluxo é o mesmo nos três: chega uma mensagem por peça com 3 opções, você responde nessa thread, chega a peça para aprovar e, na hora marcada, tudo o que precisa para publicar. O que muda é onde isso acontece e o que acorda o vigia.

| | Local | Telegram | Slack |
|---|---|---|---|
| Onde chegam as opções | no chat do Claude Code onde você rodou `/content-research` (e em `.content/state/local-channel/`) | uma mensagem do bot por peça, no seu chat com o bot ou no grupo | uma mensagem do bot por peça no canal; cada peça é uma thread |
| Como escolher ou corrigir | escreva no mesmo chat: "la 2 del carrusel, cambia el gancho" | **responda** (deslizar ou "Responder") à mensagem dessa peça | responda **dentro da thread** dessa peça |
| Vídeos e capas | caminho do arquivo no chat (abra por ali) | chegam como vídeo e foto no chat | chegam como arquivos na thread |
| A sua voz ("la grabo yo") | informe o caminho do áudio no chat | áudio respondendo à mensagem da peça | áudio ou arquivo de áudio na thread |
| Quem reage | o Claude, no mesmo chat, assim que você responde | o ouvinte ao vivo, uns 20 s depois; se estiver desligado, a próxima execução agendada | igual ao Telegram (Socket Mode); sem `SLACK_APP_TOKEN`, a execução agendada |
| Agendamento | não precisa: rode os comandos quando quiser | `schedule.sh install` | `schedule.sh install` |
| Ideal para | testar o plugin ou quem trabalha no Claude Code | dono sozinho ou equipe pequena, pelo celular | equipes que já trabalham no Slack |

**Local, exemplo de uma manhã**

```text
Você:   /content-research
Claude: Carrusel del jue 18: 3 opciones
        1. [paseadores] ¿Tu agenda no da más? · demasiados paseos
        2. [paseadores] ¿Te deben paseos? · clientes que no pagan
        3. [guarderías] ¿Caminas de más? · rutas largas
Você:   la 2, cambia el gancho por "¿Cuántos paseos te deben?"
Claude: Anotado: opción 2 con el gancho nuevo.
Você:   /content-production
Claude: Carrusel listo para aprobar: .content/out/2026-12-18/carrusel/ (5 imágenes + caption)
Você:   aprobado, 6 pm
Claude: Aprobado. A las 6 pm te aviso para publicarlo.
```

No local, o vigia roda quando você responde: o Claude registra a sua resposta na thread (`channel.mjs reply`) e age. Na hora de publicar, rode `/content-watch` (ou deixe a sessão aberta e peça).

**Exemplo no Telegram**

```text
Bot:  Story del mar 16: 3 opciones … Responde a este mensaje con el número.
  ↳ Você (respondendo): 2, sin voz
Bot:  Anotado: opción 2, sale solo con música y subtítulos.
Bot:  [vídeo] Story lista para aprobar, con voz y música. ¿Otra música? Pídela y te paso opciones.
  ↳ Você (respondendo): aprobado, 7 pm
Bot:  Aprobado. A las 7 pm te mando todo para publicar.
Bot:  [vídeo + capa] Hora de publicar: súbela con este caption … Responde *publicada* cuando quede.
  ↳ Você (respondendo): publicada
```

Se você escrever sem responder a uma mensagem, o bot entende como uma mensagem geral (uma pergunta, uma ideia, o calendário). Para escolher ou aprovar uma peça, responda sempre à mensagem dela.

**Exemplo no Slack**

```text
#conteudo
  bot: Reel del mié 17: 3 opciones … Responde en este hilo con el número y tus correcciones.
    └ thread · você: la 1, pero el personaje es una paseadora
    └ thread · bot: Anotado: opción 1. Libreto: … [voz.mp3] *sin voz*, *otra voz* o *la grabo yo*
    └ thread · você: la grabo yo  [áudio]
    └ thread · bot: Recibí tu audio. Armo el video con tu voz.
```

### Planejar o calendário e ensinar o seu gosto

A semana normal fica em `config.json → calendar`. Para datas específicas, qualquer pessoa da equipe fala com o vigia no canal (no local, no chat):

```text
Você: planeemos la próxima semana, con un reel extra
Bot:  8 piezas: 3 reels, 2 carruseles, 3 stories …
      lun 21 · carrusel 12:00 · educación · paseadores · clientes que no pagan
      mié 23 · reel 18:00 · producto · guarderías · rutas largas …
      Ajusten lo que quieran aquí. Cuando esté, respondan *aprobado*.
Você: el viernes no publiquemos, y el reel del miércoles a las 10
Bot:  Cambié: mié 23 reel 10:00 · vie 25 no se publica
Você: aprobado
Bot:  Quedó en el calendario: 7 piezas del 21 al 25.
```

- Planeje um dia, uma semana ou um mês. Mudanças avulsas também funcionam: "mueve el reel del 23 al 24", "agrega una story el sábado a las 10", "¿qué sale mañana?".
- Planejar não produz nada com antecedência: cada peça é pesquisada e produzida no seu dia, conforme o combinado (`.content/calendar.json`).
- **Memória:** quando a equipe corrige, rejeita ou define uma regra ("de ahora en adelante…"), o vigia anota a lição em `.content/feedback.md`, e a pesquisa e a produção passam a segui-la. Você pode editar esse arquivo à mão.
- Se no canal as pessoas também conversam sobre outros assuntos, use `channel.loose_messages: false`: o bot só reage nas threads das peças e dos planos.

### Dois estilos de vídeo e o story que promove

- **`animado`** (padrão): pessoas ilustradas atuam cada frase, desenhadas em código. Não precisa instalar mais nada. Exemplos em `engine/historia/ejemplo-personas/` e `ejemplo-personas-story/`.
- **`realista`**: uma cena 3D feita no Blender, uma única tomada de uns 16 s. Precisa do Blender 5 ou mais novo, placa de vídeo (testado em Mac com chip Apple) e uns 30 minutos de render por vídeo. Guia: `engine/realista/LEEME.md`.
- `config.json → video_styles`: `["animado"]`, `["realista"]` ou os dois, para alternar de um vídeo para o outro. Na thread de uma peça você pode pedir o outro.
- `config.json → promo_story: true`: em um dia com carrossel ou reel, o story promove esse post (uma prévia de 10 segundos) em vez de ser outro tema. É aprovado junto com o post e sai `promo_story_offset_min` minutos depois.
- Um plano de calendário pode ter prazo: se vocês combinarem um e ninguém responder a tempo, o rascunho fica aprovado como está. Com "esperem" ele para.

### Carrosséis com música

O Instagram não aceita áudio em um carrossel de fotos enviado por arquivo, então cada lâmina também sai como um vídeo de 8 segundos com o trecho seguinte da mesma faixa (`con-musica/slide-01.mp4`…). Na hora de publicar, você recebe esses arquivos em ordem. Se preferir fotos, use os PNG e coloque a música no app do Instagram.

### Agendar as execuções

```bash
bash <ENGINE>/tools/schedule.sh print     # mostra o que será agendado
bash <ENGINE>/tools/schedule.sh install   # instala no crontab (Mac e Linux)
bash <ENGINE>/tools/schedule.sh remove    # remove
```

Agenda todos os dias a pesquisa (`schedule.research`) e a produção (`publish.auto_choice_hour`), um vigia de reserva a cada `schedule.watch_every_minutes` e, com Telegram ou Slack, o ouvinte ao vivo, que acorda o vigia assim que alguém escreve. A pesquisa e a produção só abrem o Claude quando o calendário combinado tem trabalho para aquele dia. **Vem da 0.2?** Rode `schedule.sh install` de novo para que as execuções sigam o calendário. O vigia agendado só abre o Claude quando há algo a fazer (respostas novas, um prazo vencido ou uma hora de publicar), então não gasta quando nada acontece. O computador precisa estar ligado e o `claude` com sessão iniciada. Os comandos do Claude podem ser mudados em `config.json → agent`.

### Exemplos de uso

Os comandos e as respostas ficam em espanhol, porque as skills estão em espanhol.

```text
/content-research                      # pesquisa o que está previsto para hoje, conforme o calendário
/content-research 2026-12-18           # pesquisa as peças de uma data de produção
/content-production                    # produz tudo o que foi escolhido ou vence hoje
/content-production 2026-12-18-story   # produz só essa peça (<data>-<peça>)
/content-watch                         # lê as threads e age (canal local: depois de você responder)
/content-watch planeemos enero          # planejar o calendário (ou diga no canal)
/content-connect telegram              # conecta ou troca o canal
/content-doctor                        # revisa tudo e diz como corrigir
/content-doctor no me llegan las opciones del jueves   # diagnostica um sintoma
/content-reel una story sobre clientes que preguntan precios por DM, palabra PRECIO
/content-reel un reel de 9 frases sobre reservas perdidas, solo música
```

**Respostas na thread de cada peça**

| Você escreve | O que acontece |
|---|---|
| `2` | a opção 2 fica escolhida |
| `2, cambia el gancho por "¿Te pasa esto?"` | a opção 2 com as suas correções |
| `ninguna` / `otras` | 3 opções novas (até 2 rodadas) |
| `sin voz` / `solo música` | o vídeo sai só com música e legendas, sem TTS |
| `otra voz` / `con jorge` | outra voz do Azure |
| `la grabo yo`, e depois um áudio | espera a sua gravação e sincroniza as legendas; se não chegar até a hora da produção, sai com a voz padrão |
| `aprobado` / `aprobado, 6 pm` / `dale, mañana a las 9` | aprovada; nessa hora (ou em `publish.default_time`) envia o necessário para publicar |
| `otra música` / `sin música` | envia faixas para escolher, ou tira a música |
| `reprograma a las 7` / `cancela` | muda a hora ou não publica |
| `publicada` | marca como publicada e registra em `published.md` |

Se ninguém escolher até `publish.auto_choice_hour`, a opção 1 é produzida. Se ninguém aprovar até `publish.auto_publish_hour` do dia, ela é aprovada automaticamente.

**O pipeline de vídeo manualmente** (`ENGINE` = a pasta `engine/` do plugin; as skills a encontram sozinhas)

```bash
export CONTENT_HOME=$PWD/.content
ENGINE/historia/hacer.sh out/mi-story voz                         # voz padrão (config.json → voice)
VOZ=jorge RATE=-4% ENGINE/historia/hacer.sh out/mi-story voz        # outra voz e velocidade
ENGINE/historia/hacer.sh out/mi-story grabada ~/nota-de-voz.m4a     # a sua própria gravação
ENGINE/historia/hacer.sh out/mi-story muda                        # só música, sem TTS
ENGINE/historia/hacer.sh out/mi-story armar                       # monta + lint + folha de quadros; avisa se frases ou duração não batem com o tipo
MUSICA=pista.mp3 ENGINE/historia/hacer.sh out/mi-story render     # vídeo final + a versão -sin-musica
SIN_MUSICA=1 ENGINE/historia/hacer.sh out/mi-story render         # só voz
ENGINE/historia/hacer.sh out/mi-story portada                     # capa + capa no quadro 0
ENGINE/tools/music.sh preview pista.mp3 muestra.mp3 10            # amostra de 25 s a partir do segundo 10
ENGINE/tools/music.sh carrusel out/mi-carrusel pista.mp3 20       # cada slide-NN.png como vídeo com música, a partir do segundo 20
python3 ENGINE/tools/content-calendar.py show                     # calendário combinado das próximas 2 semanas
```

| Parâmetro | Onde | Padrão |
|---|---|---|
| `"tipo"` | o `meta.json` do vídeo | `reel` (`reel`, `reel-demo`, `story`) |
| `VOZ`, `RATE` | variável de ambiente, passo `voz` | `config.json → voice`, `-8%` |
| `VOZ_SENTENCE_MS`, `VOZ_COMMA_MS` | variável de ambiente, passo `voz` | `650`, `250` |
| `MUSICA`, `SIN_VOZ=1`, `SIN_MUSICA=1` | variável de ambiente, passo `render` | a música é obrigatória, exceto com `SIN_MUSICA=1` |
| `channel.type`, `channel.id`, `channel.chat_id` | `config.json` | `local` |
| `calendar`, `research_days`, `lead_days` | `config.json` | a semana normal, em que dias se pesquisa e com quantos dias de antecedência cada peça (`default`: 1) |
| `channel.loose_messages` | `config.json` | `true`: também responde mensagens fora das threads das peças |
| `schedule.research`, `schedule.watch_every_minutes` | `config.json` | `16:00`, `30` |
| `publish.auto_choice_hour`, `publish.auto_publish_hour`, `publish.default_time` | `config.json` | `04:00`, `11:00`, `18:00` |
| `timezone` | `config.json` | a da equipe |
| `niches`, `vague_audience_regex` | `config.json` | usados pelo lint de legendas |
| `agent.allowed_tools`, `agent.watch_command` | `config.json` | ferramentas das execuções agendadas e comando do ouvinte |

### O tipo de publicação define a estrutura

| | Reel | Story |
|---|---|---|
| Frases | 9 (círculo da história) | 4 |
| Duração | 30 a 40 s | 12 a 20 s |
| Narrador | terceira pessoa, um personagem com nome | segunda pessoa, fala com o seu cliente |
| Fechamento | "Comente PALAVRA e eu te mostro…" | "Me responda PALAVRA e eu te mostro…" (stories não podem ser salvos nem comentados) |

### Motor vs. marca

| No plugin (igual para todos) | Em `.content/` de cada projeto |
|---|---|
| skills, `engine/channel` (Slack, Telegram, local, ouvinte), `engine/realista` (3D, Blender), `engine/historia` (template e pipeline de vídeo), `engine/tools` (voz, música, lint de legendas, cronômetro de reels, agendamento), `engine/carrusel` | `config.json`, `brand.md`, `strategy.md`, `pains.md`, `demos.md`, `music-style.md`, `pronunciation.json`, `feedback.md`, `calendar.json`, `LEARNINGS.md`, `brand/logo.*`, `.env` (chaves, nunca no git), `state/`, `out/`, `videos/`, `logs/` |

### Requisitos

`node` ≥ 20, `ffmpeg`, `python3`. Voz: Azure AI Speech (opcional; sem chaves os vídeos saem só com música). Estilo `realista`: Blender 5 ou mais novo e Chrome (opcional). Canal: ver "Conectar o canal".

### Ainda não inclui

Publicação automática no Instagram pela API da Meta (hoje avisa na hora e você publica), analytics diário, WhatsApp, Discord e Teams.
