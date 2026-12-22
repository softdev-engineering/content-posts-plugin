---
name: content-production
description: Producción de la máquina de posts (plugin content-posts). Lee en el hilo del canal (Slack, Telegram o local) la opción escogida y sus correcciones (o produce la opción 1 si nadie escogió el día de publicación), produce la pieza (carrusel PNG, story, reel o reel-demo) con demos reales y brand.md, hace QA, la sube al mismo hilo con la música ya puesta y pide aprobación. Todo video sale COMPLETO en formato historia (skill content-reel): voz y música ya mezcladas por defecto, voz opcional. Úsala en su corrida programada, cuando el equipo escoja una opción, o cuando pidan "produce el post de hoy".
---

# Producción de contenido

`ENGINE` = dos carpetas arriba de esta skill. `HOME` = `$CONTENT_HOME` o `.content/`. Idioma y tratamiento de `brand.md`. El canal siempre con `CONTENT_HOME=HOME node ENGINE/channel/channel.mjs` (Slack, Telegram o local) (ver `content-research`), nunca con un conector que escriba como una persona.

**Lee completos:** `HOME/strategy.md`, `HOME/brand.md`, `HOME/feedback.md` (cada lección vigente que aplique a producción y a esta pieza se cumple y se revisa en el QA), `HOME/LEARNINGS.md`, `HOME/demos.md`, `HOME/music-style.md`. Para videos, además la skill `content-reel` completa.

## Paso 1. Qué producir

- Con argumento (`<prod_date>-<pieza>`): solo ese estado.
- Sin argumento: los estados en `producing` (sin importar la fecha) y luego los `chosen` / `awaiting_choice` con `prod_date` ≤ hoy, el de hoy primero.
- Por estado:
  1. Lee el hilo desde `last_seen_ts`, ignora `machine: true`. Elección = número + correcciones; si se contradicen, gana el mensaje más reciente de quien decide (strategy.md).
  2. **Sin elección y `prod_date` = hoy:** produce la opción 1 tal cual. Guarda `choice: 1`, `auto_choice: true`, `final`, `status: "chosen"` y avisa en el hilo: "Nadie escogió: produzco la opción 1. Si prefieren otra, díganlo aquí antes de las <auto_publish_hour>." **Fecha pasada:** `status: "expired"` y avísalo una vez.
  3. Aplica las correcciones y vuelve a pasar brand.md y el nicho. Si una corrección rompe una regla dura (inventar un testimonio), no la apliques y dilo.
- Salida: `HOME/out/<prod_date>/<pieza>-<slug>/`. Pon `status: "producing"` y `producing_since` mientras trabajas.

## Paso 2. Producir

### Carrusel (1080x1350, PNG)
- Parte de `ENGINE/carrusel/ejemplo.html` (estructura de slides); cambia tipografía, paleta y logo por los de `brand.md` / `HOME/brand/`.
- Imágenes REALES de `demos.md` (fotogramas con `ffmpeg -ss <t> -frames:v 1` o capturas). Nada de stock.
- Exporta cada slide con Chrome headless. Escribe `caption.md` (caption + 3 a 5 hashtags + CTA). Nómbralas `slide-01.png`, `slide-02.png`…
- **El carrusel siempre lleva música.** Instagram no acepta audio en un carrusel de fotos subido por archivo, así que cada lámina sale también como video de 8 s con el tramo siguiente de la pista: `ENGINE/tools/music.sh carrusel <dir> HOME/inbox/<prod_date>/musica/1.mp3 <start_s>` → `<dir>/con-musica/slide-01.mp4`… En `delivered`: `"music_baked": 1`.

### Estilo de cada video

Antes de un reel, reel-demo o story propia lee `style` en el estado; si no lo trae, sácalo con `content-calendar.py style <prod_date> <pieza>` y guárdalo (de ahí sale el turno de la siguiente). `animado`: lo que sigue. `realista`: `ENGINE/realista/LEEME.md` completo, con `realista.sh` en vez de los pasos `armar`, `render` y `portada` de `hacer.sh`; guion de 4 frases (si `final.script` trae 9, resúmelo y avísalo). Produce esa pieza primero: son unos 30 minutos de render en tandas, en primer plano. Si no alcanza o falta Blender, hazla `animado`, cambia `style` y dilo en el hilo.

