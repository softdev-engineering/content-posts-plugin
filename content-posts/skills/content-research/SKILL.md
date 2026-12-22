---
name: content-research
description: Investigación de la máquina de posts (plugin content-posts). Busca dolores documentados con fuente y señales del momento, y propone 3 opciones por pieza según el calendario de .content/config.json (carrusel, story, reel, reel-demo), cada pieza en su propio hilo del canal (Slack, Telegram o local) para que el equipo escoja. Úsala en su corrida programada o cuando pidan "ideas para los posts de mañana", "investiga contenido" o "propón opciones".
---

# Investigación de contenido

`ENGINE` = dos carpetas arriba de esta skill. `HOME` = `$CONTENT_HOME` o `.content/` del proyecto. Si falta `HOME/config.json`, corre primero `content-setup`. Escribe en el idioma y el tratamiento de `brand.md`.

**Lee completos antes de empezar:** `HOME/strategy.md` (manda sobre todo salvo las reglas de veracidad), `HOME/brand.md`, `HOME/pains.md`, `HOME/demos.md`, `HOME/feedback.md` (lo que el equipo ya enseñó: cada lección vigente que aplique a investigación se cumple en las 3 opciones; si no existe, cópialo de `ENGINE/kit/feedback.md`), `HOME/LEARNINGS.md`, `HOME/published.md` (créalo vacío si no existe) y, si existen, `HOME/analytics.md` y `HOME/team-ideas.md`.

## El canal (Slack, Telegram o local)

`CONTENT_HOME=HOME node ENGINE/channel/channel.mjs …` (el tipo sale de `config.json → channel.type`). Nunca uses un conector que escriba con la cuenta de una persona.
- `post [--thread <id>] --text-file <f>` → imprime el id del mensaje. Formato: `*negrita*` y `_cursiva_`.
- `upload --thread <id> --file <ruta> --comment "<texto>"`.
- `thread --thread <id> [--since <id>]` → una línea JSON por mensaje (`machine: true` = lo escribió la máquina).
- En el canal **local** los mensajes también salen en esta conversación: muéstraselos a la persona y dile que responda aquí mismo.
Si el canal falla dos veces, guarda el estado con `"thread_ts": null` y el contenido en `HOME/state/<PROD>-<PIEZA>.md`.

## Reglas duras (si una opción las rompe, no se propone)

1. **Dolor real con fuente.** Cada opción parte de un dolor de `pains.md` con fuerza alta o media. Evidencia nueva solo si abriste la fuente y la agregas a `pains.md` (URL, fecha, cita textual, nicho). Cero cifras, testimonios o tracción inventados; si falta un dato, `[X]`.
2. **Demo real.** Cada opción nombra el material exacto de `demos.md` (archivo y segundo). Si ningún material muestra la solución, la opción no va.
3. **brand.md al pie de la letra** (cómo se escribe la marca, sin rayas largas, palabras prohibidas) y un solo CTA de la escalera de permiso. Nunca DM en frío.
4. **No repetir** dolor ni hook de `published.md` ni de los `rejected` de los estados en los últimos 14 días.
5. Los nombres que aparecen como evidencia en `pains.md` nunca salen en el contenido.
6. **Nicho nombrado:** cada opción es de UN nicho de `config.json → niches`, nombrado en el hook o la primera pantalla y en el caption. Nunca el público a secas.

## Paso 0. Qué fechas y piezas

`CONTENT_HOME=HOME python3 ENGINE/tools/content-calendar.py` `due` lista las piezas que tocan hoy (`date`, `piece` y, si el equipo las acordó, `time`, `pillar`, `niche`, `theme`, `note`; en videos, `style`). Si sale vacío, no hay nada que investigar: termina. Si te llaman a mano con una fecha, usa `content-calendar.py pieces <fecha>`. Un `theme`, `niche` o `pillar` acordado es obligatorio en las 3 opciones (si el tema no tiene dolor con fuente, búscala primero; si no aparece, dilo en el hilo y propón lo más cercano). **Cada pieza lleva su propio hilo, su propio estado y sus 3 opciones.** Si ya existe `HOME/state/<PROD>-<PIEZA>.json`, esa pieza no se vuelve a investigar. Sin pilar acordado, el pilar y el CTA de cada día salen de la tabla de calendario de `strategy.md`; solo la pieza de venta de la semana pide la prueba o la compra.

**Story de promoción** (`config.json → promo_story: true`): si el post trae `with_story`, la story de ese día lo promociona. No le armes opciones ni hilo: va en el hilo del post, se aprueba con él y sale minutos después. Solo una story con `"promo": false` en el calendario se investiga aparte.

## Paso 1. Señales

