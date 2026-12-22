# Frases fijas en inglés (`config.json → language: "en"`)

Las skills traen las frases en español. Con `language: "en"`, todo lo que lee el público o el equipo sale en inglés: guion, pantalla, portada, caption, hashtags y mensajes del canal. Usa estas frases en lugar de las de la skill; lo que no esté aquí, escríbelo en inglés natural con el mismo sentido (no lo traduzcas palabra por palabra). Los nombres de archivos, estados, campos JSON e ids no cambian.

## Guion y pantalla

| En la skill | En inglés |
|---|---|
| "Con <marca>, …" | "With <brand>, …" |
| "Comenta PALABRA y te muestro …" (reel) | "Comment WORD and we'll show you …" |
| "Respóndeme PALABRA y te muestro …" (story) | "Reply WORD and we'll show you …" |
| "Respóndenos por DM" | "Reply by DM" |
| "Enviar mensaje" · "Enviado a tu cuenta" (cierre-story) | "Send message" · "Sent" |
| "Publicar" (caja de comentario del reel) | "Post" |

- Una story nunca dice "save" ni "comment"; un reel nunca cierra con "Reply WORD".
- La PALABRA va en inglés y en mayúsculas. Cada palabra de `keys` se copia exacta, con apóstrofo y puntuación (`"can't"`, `"tomorrow."`).
- Palabras, frases y duración: las mismas de la tabla de `content-reel` §0.
- Sin rayas largas, también en inglés.

## Voz

Las voces de TTS son solo en español. En inglés:
- Por defecto, `hacer.sh <carpeta> muda` (música y subtítulos), con `voice: "none"`.
- "I'll record it" o una nota de voz: `hacer.sh <carpeta> grabada <audio>`.
- Si la grabación no llega a tiempo, produce con `muda` y dilo en el hilo. Aquí no aplica la regla de `content-reel` y `content-production` de volver a la voz por defecto: `hacer.sh voz` se detiene en inglés.
- "another voice": responde "There's no English voice yet. You can record it yourself, or it goes out with music and subtitles."

## Lo que responde el equipo

| Intención | En español | También en inglés |
|---|---|---|
| Elegir | "la 2" | "2", "option 2", "go with 2" |
| Rechazar | "ninguna", "otras" | "none", "none of these", "show me others" |
| Sin voz | "sin voz" | "no voice", "music only" |
| Grabar | "la grabo yo" | "I'll record it" |
| Aprobar | "aprobado, 6 pm, música 2" | "approved, 6 pm, music 2", "looks good", "ship it" |
| Reprogramar o cancelar | "reprograma a …", "cancela" | "move it to …", "cancel" |
| Publicada | "publicada" | "posted", "published" |
| Regla general | "de ahora en adelante…" | "from now on…" |
| Calendario | "el viernes no publiquemos" | "nothing on Friday" |

"Noon" = 12:00, "in the afternoon" = 15:00, "tonight" / "in the evening" = 19:00.

## Mensajes al equipo

- Opciones: "<Piece> for <day> <PROD>[ at <time>]: 3 options" … "Reply in this thread with the number and any changes."
- Video: "It comes out finished, with music and subtitles. If nobody picks, I'll produce option 1 at <auto_choice_hour> on <PROD>. *I'll record it* waits for your audio (if it doesn't arrive in time, it goes out with music and subtitles)."
- Elección: "Got it: option <n>." + changes.
- Ronda nueva: "Round <n>: 3 new options, keeping in mind that <reason>."
- Sin elección: "Nobody picked, so I'm producing option 1. If you'd rather have another, say so here before <auto_publish_hour>."
- Grabación: "I'll wait for your audio here. Leave a short pause between sentences." · "Got your audio. I'll build the video with your voice and post it here."
- Aprobación: "Shall I schedule it? Reply *approved* and, if you like, the time and music (*approved, 6 pm, music 2*). With no time it goes out at <time>; with no music choice, track 1. If nobody approves, it's approved as is at <auto_publish_hour> on <prod_date>, with track 1."
- Aprobada: "Approved. I'll remind you here on <day> at <time> to post it." · por plazo: "Nobody approved it before <time>, so it's approved with track 1."
- Publicar: "Time to post: upload it to Instagram with this caption. Reply *posted* when it's up."
- Carrusel: "Upload them in this order: each slide carries its part of the song. If you prefer photos, use the PNGs and add the music in the Instagram app."
- Plan: "Change anything here (day, format, time or topic). When it's ready, reply *approved* and it goes on the calendar." · "On the calendar: <n> pieces from <start> to <end>."
- Archivos: "Slide 1 of 7", "Reel", "Screen 1 of 2", "Music <n>: <title> · <artist> · <mood>[ ⭐]".

## Revisiones

`caption-lint.py` y `reel-beats.py` leen el idioma de `config.json` y buscan frases en inglés; su reporte sigue en español. Las expresiones de `niches` y `vague_audience_regex` se escriben con palabras en inglés.
