---
name: content-setup
description: Prepara un proyecto para la máquina de posts (plugin content-posts). Entrevista al dueño de la marca y crea .content/ con config.json, brand.md, strategy.md, pains.md, demos.md, music-style.md, pronunciation.json, feedback.md y LEARNINGS.md, instala la voz (Azure), conecta el canal con content-connect, deja programadas las corridas y revisa todo con content-doctor. Úsala la primera vez, cuando alguien diga "configura el contenido de mi marca", o cuando otra skill del plugin no encuentre .content/config.json.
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
7. Calendario: la semana normal, qué días y qué piezas (por defecto el de strategy.md). Cuéntale que después puede planear fechas concretas hablando con el vigía ("planeemos la próxima semana").
8. Dónde se escoge y se aprueba: **Telegram** (lo más fácil: un chat con un bot, o un grupo del equipo), **Slack** (si el equipo ya lo usa) o **local** (en este chat, para probar, sin nada que conectar). Voz de los videos (por defecto Valeria, es-MX) y cómo se pronuncia la marca.

## 3. Escribe los archivos

- `config.json`: brand_name, brand_url, instagram_handle, language, serie, voice, colors (rosado = lo clave, ink = fondo), `spoken_display` (cómo se dice → cómo se muestra, p. ej. "marca punto co" → "marca.co"), `heard_as` (cómo lo oye Whisper → cómo se escribe), `niches` (id → regex de palabras del nicho), `vague_audience_regex` (el público a secas que no debe salir), `channel` (`type` y `id` o `chat_id`), calendar (la semana normal), `research_days` (días en que se investiga), `lead_days` (días de anticipación por pieza, `default` 1), publish, `schedule.research`.
- También en `config.json`: `video_styles` (`["animado"]`; `["animado", "realista"]` turna los dos y necesita Blender: pregúntalo solo si su equipo es un Mac con chip Apple o tiene tarjeta gráfica) y `promo_story` (`true` = en un día con post, la story promociona ese post en vez de ser otro tema).
- `brand.md`, `strategy.md`: con sus respuestas, en su tono.
- `pains.md`: investiga 5 a 10 dolores con fuente ABIERTA (foros, reseñas, prensa del gremio, comunidades), cita textual, fecha y nicho. Nada inventado.
- `demos.md`: inventario del material que te dieron, con qué muestra cada segundo.
- `pronunciation.json`: la marca escrita y como debe sonar.
- Logo en `.content/brand/logo.svg|png`; fuente opcional en `.content/brand/font.ttf`.

## 4. Herramientas

- Voz (opcional, Azure AI Speech): `python3 -m venv .content/.venv && .content/.venv/bin/pip install azure-cognitiveservices-speech` y llaves en `.content/.env`. Sin llaves, los videos salen sin voz (`SIN_VOZ=1`) y con música.
- Video: `node` ≥ 20, `ffmpeg`, y `npx hyperframes` (lo baja solo la primera vez).
- Estilo realista (opcional): Blender 5 o más nuevo (blender.org) y, con su sí, `CONTENT_HOME=.content python3 "$ENGINE/realista/bajar.py" todo` (unos 120 MB de modelos libres). Detalles en `ENGINE/realista/LEEME.md`.

## 5. Conectar el canal

Sigue la skill `content-connect` (paso a paso, sin pedir solo el token). Vuelve aquí cuando el canal pase la prueba.

## 6. Programar

`bash "$ENGINE/tools/schedule.sh" print` muestra las corridas (investigación, producción, vigía de respaldo y, con Slack o Telegram, el oyente en vivo). Con el sí de la persona, `schedule.sh install`. Explícale que el equipo tiene que estar prendido a esas horas y que `claude` debe tener la sesión iniciada. En local no hace falta programar nada.

## 7. Revisión y cierre

Corre `bash "$ENGINE/tools/doctor.sh"` (skill `content-doctor` si sale algún ❌).


Muestra al dueño un resumen de una pantalla: nichos, pilares, calendario, dolores encontrados con su fuente, demos disponibles y lo que quedó `<pendiente>`. Siguiente paso: la skill `content-research`.
