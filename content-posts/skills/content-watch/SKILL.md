---
name: content-watch
description: Vigía de la máquina de posts (plugin content-posts). Lee las respuestas nuevas en el hilo de cada pieza (Slack, Telegram o canal local) y actúa: registra la opción escogida con sus correcciones, genera 3 opciones nuevas si rechazan todas, atiende la voz (sin voz, otra voz, "la grabo yo" o una nota de voz), registra aprobaciones con su hora, aplica el plazo por defecto y avisa en el hilo cuando llega la hora de publicar. Lo despierta el oyente en vivo (listen.mjs) o una corrida programada; en el canal local, úsala apenas la persona responda en el chat. Si no hay nada nuevo, no hace nada.
---

# Vigía de hilos

`ENGINE` = dos carpetas arriba de esta skill. `HOME` = `$CONTENT_HOME` o `.content/`. Corrida corta, desatendida, en el idioma y tratamiento de `HOME/brand.md`. Las rutas de los estados (`delivered`, `cover`, `voice_dir`) son relativas a `HOME`.

## El canal

Todo pasa por `CONTENT_HOME=HOME node ENGINE/channel/channel.mjs` (el tipo sale de `config.json → channel.type`). Nunca uses un conector que escriba con la cuenta de una persona.
- Escribir: texto en un archivo temporal y `channel.mjs post --thread <thread_ts> --text-file <archivo>` (imprime el id).
- Subir un archivo: `channel.mjs upload --thread <thread_ts> --file <ruta> --comment "<texto>"`.
- Leer: `channel.mjs thread --thread <thread_ts> --since <last_seen_ts>`: una línea JSON por mensaje (`ts`, `machine`, `text`, `files`). Solo cuentan los de `machine: false`.
- Bajar un archivo (nota de voz): `channel.mjs download --file-id <id> --out <ruta>`.
- **Canal local:** la persona responde en el chat de Claude Code. Antes de correr esta skill, registra su respuesta en el hilo que corresponda con `channel.mjs reply --thread <thread_ts> --text "<lo que dijo>"` (o `--file <ruta>` si pasó un audio), y muéstrale en el chat lo que publiques.
- Formato: `*negrita*` y `_cursiva_` funcionan en Slack y Telegram; nada más elaborado.
Si el canal falla dos veces, termina sin cambiar el estado.

## Paso 1. Qué hilos mirar

Cada `HOME/state/<prod_date>-<pieza>.json` es UN hilo de UNA pieza; lo que se dice en uno no se aplica a otro. Atiende los que tienen `thread_ts` y `status` en: `awaiting_choice` (paso 3), `chosen` / `awaiting_recording` / `producing` (paso 4), `awaiting_approval` / `approved` / `scheduled` (paso 5). Después, siempre, el paso 6 (plazos y horas de publicar).

## Paso 2. Leer solo lo nuevo

`thread --since <last_seen_ts>` (sin `--since` si no existe). Sin mensajes nuevos de personas: siguiente hilo. Al terminar con un hilo, guarda `last_seen_ts` = id del último mensaje leído o publicado.

## Paso 3. Esperando elección

Decide una sola cosa con los mensajes nuevos juntos (si hay conflicto, gana el más reciente):
- **Elección** ("la 2", "me quedo con la del asistente"), con o sin correcciones:
  1. Aplica las correcciones respetando `brand.md` y `strategy.md` (marca bien escrita, sin cifras inventadas, un CTA). Si una corrección rompe una regla, no la apliques y explica por qué.
  2. Estado: `status: "chosen"`, `choice`, `corrections`, `final` (la opción corregida).
  3. Responde "Anotado: opción <n>" + resumen de cambios.
  4. Si es video (`reel`, `reel-demo`, `story` en movimiento): publica en el hilo el libreto final (solo lo hablado, con la estructura del tipo según `content-reel` §0) y, si el modo de voz es TTS, genera la voz con `ENGINE/historia/hacer.sh <carpeta> voz` y súbela ("Voz del video, <duración> s. *sin voz* lo deja solo con música; *la grabo yo* espera tu audio; *otra voz* cambia la voz.").
  5. Si el `prod_date` es hoy o ya pasó y la hora de producción (`publish.auto_choice_hour`) ya pasó, produce la pieza ahora siguiendo la skill `content-production` para ese estado.
