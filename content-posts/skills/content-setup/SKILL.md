---
name: content-setup
description: Prepara un proyecto para la máquina de posts (plugin content-posts). Entrevista al dueño de la marca y crea .content/ con config.json, brand.md, strategy.md, pains.md, demos.md, music-style.md, pronunciation.json y LEARNINGS.md, instala la voz (Azure), conecta el canal (Slack, Telegram o local, paso a paso) y deja programadas las corridas. Úsala la primera vez, cuando alguien diga "configura el contenido de mi marca", o cuando otra skill del plugin no encuentre .content/config.json.
---

# Configurar la máquina de posts

`ENGINE` = la carpeta dos niveles arriba de esta skill (el plugin). `HOME` = `.content/` en la raíz del proyecto (o `$CONTENT_HOME` si está definido). Todo lo de la marca vive en HOME. El motor nunca se edita por marca.

Lo que hace que el contenido salga bien no son las skills: son estos archivos. Llénalos con el dueño, no con suposiciones. Si una respuesta falta, deja `<pendiente>` y dilo al final.

## 1. Copia el kit

```bash
mkdir -p .content/brand .content/state .content/out .content/videos .content/inbox
cp -n "$ENGINE"/kit/*.md "$ENGINE"/kit/config.json "$ENGINE"/kit/pronunciation.json .content/
cp -n "$ENGINE"/kit/env.example .content/.env
grep -qxF '.content/.env' .gitignore 2>/dev/null || echo '.content/.env' >> .gitignore
```

## 2. Entrevista (una ronda, máximo 8 preguntas; lo que puedas sacar de su web o redes, sácalo tú)

1. Marca: nombre exacto como se escribe, dominio, cuenta de Instagram, idioma y tratamiento (tuteo/usted).
2. Qué vende y a quién. Uno o dos nichos concretos (nunca "negocios" a secas). Para cada nicho, las palabras con que se nombra.
3. Objetivo de 90 días y qué es "venta" para ellos (prueba gratis, cita, compra).
4. Colores, tipografía y logo (pide el archivo). Qué nunca quieren ver.
5. Reglas duras propias (palabras prohibidas, temas vetados, legales).
6. Material real del producto: capturas y videos cortos de pantalla (9:16 para reel/story, 4:5 para carrusel). Sin demo no hay pieza.
7. Calendario: qué días y qué piezas (por defecto el de strategy.md).
8. Dónde se escoge y se aprueba: **Telegram** (lo más fácil: un chat con un bot, o un grupo del equipo), **Slack** (si el equipo ya lo usa) o **local** (en este chat, para probar, sin nada que conectar). Voz de los videos (por defecto Valeria, es-MX) y cómo se pronuncia la marca.

## 3. Escribe los archivos

- `config.json`: brand_name, brand_url, instagram_handle, language, serie, voice, colors (rosado = lo clave, ink = fondo), `spoken_display` (cómo se dice → cómo se muestra, p. ej. "marca punto co" → "marca.co"), `heard_as` (cómo lo oye Whisper → cómo se escribe), `niches` (id → regex de palabras del nicho), `vague_audience_regex` (el público a secas que no debe salir), `channel` (`type` y `id` o `chat_id`), calendar, publish, `schedule.research`.
- `brand.md`, `strategy.md`: con sus respuestas, en su tono.
- `pains.md`: investiga 5 a 10 dolores con fuente ABIERTA (foros, reseñas, prensa del gremio, comunidades), cita textual, fecha y nicho. Nada inventado.
- `demos.md`: inventario del material que te dieron, con qué muestra cada segundo.
- `pronunciation.json`: la marca escrita y como debe sonar.
- Logo en `.content/brand/logo.svg|png`; fuente opcional en `.content/brand/font.ttf`.

## 4. Herramientas

- Voz (opcional, Azure AI Speech): `python3 -m venv .content/.venv && .content/.venv/bin/pip install azure-cognitiveservices-speech` y llaves en `.content/.env`. Sin llaves, los videos salen sin voz (`SIN_VOZ=1`) y con música.
- Video: `node` ≥ 20, `ffmpeg`, y `npx hyperframes` (lo baja solo la primera vez).

## 5. Conectar el canal (acompaña cada paso; no pidas solo el token)

La guía con capturas está en el README del plugin, sección "Conectar el canal". Al terminar, prueba con `CONTENT_HOME=.content node "$ENGINE/channel/channel.mjs" test`.
- **Local:** `"channel": {"type": "local"}`. Nada más. Las opciones salen en este chat y la persona responde aquí.
- **Telegram:**
  1. En Telegram, abre @BotFather → `/newbot` → nombre y usuario (termina en `bot`). Copia el token a `.content/.env` como `TELEGRAM_BOT_TOKEN=`.
  2. Solo tú: abre el chat con tu bot y mándale "hola". Equipo: crea un grupo, agrega el bot y escribe algo; en @BotFather `/setprivacy` → el bot → `Disable`, para que lea todas las respuestas del grupo.
  3. `channel.mjs telegram-chat-id` lista los chats; pon el id en `"channel": {"type": "telegram", "chat_id": <id>}`.
- **Slack:**
  1. api.slack.com/apps → *Create New App* → *From scratch*, en su workspace.
  2. *OAuth & Permissions* → Bot Token Scopes: `chat:write`, `files:write`, `files:read`, `channels:history` (y `groups:history` si el canal es privado). *Install to Workspace* y copia el `xoxb-…` como `SLACK_BOT_TOKEN=`.
  3. Para el vigía en vivo: *Socket Mode* → activar → crea un token con `connections:write` y cópialo como `SLACK_APP_TOKEN=` (`xapp-…`). *Event Subscriptions* → activar → Subscribe to bot events: `message.channels` (y `message.groups` si es privado). Reinstala la app si lo pide.
  4. En el canal: `/invite @<tu app>`. El id del canal está en *Ver detalles del canal*, abajo (`C0…`): `"channel": {"type": "slack", "id": "C0…"}`.

## 6. Programar

`bash "$ENGINE/tools/schedule.sh" print` muestra las corridas (investigación, producción, vigía de respaldo y, con Slack o Telegram, el oyente en vivo). Con el sí de la persona, `schedule.sh install`. Explícale que el equipo tiene que estar prendido a esas horas y que `claude` debe tener la sesión iniciada. En local no hace falta programar nada.

## 7. Cierre

Muestra al dueño un resumen de una pantalla: nichos, pilares, calendario, dolores encontrados con su fuente, demos disponibles y lo que quedó `<pendiente>`. Siguiente paso: la skill `content-research`.