- Qué está funcionando (`analytics.md`, sección de aprendizajes): úsalo en al menos una opción.
- Búsqueda web del momento del sector y del país de la marca: 1 a 3 señales con fuente abierta.
- El nicho con menos evidencia tiene prioridad: busca dolores nuevos (foros, reseñas, prensa del gremio, comunidades) y agrégalos a `pains.md`.
- `team-ideas.md`: temas que pidió el equipo; primero, con las mismas reglas. Borra la línea del que uses.

## Paso 2. Tres opciones por pieza

Con al menos dos nichos distintos si hay material para ambos, cada una con un dolor distinto y un formato narrativo distinto (así funciona, antes vs. después, 3 cosas, error común, tutorial, pregunta). Cada opción:
- **Pieza, pilar y formato narrativo.**
- **Problema → solución → beneficio**, explícitos. Nunca arranques por la funcionalidad.
- **Nicho** y cómo se nombra. **Dolor:** id + frase + 1 fuente (link).
- **Hook** de menos de 10 palabras (varía la palanca).
- **Ángulo** en 2 líneas: qué aprende el cliente y cómo entra la marca (aliada, no heroína).
- **Demo:** archivo exacto + momento. **CTA:** uno.
- **Carrusel:** texto de cada slide (5 a 8).
- **Reel / reel-demo:** el **libreto en formato historia** de la skill `content-reel` (9 frases, 75 a 95 palabras, solo lo hablado, cierre "Comenta PALABRA y te muestro…"), la **palabra clave**, el **gancho en pregunta de la portada** y el **plan de pantalla** (por frase, la escena actuada por personas ilustradas: quién sale, dónde está, qué hace y qué cara pone; el producto dentro de un celular en las frases 7 y 8). Cronométralo: frases en un archivo y `python3 ENGINE/tools/reel-beats.py <archivo>`; si dice `REVISAR`, reescribe. Pon la duración estimada.
- **Si `style` es `realista`:** libreto de 4 frases, 25 a 40 palabras, 12 a 18 s, sin personaje con nombre, y el plan de pantalla dice qué objeto real cuenta cada frase y qué cambia (luz, algo que cae, una pantalla que se prende), nunca personas. Guía: `ENGINE/realista/LEEME.md`. La duración que pide `reel-beats.py` no aplica.
- **Story:** por defecto un video `tipo: story` de `content-reel`: 4 frases en segunda persona (situación y problema · golpe · "Con <marca>, …" + beneficio · "Respóndeme PALABRA y te muestro …"), 12 a 20 s. Nunca "guarda" ni "comenta". Estática (1 a 3 pantallas) solo para una pregunta escrita. Sin stickers (la API de Meta no los pone): la pregunta va escrita con opciones numeradas y "Respóndenos por DM".

## Paso 3. Publicar en el canal

Un hilo por pieza (carrusel, reel/reel-demo, story):
1. Mensaje principal: `<Pieza> del <día> <PROD>[ a las <time>]: 3 opciones` + una línea por opción (`1. [<nicho>] <hook> · <dolor>`) + "Responde en este hilo con el número y tus correcciones." En reel/reel-demo/story con movimiento agrega: "Sale completo con voz y música. Si nadie escoge, a las <auto_choice_hour> del <PROD> produzco la opción 1. *sin voz* lo deja solo con música y textos; *la grabo yo* espera tu audio (si no llega a tiempo, sale con la voz por defecto)." Si `video_styles` trae los dos estilos, di cuál toca: "Estilo: realista (3D). Si lo prefieren animado con personas, díganlo aquí." (o al revés). Si trae `with_story`: "La story del día lo promociona con un adelanto de unos 10 s; se aprueba con él, aquí mismo."
2. En el hilo, un mensaje por opción con todo el detalle.
3. En el primer hilo de la corrida, un mensaje con las señales y sus fuentes.

## Paso 4. Estado

`HOME/state/<PROD>-<PIEZA>.json`:
```json
{ "prod_date": "<PROD>", "piece": "<carrusel|reel|reel-demo|story>", "research_date": "<HOY>",
  "publish_time": "<time acordado, o null>", "style": "<el que trajo due, solo en videos>",
  "companion_story": "<with_story tal cual, solo si vino>", "plan": "<id del plan, o null>",
  "channel": "<config.channel.type>", "thread_ts": "<ts>", "status": "awaiting_choice",
  "last_seen_ts": "<ts del último mensaje>", "regen_count": 0, "rejected": [],
  "options": [ { "n": 1, "format": "<pieza>", "niche": "<id>", "pain": "<id>", "hook": "...", "demo": "...",
                 "cta": "...", "slides": [] , "script": [], "keyword": "", "cover_hook": "", "screen_plan": [], "story": [] } ] }
```
Crea `HOME/inbox/<PROD>/` vacío. No toques `published.md`. Nunca publiques una opción incompleta para cumplir.
