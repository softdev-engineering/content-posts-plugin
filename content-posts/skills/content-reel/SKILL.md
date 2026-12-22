---
name: content-reel
description: Formato único de los videos verticales de la máquina de posts (plugin content-posts): historia vertical 9:16 en dos estilos, animado (personas ilustradas que actúan cada frase) y realista (escena 3D en Blender), completa por defecto con voz (opcional) y música ya mezclada, subtítulos cortos anclados a los silencios reales de la voz, una escena por frase, cierre según el formato ("Comenta PALABRA" en reel, "Respóndeme PALABRA" en story) y portada con gancho en pregunta. Úsala para cualquier reel, reel-demo o story con movimiento de la marca configurada en .content/.
---

# Videos: formato historia

`ENGINE` = dos carpetas arriba de esta skill. `HOME` = `$CONTENT_HOME` o `.content/`. Plantilla y pipeline en `ENGINE/historia/`; ejemplos completos en `ENGINE/historia/ejemplo-personas/` (reel) y `ENGINE/historia/ejemplo-personas-story/` (story). Marca, colores, logo y pronunciación salen de `HOME/config.json`, `HOME/brand/` y `HOME/pronunciation.json`.

Requisitos: `ffmpeg`, `node` ≥ 20 (`npx hyperframes` para lint, snapshot, check, render y Whisper), y para la voz `HOME/.venv` con `azure-cognitiveservices-speech` + `AZURE_SPEECH_KEY`/`AZURE_SPEECH_REGION` en `HOME/.env` (ver `content-setup`).

## Estilo: animado o realista

Antes de producir: `CONTENT_HOME=HOME python3 ENGINE/tools/content-calendar.py style <prod_date> <pieza>` responde `animado` o `realista`, según `config.json → video_styles` (por defecto solo `animado`; con los dos, se turnan). Si el estado ya trae `style`, ese manda; si alguien pide un estilo para una pieza, se hace ese y se guarda en el estado. En un pedido suelto, el que pidan o `animado`.
- **`animado`:** todo lo que sigue en esta skill, con personas ilustradas (sección 4).
- **`realista`:** lee completo `ENGINE/realista/LEEME.md` y síguelo (necesita Blender). De esta skill valen la voz (sección 3), los subtítulos y la forma del cierre; el guion es de 4 frases. En un `reel-demo`, la pantalla real va en el celular 3D.

## 0. Tipo de publicación (decide la estructura)

Cada video declara su tipo en `meta.json` → `"tipo"`: `reel`, `reel-demo` o `story` (en la máquina es el `piece` del estado; en un pedido suelto, pregúntalo; sin dato, `reel`). El tipo decide guion, duración y cierre; voz, subtítulos, objetos, música y portada son iguales.

| | `reel` / `reel-demo` | `story` |
|---|---|---|
| Frases | 9 (círculo de la historia, sección 2) | 4 |
| Palabras | 75 a 95 | 35 a 50 |
| Duración | 30 a 40 s | 12 a 20 s |
| Narrador | tercera persona, personaje con nombre | segunda persona, le habla al cliente; sin personaje |
| Estructura | personaje · quiere · problema · golpe · por qué · consecuencia · "Con <marca>, …" · beneficio · cierre | 1 situación y problema · 2 golpe concreto · 3 "Con <marca>, …" + beneficio · 4 cierre |
| Cierre | "Comenta PALABRA y te muestro …" (caja de comentario + "Publicar") | "Respóndeme PALABRA y te muestro …" (`cierreStory(...)` de `personas.js`) |
| Nunca | — | "guarda" (las stories no se guardan) ni "comenta" (no tienen comentarios) |
| Producto en pantalla | frases 7 y 8, en un celular con los personajes al lado: `telefono(...)` ilustrado en `reel`; pantalla REAL con `pantalla(...)`, obligatoria en `reel-demo` | frase 3, en un celular (ilustrado o real) |

La story es corta porque en stories la gente pasa con el pulgar; responder abre un DM, la mejor señal para Instagram y para ventas. `hacer.sh armar` avisa si las frases o la duración no cuadran con el tipo.

## 1. Carpeta (una por video: `HOME/videos/<prod_date>-<slug>/`)

