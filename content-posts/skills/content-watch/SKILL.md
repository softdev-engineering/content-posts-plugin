---
name: content-watch
description: Vigía de la máquina de posts (plugin content-posts). Lee las respuestas nuevas en el hilo de cada pieza (Slack, Telegram o canal local) y actúa: registra la opción escogida con sus correcciones, genera 3 opciones nuevas si rechazan todas, atiende la voz (sin voz, otra voz, "la grabo yo" o una nota de voz), registra aprobaciones con su hora, aplica el plazo por defecto y avisa en el hilo cuando llega la hora de publicar. También conversa con cualquiera que escriba suelto en el canal, planea con el equipo el calendario de publicaciones (un día, una semana, un mes) y aprende de cada corrección en feedback.md. Úsala cuando digan "planeemos la próxima semana", "¿qué sale mañana?", "el viernes no publiquemos" o "mueve el reel al jueves". Lo despierta el oyente en vivo (listen.mjs) o una corrida programada; en el canal local, úsala apenas la persona responda en el chat. Si no hay nada nuevo, no hace nada.
---

# Vigía de hilos

`ENGINE` = dos carpetas arriba de esta skill. `HOME` = `$CONTENT_HOME` o `.content/`. Corrida corta, desatendida, en el idioma y tratamiento de `HOME/brand.md`. Las rutas de los estados (`delivered`, `cover`, `voice_dir`) son relativas a `HOME`.

## El canal

Todo pasa por `CONTENT_HOME=HOME node ENGINE/channel/channel.mjs` (el tipo sale de `config.json → channel.type`). Nunca uses un conector que escriba con la cuenta de una persona.
- Escribir: texto en un archivo temporal y `channel.mjs post --thread <thread_ts> --text-file <archivo>` (imprime el id).
- Subir un archivo: `channel.mjs upload --thread <thread_ts> --file <ruta> --comment "<texto>"`.
- Leer: `channel.mjs thread --thread <thread_ts> --since <last_seen_ts>`: una línea JSON por mensaje (`ts`, `machine`, `text`, `files`). Solo cuentan los de `machine: false`.
- Mensajes sueltos (los que no son del hilo de una pieza o un plan abiertos): `channel.mjs inbox` (una línea JSON por mensaje, con `thread`); cuando los atiendas, `channel.mjs inbox --done <ts del último>`.
- Bajar un archivo (nota de voz): `channel.mjs download --file-id <id> --out <ruta>`.
- **Canal local:** la persona responde en el chat de Claude Code. Antes de correr esta skill, registra su respuesta en el hilo que corresponda con `channel.mjs reply --thread <thread_ts> --text "<lo que dijo>"` (o `--file <ruta>` si pasó un audio), y muéstrale en el chat lo que publiques.
- Formato: `*negrita*` y `_cursiva_` funcionan en Slack y Telegram; nada más elaborado.
Si el canal falla dos veces, termina sin cambiar el estado.

## Paso 1. Qué hilos mirar

`HOME/feedback.md` (lo que el equipo ya enseñó; si no existe, cópialo de `ENGINE/kit/feedback.md`) se lee siempre que vayas a corregir, regenerar, planear o responder sobre el contenido.

Cada `HOME/state/<prod_date>-<pieza>.json` es UN hilo de UNA pieza; lo que se dice en uno no se aplica a otro. Atiende los que tienen `thread_ts` y `status` en: `awaiting_choice` (paso 3), `chosen` / `awaiting_recording` / `producing` (paso 4), `awaiting_approval` / `approved` / `scheduled` (paso 5), `plan_draft` (un plan de calendario, paso 7). Después, siempre, el paso 6 (plazos y horas de publicar) y el paso 7 (mensajes sueltos y calendario); al cerrar cada hilo, el paso 8 (aprender).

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
- **"hazla realista" / "mejor animada"** (cualquier video): `style` en el estado y ajusta el libreto a ese estilo (`content-reel`); responde en una línea.
- **Si ya está `producing`**: no lances otra producción; anota el cambio en el estado y dilo.

## Paso 5. Aprobación y publicación