- **Rechazo** ("ninguna", "otras", "no me gusta"): guarda en `rejected` dolores, hooks y el motivo. Si `regen_count` ya es 2, pregunta qué tema quieren y para. Si no, genera 3 opciones nuevas con `content-research` (misma pieza y fecha, sin repetir nada de `rejected`), publícalas en el MISMO hilo ("Ronda <n>: 3 opciones nuevas, teniendo en cuenta que <motivo>"), reemplaza `options`, suma 1 a `regen_count` y deja `awaiting_choice`.
- **Conversación:** responde solo una pregunta directa que puedas contestar con el estado.
- Si no sabes si es elección o rechazo, pregunta en una línea y no cambies el estado.

## Paso 4. Video escogido: voz

Los tres modos de `content-reel` §3; por defecto la voz de `config.json → voice`.
- **"sin voz" / "solo música":** `voice: "none"`; responde "Listo, sale solo con música y subtítulos."
- **"otra voz" / "con <nombre>":** `voice_name`, regenera con `VOZ=<nombre> hacer.sh <carpeta> voz` y sube la nueva.
- **"la grabo yo" sin audio:** `voice: "recording"`, `status: "awaiting_recording"`; responde "Te espero el audio aquí, con una pausa corta entre frases. Si no llega antes de la producción del <prod_date>, sale con la voz por defecto."
- **Llega un audio** (nota de voz, m4a, mp3, wav, ogg, mp4): `voice: "recording"`, `recording_file_id`; bájalo y, si la pieza ya se puede producir, prodúcela con `hacer.sh <carpeta> grabada <audio>` siguiendo `content-production`. Responde "Recibí tu audio. Armo el video con tu voz y lo subo aquí."
- **Si ya está `producing`**: no lances otra producción; anota el cambio en el estado y dilo.

## Paso 5. Aprobación y publicación

Con `awaiting_approval`, clasifica:
- **Aprobación** ("aprobado", "dale", "publícala", 👍), con hora o sin ella ("aprobado, 6 pm", "mañana a las 9") y música ("música 2", "sin música"):
  1. `publish.at` en la zona horaria de `config.json` (`YYYY-MM-DD HH:MM`): la hora pedida, o el `prod_date` a `publish.default_time`; si ya pasó, la próxima a esa hora. "Mediodía" = 12:00, "en la tarde" = 15:00, "en la noche" = 19:00.
  2. `status: "approved"`, `publish.music`, `publish.approved_ts`.
  3. Responde "Aprobado. Te aviso aquí el <día> a las <hora> para publicarla." (esta versión no publica sola en Instagram).
- **Cambios:** agrégalos a `corrections`, `status: "chosen"` y di que se corrigen en la próxima producción.
- **No publicar:** `status: "done"`.
Con `approved` o `scheduled`: "reprograma a <hora>" cambia `publish.at`; "cancela" pone `done`; "publicada" / "ya la subí" pone `status: "published"`, `published_at` y agrega una línea a `HOME/published.md` (fecha, pieza, hook, enlace si lo dan).

## Paso 6. Plazos y horas (siempre, aunque no haya mensajes)

Hora actual en la zona de `config.json`.
- **Plazo de aprobación:** un estado del `prod_date` de hoy en `awaiting_approval` cuando ya pasó `publish.auto_publish_hour` queda aprobado por plazo: `status: "approved"`, `publish.auto: true`, `publish.at` = ahora, música 1. Escribe "Nadie la aprobó antes de las <hora>: queda aprobada con la música 1."
- **Hora de publicar:** un estado `approved` con `publish.at` ya alcanzado: sube al hilo el archivo final (`delivered`), el caption completo y la portada, con "Hora de publicar: súbela a Instagram con este caption. Responde *publicada* cuando quede." Pon `status: "scheduled"`, `publish.reminded_at`. No lo repitas si ya existe `reminded_at`.

## Si algo falla

Sin canal, no cambies estados. Nunca regeneres dos veces por el mismo rechazo (para eso está `last_seen_ts`).