- `guion.json`: `{"final": {"script": ["frase 1", …, "frase 9"]}}` (un estado sirve tal cual).
- `meta.json`: `{"slug": "...", "tipo": "reel|reel-demo|story", "serie": "...", "n": 1, "total": 10, "keys": [[palabras en rosado de la frase 1], …]}`. Cada palabra de `keys` EXACTA como en el guion, con su puntuación (`"mañana."`), 1 a 3 por frase. Sin `n`, no sale contador; sin `serie`, la de config.json.
- `escenas.js`: **las escenas con personas** (sección 4). `hacer.sh armar` lo junta con `personas.js` y escribe `animacion.js`: no edites `animacion.js` a mano ni escribas `heroes.html`.
- Solo en el estilo de objetos (sin `escenas.js`): `heroes.html`, un objeto por frase (`<div class="hero" id="h0">…`) en la banda y=560 a y=1380, y `animacion.js`.
- `portada.json`: `{"titulo": "¿…?", "clave": "palabra en rosado", "linea": n, "en": 0.8}`.
`hacer.sh` pone lo demás (fuente, logos, `generar.py`, `estilo.css`, `brand.json`).

## 2. Guion del reel: 9 frases, 75 a 95 palabras (la story sigue la tabla de la sección 0)

Círculo de la historia, una frase por paso: 1 personaje y lugar · 2 qué quiere · 3 aparece el problema · 4 el golpe, corto · 5 por qué pasa · 6 la consecuencia · 7 "Con <marca>, …" (la solución concreta) · 8 el beneficio que se ve · 9 reel: "Comenta PALABRA y te muestro …"; story: "Respóndeme PALABRA y te muestro …".

**El cierre depende del formato.** Una story no tiene comentarios ni botón de guardar: su cierre pide responder, que abre un DM (la mejor señal para Instagram y para ventas). Usa `cierreStory(...)` (caja "Enviar mensaje" que escribe la PALABRA y la envía); en el estilo de objetos, `cierre-story.html` + `cierre-story.js`. Nunca "Guarda" en una story.
- Tono de `brand.md`, marca escrita como dice config.json, sin rayas largas.
- Personajes ficticios con nombres distintos dentro de una serie (ojo con reemplazos de texto: "Andrés" → "Julián" volvió "San Andrés" "San Julián").
- El nicho queda claro en la frase 1 o 2. Solo lo que el producto hace HOY. Cifras ilustrativas de precio valen; de tracción o resultados de clientes, nunca.
- Una respiración por frase: ninguna de más de ~20 palabras ni ~5 s.
- Story con movimiento: sección 0 (4 frases, 12 a 20 s, "Respóndeme PALABRA"). Compartir un reel en stories solo se hace a mano desde la app.

## 3. Voz y sincronía

**Tres modos de voz (reel, reel-demo y story por igual). Por defecto, la voz de `config.json → voice`**; los otros dos solo si el hilo o el estado los piden:

| Modo | Cuándo | Paso de voz | Estado |
|---|---|---|---|
| **TTS** (por defecto) | siempre que nadie pida otra cosa | `hacer.sh <carpeta> voz` (otra voz de TTS solo si la piden: `VOZ=<nombre>`) | `voice_name` |
| **Solo música** | "sin voz", "solo música", "sin audio" | `hacer.sh <carpeta> muda`: no usa TTS, deja silencio y tiempos estimados (2,7 palabras/s, pausas de 650/250 ms) para los subtítulos; el render quita la voz sola (`voice: "none"` en `voice.json`) y sale con música y subtítulos | `voice: "none"` |
| **Grabación propia** | "la grabo yo", "espera mi voz", o llega un audio al hilo | se espera el audio; cuando llega: `hacer.sh <carpeta> grabada <audio>` (limpia silencios de punta y volumen, y alinea y ancla los tiempos a la grabación) | `voice: "recording"`, `status: "awaiting_recording"` hasta que llegue |

- **Esperar la grabación:** la pieza no se produce hasta que llegue el audio. Si a la hora de producción del `prod_date` no llegó, sale con la voz de TTS por defecto y se dice en el hilo. Nunca sin voz por falta de grabación: el modo por defecto es TTS.
- **La grabación tiene que decir el guion.** Si `grabada` falla en el anclaje (frases cambiadas o saltadas), transcribe lo que se dijo, ajusta `guion.json` a eso (sin romper las reglas de marca) y repite `grabada`. Pide una pausa de ~1 s entre frases al grabar.
- Sin música solo si lo piden (`SIN_MUSICA=1`).