### Reel y reel-demo
Exactamente la skill `content-reel`: carpeta `HOME/videos/<prod_date>-<slug>/`, `guion.json` = el estado, voz → armar → render (con `MUSICA=` = la opción 1 ⭐, escogida ANTES) → portada. Una escena con personas por frase, en `escenas.js`, nuevas para cada guion. La demo real va dentro de un celular en las frases 7 y 8 (obligatoria en `reel-demo`). Si `final.script` no tiene la forma de 9 frases, reescríbelo sin cambiar dolor, nicho ni promesa, y dilo en el hilo.
- **Voz (los tres modos de `content-reel` §3; por defecto la de `config.json`):** TTS → `ENGINE/historia/hacer.sh <carpeta> voz` (`VOZ=<nombre>` solo si el hilo pidió otra). Grabación (`voice: "recording"`) → baja el audio con `channel.mjs download --file-id <recording_file_id>` y `hacer.sh <carpeta> grabada <audio>`. Solo música (`voice: "none"`) → `hacer.sh <carpeta> muda` (no gasta TTS) y el render sale sin voz solo.
- **Esperando grabación (`status: "awaiting_recording"`):** si el audio no ha llegado y el `prod_date` es HOY, no esperes más: produce con la voz por defecto, pon `voice_name` y avisa en el hilo que salió con esa voz y que se puede rehacer con la grabación si llega a tiempo. Si el `prod_date` es posterior, déjala esperando.
- Sin llaves de voz en `HOME/.env`: modo `muda` y dilo.
- Entrega: `reel.mp4` (= `historia-<slug>-portada.mp4`), `reel-sin-musica.mp4`, `portada.jpg`, `caption.md`. En `delivered`: `"music_baked": 1`.

### Story (1080x1920)
- Por defecto UN video `tipo: story` de `content-reel` (sección 0): 4 frases en segunda persona, 12 a 20 s, cierre "Respóndeme PALABRA", entregado como `pantalla-1.mp4` + `pantalla-1-sin-musica.mp4`. Estática (1 a 3 pantallas) solo para una pregunta escrita.
- Si hay varias pantallas, al menos una en movimiento. Estática: HTML → PNG. Con movimiento: formato historia corto (2 o 3 frases, máximo 15 s), completo con voz y música 1: `pantalla-<n>.mp4` + `pantalla-<n>-sin-musica.mp4`. Mismos tres modos de voz que el reel.
- Zona libre arriba (y<220) y abajo (y>1650). Sin stickers: la pregunta va escrita y "Respóndenos por DM".
- Cierre de story: nunca "guarda" ni "comenta": "Respóndeme PALABRA y te muestro …" con `cierreStory(...)`. Corta (2 o 3 frases) salvo que pidan la larga.

### Story de promoción (estado con `companion_story`)
Después de revisar el post y antes de entregarlo: `CONTENT_HOME=HOME python3 ENGINE/tools/promo-story.py <dir del post> HOME/out/<prod_date>/story-<slug>/ [--palabra <PALABRA>] [--enlace]` (de un carrusel, con `MUSICA=<mp3 ⭐>` delante). De un reel toma los primeros 8 s con su voz y su música; de un carrusel, las 3 primeras láminas; cierra con "Míralo completo en nuestro perfil". `--palabra` = la del cierre del reel. `--enlace` deja libre el lugar del sticker "Enlace", que se pone a mano. Mira un fotograma por tramo. En `delivered` va de segunda, con `"promo": true`. Si el post cambia, vuelve a correrlo.