Con `awaiting_approval`, clasifica:
- **Aprobación** ("aprobado", "dale", "publícala", 👍), con hora o sin ella ("aprobado, 6 pm", "mañana a las 9") y música ("música 2", "sin música"):
  1. `publish.at` en la zona horaria de `config.json` (`YYYY-MM-DD HH:MM`): la hora pedida; si no, el `prod_date` a la `publish_time` del estado (la acordada en el calendario) o a `publish.default_time`; si ya pasó, la próxima a esa hora. "Mediodía" = 12:00, "en la tarde" = 15:00, "en la noche" = 19:00.
  2. `status: "approved"`, `publish.music`, `publish.approved_ts`.
  3. Responde "Aprobado. Te aviso aquí el <día> a las <hora> para publicarla." (esta versión no publica sola en Instagram).
- **"otra música" / "pásame opciones":** sube los `musica-<n>.mp3` que quedaron en `music_options` (o busca 3 nuevas si ya las vieron) y espera el número. No cuenta como aprobación.
- **Cambios:** agrégalos a `corrections`, `status: "chosen"` y di que se corrigen en la próxima producción.
- **No publicar:** `status: "done"`.
Con `approved` o `scheduled`: "reprograma a <hora>" cambia `publish.at`; "cancela" pone `done`; "publicada" / "ya la subí" pone `status: "published"`, `published_at` y agrega una línea a `HOME/published.md` (fecha, pieza, hook, enlace si lo dan).

## Paso 6. Plazos y horas (siempre, aunque no haya mensajes)

Hora actual en la zona de `config.json`.
- **Plazo de aprobación:** un estado del `prod_date` de hoy en `awaiting_approval` cuando ya pasó `publish.auto_publish_hour` queda aprobado por plazo: `status: "approved"`, `publish.auto: true`, `publish.at` = la `publish_time` del estado si todavía no llega, o ahora, música 1. Escribe "Nadie la aprobó antes de las <hora>: queda aprobada con la música 1."
- **Story de promoción** (`delivered` con `promo: true`): se aprueba, se cambia y se cancela con su post. Súbela en el mismo aviso, después del post, con "Esta story va <promo_story_offset_min> minutos después del post".
- **Hora de publicar:** un estado `approved` con `publish.at` ya alcanzado: sube al hilo el archivo final (`delivered`), el caption completo y la portada. **La música escogida va dentro del archivo:** si `publish.music` no es la `music_baked`, primero móntala sobre la versión sin música (video: `ENGINE/tools/music.sh mix <pieza>-sin-musica.mp4 <mp3> <pieza>.mp4 <start_s>`, con `--voz` si lleva voz; carrusel: `ENGINE/tools/music.sh carrusel <dir> <mp3> <start_s>`). En un carrusel sube las láminas en video de `con-musica/`, en orden, y agrega: "Súbelas en este orden: cada lámina trae su tramo de la canción. Si prefieres fotos, usa los PNG y ponle la música desde la app de Instagram." Si pidieron sin música, sube los PNG. Cierra con "Hora de publicar: súbela a Instagram con este caption. Responde *publicada* cuando quede." Pon `status: "scheduled"`, `publish.reminded_at`. No lo repitas si ya existe `reminded_at`.

## Paso 7. Mensajes sueltos y calendario

`channel.mjs inbox` trae lo que escribieron sin responder a una pieza. Contesta en su hilo (`post --thread <thread>`), corto, una sola respuesta por hilo, y luego `inbox --done <ts>`. Si hablan entre ellos y no te piden nada, no contestes, pero dalo por atendido. En el canal local la persona lo dice en el chat: atiéndelo igual y contesta ahí.
- **Pregunta** ("¿qué sale mañana?", "¿cómo va el reel?"): contéstala con los estados, el calendario, `published.md` y `analytics.md`. Sin inventar cifras.
- **Elección o corrección de una pieza** ("la story de mañana, la 2"): si es claro cuál, aplícala como si la hubieran escrito en su hilo (pasos 3 y 4). Si caben varias, pregunta.
- **Aprobar, publicar o cancelar** suelto no vale: di cuál pieza espera y que se aprueba en su hilo.
- **Idea nueva:** a `HOME/team-ideas.md` con la fecha; si es para un día concreto, además como `theme` de esa pieza en el calendario.
- **Regla general** ("de ahora en adelante…"): paso 8, y confirma en una línea qué cambia.
- **Calendario:** lo que sigue. Cualquiera del canal puede pedirlo.