```bash
ENGINE/historia/hacer.sh <carpeta> voz
```
- Ritmo de referencia: -8 %, silencios de 650 ms entre frases y 250 ms en comas, 3 tomas (gana la de menos pausas de más). ~2,7 palabras/s. Si hay que frenar, alarga las pausas (`VOZ_SENTENCE_MS`).
- `alinear.py` saca los tiempos con Whisper y `anclar.py` los corrige con los silencios reales (Whisper adelanta 0,6 a 0,9 s: nunca uses sus tiempos solos). `anclar.py` falla si una frase queda con menos de 0,18 o más de 0,75 s por palabra. Si una palabra rara (la marca, una sigla) desalinea a Whisper, agrégala a `config.json → heard_as`.
- El audio nunca se recorta ni se empalma.

## 4. Pantalla

### Estilo animado: personas

Cada frase es una escena a pantalla completa donde personas ilustradas actúan lo que se dice. `escenas.js` tiene un bloque por frase y termina en `montar(...)`. Copia el ejemplo del tipo y **reescribe las escenas para este guion**: los ejemplos enseñan cómo se arma, no son escenas para repetir. Dos piezas seguidas no usan la misma primera escena ni el mismo protagonista.

```js
{ const s = svg(0);                                   // escena de la frase 0
  R(s, 0, 0, 1080, 1920, "#cdebf5");                  // fondo: siempre llena los 1080x1920
  const m = persona(s, { ...M, seed: .4 });           // personaje del elenco, con cambios
  D[0] = (t) => m.draw(t, { x: 790, y: 1290, s: 1.28, smile: 1, hr: [150, -350], br: 1 }); }
cierreReel("PAGO", "Comenta <b>PAGO</b><br>y te muestro …", M);     // o cierreStory(...) en story
montar({ claro: [0], foco: { 1: [540, 1500] } });    // claro: frases con fondo claro (subtítulo oscuro)
```

- **Todo es función de `t`** (segundos del video): `D[i](t)` dibuja la escena completa en ese instante. Nada de `Math.random`, `Date`, `setTimeout` ni CSS animado. `K(t, [[t0, v0], [t1, v1]])` interpola suave (números o puntos) y `popv(t, t0)` da la escala de algo que aparece.
- **Amarra cada gesto a su palabra:** `w(i, k)` es el segundo en que se dice la palabra `k` de la frase `i` (las dos desde 0).
- **Elenco:** `M`, `VIVO`, `ROSA`, `DON` (mayor), `LU`. Cambia pelo (`larga`, `corta`, `canas`, `moña`, `rizos`), piel, ropa y accesorios (`carnet`, `gafas`, `sombrero`, `barba`, `aretes`, `rayas`) para crear otros. Tonos de piel y edades variados, y nadie es "el malo" por su aspecto.
- **Pose** (`draw(t, {...})`): `x,y` = cadera; `s` = escala (1,1 a 1,3 cuerpo entero, 1,7 a 2,2 de cintura para arriba, 2,4 a 2,8 primer plano). La cabeza queda a unos `400*s` px por encima de `y` y los pies a `241*s` por debajo. `hl`/`hr` = manos en coordenadas del cuerpo (hombros en ±58,-192; largo del brazo 188). `bl`/`br` = hacia dónde dobla el codo: brazo abajo `bl: 1, br: -1`; **brazo levantado `bl: -1, br: 1`** (al revés, el brazo tapa la cara). Cara: `smile` (-1 a 1), `open`, `wide`, `brow`, `ang`, `look`, `tilt`. `camina(t)` da el ciclo de caminar; `m.arms.r.prop` es la mano, para colgarle un `celular(...)`.
- **Ya dibujado:** `palma`, `solRayos`, `cabana`, `recibo`, `telefono` (celular con producto, pago y confirmación; `boton` y `hecho` cambian los textos: "Agendar", "Cita"…), `pantalla(s, "assets/demo/x.png", alto)` (captura real), `globo` (mensaje). Básicos: `R` rectángulo, `C` círculo, `P` trazo, `T` texto, `el` cualquier SVG. Marca, logo, colores y dominio salen solos de `config.json`.
- **Zonas:** subtítulos entre y=250 y y=480: ahí solo fondo liso. Caras, textos y manos que cuentan la historia, entre y=520 y y=1550; debajo va la interfaz de Instagram. Ningún objeto tapa una cara.
- **Arco de color:** fondos claros para la vida normal y la solución, oscuros para el problema y el cierre.
- **En cada escena alguien actúa la frase** y algo cambia al menos cada 1,5 s.
- **Portada:** `linea` apunta a una escena con fondo `INK` y una cara con la emoción del gancho.

