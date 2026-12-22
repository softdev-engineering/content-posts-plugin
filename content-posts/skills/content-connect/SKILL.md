---
name: content-connect
description: Conecta o cambia el canal de la máquina de posts (plugin content-posts) sin repetir la configuración de la marca. Acompaña paso a paso a conectar Telegram, Slack o el canal local, guarda las llaves en .content/.env, prueba el canal y, si cambió, ajusta la programación. Úsala cuando digan "conecta Telegram", "pásate a Slack", "cambia el canal", "el bot no responde, reconéctalo", o cuando content-setup o content-doctor lo pidan.
---

# Conectar el canal

**Idioma:** todo lo que lee el público o el equipo sale en `config.json → language` (sin dato, español). Si es `en`, lee antes `ENGINE/lang/en.md` y usa sus frases en lugar de las de esta skill.

`ENGINE` = dos carpetas arriba de esta skill. `HOME` = `$CONTENT_HOME` o `.content/` en la raíz del proyecto. Si falta `HOME/config.json`, corre primero `content-setup`. Habla en el idioma y tratamiento de `HOME/brand.md` (o en el de la persona si aún no existe).

## Reglas

- **Las llaves nunca pasan por el chat.** Pide que la persona las pegue ella misma en `HOME/.env` (dile la ruta exacta y la línea, por ejemplo `TELEGRAM_BOT_TOKEN=`), y tú solo verificas. Si igual te pega una llave en el chat, guárdala en `.env`, no la repitas y recomiéndale regenerarla si el chat se comparte.
- Crea `HOME/.env` con permisos `600` si no existe, y asegura que `.content/.env` esté en el `.gitignore` del proyecto.
- Un paso a la vez: di qué hacer, espera a que diga "listo" y verifica antes de seguir. Nada de pegar la guía entera.
- Nunca borres las llaves del canal anterior: pueden volver a él.

## 1. Cuál canal

Si no lo dijo, pregunta con estas tres opciones (recomienda según su caso):
- **Telegram:** dueño solo o equipo pequeño, desde el celular. 5 minutos.
- **Slack:** si el equipo ya trabaja en Slack. 15 minutos.
- **Local:** para probar, sin conectar nada; todo pasa en este chat.

## 2. Conectar

**Local**
1. `config.json → "channel": {"type": "local"}`.
2. Explica: las opciones salen en este chat y se responde aquí; el vigía corre cuando responde; no hace falta programar.

**Telegram**
1. "Abre Telegram, busca **@BotFather**, escribe `/newbot`, ponle un nombre y un usuario que termine en `bot`. Te va a dar un token." Si no le llega el código de activación de Telegram, el problema es de su cuenta, no del plugin: que lo resuelva en Telegram o use otro canal.
2. "Pega el token en `HOME/.env` como `TELEGRAM_BOT_TOKEN=<token>` y guarda." Verifica con `node ENGINE/channel/channel.mjs check` después del paso 4 (antes no hay chat).
3. Pregunta si es solo o en equipo:
   - Solo: "abre el chat con tu bot y mándale *hola*".
   - Equipo: "crea un grupo, agrega el bot y escribe algo. Luego en @BotFather `/setprivacy` → tu bot → *Disable*, para que lea todas las respuestas".
4. `config.json → "channel": {"type": "telegram"}` y `CONTENT_HOME=HOME node ENGINE/channel/channel.mjs telegram-chat-id`. Si sale un chat, pon su id en `channel.chat_id`. Si salen varios, pregunta cuál. Si no sale ninguno, que vuelva a escribirle al bot.
5. Recuérdale: siempre **responder** (deslizar o "Responder") al mensaje de la pieza.

**Slack**
1. "Entra a **api.slack.com/apps** → *Create New App* → *From scratch*, nómbrala y elige tu workspace."
2. "*OAuth & Permissions* → *Bot Token Scopes*: agrega `chat:write`, `files:write`, `files:read`, `channels:history`, `channels:read` (si el canal es privado, también `groups:history` y `groups:read`). Arriba, *Install to Workspace*. Copia el *Bot User OAuth Token* (`xoxb-…`) en `HOME/.env` como `SLACK_BOT_TOKEN=`."
3. Pregunta si quiere que reaccione al instante (recomendado): "*Socket Mode* → activar → crea un token con `connections:write` y pégalo como `SLACK_APP_TOKEN=` (`xapp-…`). Luego *Event Subscriptions* → activar → *Subscribe to bot events*: `message.channels` (y `message.groups` si es privado). Si Slack pide reinstalar la app, reinstálala."
4. "En el canal donde quieres las opciones, escribe `/invite @<tu app>`. Abre *Ver detalles del canal*: abajo está el id (`C0…`)." Ponlo en `config.json → "channel": {"type": "slack", "id": "C0…"}`.

## 3. Probar

1. `CONTENT_HOME=HOME node ENGINE/channel/channel.mjs check` (no publica nada). Si sale `ok: false`, el `detail` dice qué falta: corrígelo con la persona y repite.
2. Con su sí, `channel.mjs test`: manda "Máquina de posts conectada ✅". Pregúntale si le llegó.
3. Si migró desde otro canal, los hilos viejos siguen en el canal anterior: las piezas que esperan respuesta allá se atienden allá hasta cerrarse (dilo).

## 4. Programación

- Si `crontab -l` tiene corridas de este proyecto (`# content-posts <ruta>`), corre `bash ENGINE/tools/schedule.sh install` para que el oyente use el canal nuevo, y mata el oyente viejo: `pkill -f "listen.mjs --home HOME"` (el cron lo relanza en menos de 10 minutos).
- Si no hay programación y el canal no es local, ofrécela con `schedule.sh print` y, con su sí, `install`.

## 5. Cierre

Una línea con el canal, dónde llegarán las opciones y cómo se responde. Si algo quedó pendiente, dilo.