### Música (toda pieza)
- La pieza sale con la 1 ⭐ ya mezclada y **las opciones no se pasan al hilo**: se guardan en local y se suben solo si piden otra música.
- 3 opciones instrumentales que cumplan `music-style.md`, con licencia comercial sin atribución (Mixkit: `curl -sL -A "Mozilla/5.0" https://mixkit.co/free-stock-music/mood/<relaxing|happy|...>/` → `https://assets.mixkit.co/music/<id>/<id>.mp3`). La recomendada ⭐ es siempre la 1 (es la que sale si nadie elige). No repitas pistas de las últimas 2 semanas. Para un carrusel, que dure al menos `start_s` + 8 s por lámina y suene pareja.
- Bájalas a `HOME/inbox/<prod_date>/musica/<n>.mp3` y corta un fragmento para oír: `ENGINE/tools/music.sh preview <mp3> <dir>/musica-<n>.mp3 <inicio_s> 25`.
- Estado: `music_options: [{n, title, artist, mood, url, file, start_s, preview, recommended}]`.

## Paso 3. QA (obligatorio)

- **Personas** (`escenas.js`): ningún brazo ni objeto tapa una cara, las manos llegan a lo que tocan, nada dibujado detrás de los subtítulos (y 250 a 480) y en cada frase alguien la actúa.
- **Formato historia** (todo video; lo de `heroIn` y `fromTo`, solo en el estilo de objetos): en `animacion.js`, ningún `fromTo` que entra desde `opacity: 0` lleva `immediateRender: false`; `heroIn` en `S[i] - .1`, `heroOut(i)` de .25 en `S[i+1] - .4`. En `voice.json`, ninguna frase con menos de 0.18 o más de 0.75 s por palabra (si pasa, corre otra vez `alinear.py` + `anclar.py` sobre el mismo audio). Un fotograma en cada `S[i] + 0.1` del mp4 final: sin escenas encimadas ni rótulos cortados. Renders de uno en uno.
- **Video completo:** mira 8 a 12 fotogramas y la transcripción: el texto coincide con el guion, subtítulos legibles y fuera de la UI de IG, la marca bien escrita, la demo correcta y nítida.
- **Imágenes:** mira cada PNG con los mismos chequeos.
- **Caption:** `CONTENT_HOME=HOME python3 ENGINE/tools/caption-lint.py <dir>/caption.md --nicho <id>` (+ `--venta` si es la de venta). `CORREGIR` se arregla siempre; `REVISAR` es criterio.
- **Nicho:** nombrado en el hook o la primera pantalla y en el caption.
- Máximo 2 vueltas de corrección; si sigue fallando, entrega y lista los problemas abiertos.

## Paso 4. Entregar

1. Sube al hilo cada archivo en orden (en un carrusel, los PNG y un solo video de muestra, `con-musica/slide-01.mp4`, para oír cómo queda) (`upload --comment "Slide 1 de 7" | "Reel" | "Pantalla 1 de 2"`). Solo la versión con música: los `*-sin-musica.mp4` quedan en local. No subas audios de música salvo que los pidan (`"Música <n>: <título> · <artista> · <clima>[ ⭐]"`). La story de promoción va después del post.
2. Un mensaje con: orden de las pantallas, CTA, caption, la música que lleva (título · artista), el estilo si es video, resultado del QA y la ruta local.
3. Un mensaje propio de aprobación: "¿La programo? Respondan 'aprobado' y, si quieren, la hora ('aprobado, 6 pm'); si quieren otra música, pídanla y les paso opciones. Sin hora sale a las <`publish_time` del estado o, si no trae, default_time>. Si nadie aprueba, a las <auto_publish_hour> del <prod_date> se publica tal como está." Con story de promoción, agrega que el aprobado vale para las dos.
4. Estado: `delivered: [{piece, dir, music_baked, promo?}]`, `status: "awaiting_approval"`, `last_seen_ts`.
5. Si aprendiste algo de la máquina (herramientas, fallas), una línea con fecha en `HOME/LEARNINGS.md`. Lo que enseñan las correcciones del equipo va en `HOME/feedback.md` con el formato de ese archivo (si el vigía no lo anotó ya).