### Subtítulos (todos los estilos) y estilo de objetos

El estilo de objetos (`ENGINE/historia/ejemplo/`, un objeto por frase sobre fondo oscuro) solo si lo piden. `heroIn`/`heroOut` y el fondo único son de ese estilo.

- 1080x1920, fondo `ink`, la fuente de la marca, `pink` para lo clave. Sin resplandores ni degradados radiales.
- Encabezado: "<marca> · <serie>" y contador "n / total".
- Subtítulos: `generar.py` los parte en pedazos de 2 a 4 palabras (máx. 20 caracteres); cada palabra se enciende cuando se dice. No los pases a frase completa.
- **Un objeto por frase** (estilo de objetos) que represente lo que se dice (celular, chat, factura, calendario, logo de lo que se nombra en `assets/logos/`). Algo se mueve al menos cada 1,5 s. Pantallas reales siempre dentro de un celular o tarjeta, nunca a pantalla completa.
- Cierre (frase 9): reel, caja de comentario que escribe la PALABRA y botón "Publicar"; story, `cierre-story.*`. Siempre, logo de la marca (`assets/logos/brand.*`) y su dominio. 3 s después de la voz.

`animacion.js` recibe `tl` (timeline GSAP en pausa), `S` (inicio de cada frase) y `DUR`. Copia del ejemplo `heroIn(i)` (entra en `S[i]-0.1`), `heroOut(i)` (sale en `S[i+1]-0.4`, dura 0.25) y `pop(sel, t, desde)`. Tiempos relativos a la frase (`S[i] + 0.6`); para una palabra exacta, `words.json` (`W[frase][palabra]`). Loops cortos con varios `tl.to`, nunca `repeat: -1`.
- **Un `fromTo` que ENTRA desde `opacity: 0` va SIN `immediateRender: false`** (con la opción, el elemento se ve antes, desaparece y vuelve: parpadeo). `immediateRender: false` solo en el segundo tween de un elemento que ya entró.
- Anima `x`/`y`/`scale`/`opacity`, nunca `left`/`top`.

## 5. Armar, revisar, renderizar (de a un video; nunca en paralelo)

```bash
ENGINE/historia/hacer.sh <carpeta> armar
MUSICA=<mp3 ⭐> ENGINE/historia/hacer.sh <carpeta> render
ENGINE/historia/hacer.sh <carpeta> portada
```
- `armar`: lint 0 errores, hojas de contacto en `snaps/contact-sheet*.jpg` (léelas: objeto tapado, cosas antes de su frase, escenas vacías, la palabra del cierre completa; con personas, además brazos que tapan caras y manos que no llegan a lo que tocan) y check 0 hallazgos.
- Revisa `assets/voz/voice.json`: 0,18 a 0,75 s por palabra en cada frase. Si no, `alinear.py` + `anclar.py` otra vez sobre el mismo audio y vuelve a armar.
- `render`: `historia-<slug>.mp4` (voz + música a 0,14, -16 LUFS) y `historia-<slug>-sin-musica.mp4` (para cambiar de música sin re-renderizar). `MUSICA` es obligatoria salvo `SIN_MUSICA=1`.
- Después del render: 8 fotogramas del mp4 y uno en cada `S[i] + 0.1`. Ninguno con dos escenas encimadas ni rótulos cortados; si pasa, saca antes el objeto que sale.
- `portada`: `portada-<slug>.jpg` (dentro del recorte 3:4 del perfil), `historia-<slug>-portada.mp4` y su gemelo sin música, con la portada en los primeros 0,1 s. Si el objeto quedó a mitad de animación, cambia `en`.

## 6. Entrega

`historia-<slug>-portada.mp4` (completo), su gemelo sin música, `portada-<slug>.jpg`, y para quien conteste los comentarios: la PALABRA y qué hay que responder. Duración, lint, check y lo que no revisaste a ojo.