El calendario se maneja SOLO con `CONTENT_HOME=HOME python3 ENGINE/tools/content-calendar.py` (nunca edites `calendar.json` a mano). Un día acordado manda; los demás siguen la semana normal de `config.json`. Planear no produce nada por adelantado: la investigación y la producción siguen día a día y toman de ahí qué sale.
- **Ver:** `show [DESDE] [HASTA]`, y di qué días ya tienen hilo.
- **Ajuste suelto** ("el viernes no publiquemos", "mueve el reel del 23 al 24", "agrega una story el sábado a las 10"): `set <fecha> <archivo.json>` con TODAS las piezas de ese día (`[]` = no se publica), o `reset <fecha>` para volver a la semana normal. Queda acordado: contesta cómo quedó.
- **Plan de un periodo** ("planeemos enero", "armemos la próxima semana con más reels"):
  1. Borrador con `strategy.md`, `feedback.md`, `analytics.md`, `team-ideas.md`, `pains.md` y lo que pidieron. Por día: piezas, `time`, `pillar`, `niche` y un `theme` corto (un dolor o una dirección; las 3 opciones salen después, en la investigación). Una sola pieza de venta por semana, nichos alternados, sin repetir tema en 14 días y máximo 2 piezas por día salvo que pidan más.
  2. Publícalo en el hilo del pedido: un resumen (piezas por formato, pilares, nichos) y la lista por día. Guarda primero el plan (punto 3) y corre `content-calendar.py check <archivo>`: de ahí salen los totales y los días de la semana, nunca a ojo; arregla los PROBLEMAS antes de publicarlo. Cierra con "Ajusten lo que quieran aquí (día, formato, hora o tema). Cuando esté, respondan *aprobado* y queda en el calendario." Si acuerdan un plazo ("si nadie dice nada, el jueves a las 3 queda"), guárdalo en `deadline` y dilo en el mensaje. Avisa si hay festivos en el rango.
  3. Guarda `HOME/state/plan-<inicio>-<fin>.json`: `{"kind": "plan", "status": "plan_draft", "thread_ts", "last_seen_ts", "requested_by", "range": [inicio, fin], "deadline": "<YYYY-MM-DDTHH:MM, solo si hay plazo>", "days": {"<fecha>": [piezas]}}`.
  4. Con respuestas nuevas en un `plan_draft`: si piden cambios, aplícalos a `days` y publica SOLO los días que cambiaron; si lo aprueban, `apply <archivo>` con `{"plan", "agreed_by", "days"}`, `status: "plan_agreed"` y "Quedó en el calendario: <n> piezas del <inicio> al <fin>."; si lo descartan, `plan_discarded`; si piden esperar, `hold: true`.
  5. **Plazo vencido** (`plan_draft` con `deadline` pasado y sin `hold`): atiende primero lo que hayan escrito; si nadie lo está discutiendo, aplícalo con `agreed_by: "plazo"`, `status: "plan_agreed"`, y di en el hilo que quedó aprobado por plazo y que todavía pueden cambiar un día ahí mismo.
- **Choques con lo que ya está en marcha:** si quitas o mueves una pieza que ya tiene estado, mira su `status`. `approved`, `scheduled` o `published`: no la toques y dilo (se reprograma en su hilo). Cualquier otro: `status: "done"`, `cancelled_by: "calendario"` y avisa en su hilo. Si agregas una pieza cuyo turno de investigación ya pasó, sigue `content-research` para ella ahora mismo.

## Paso 8. Aprender de lo que dice el equipo

Al terminar con cada hilo, pregúntate si lo que dijeron sirve para las próximas piezas: correcciones al escoger, el motivo de un rechazo, cambios al aprobar, voz o música rechazada, reglas generales. Si sí, escríbelo en `HOME/feedback.md` con el formato de ese archivo: regla en positivo y accionable, a qué aplica, la pieza y una cita corta, sin nombres de personas. Sube `visto` si ya existía y reemplaza la que contradiga. Un cambio puntual o una aprobación sin cambios no es lección. No anuncies cada lección; solo confirma las reglas generales.

## Si algo falla

Sin canal, no cambies estados. Nunca regeneres dos veces por el mismo rechazo (para eso está `last_seen_ts`).
