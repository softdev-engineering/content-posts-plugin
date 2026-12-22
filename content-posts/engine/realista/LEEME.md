# Estilo realista: videos verticales en Blender

Escena 3D que parece filmada: objetos de verdad sobre una mesa, luz de noche, una sola toma continua. Ejemplo completo: `ejemplo/`. Con `"video_styles": ["animado", "realista"]` en `config.json` se turna con el estilo animado (personas); el turno lo da `python3 ENGINE/tools/content-calendar.py style <fecha> <pieza>`.

`ENGINE` = la carpeta `engine/` del plugin. `HOME` = `$CONTENT_HOME` o `.content/`.

## Requisitos

- **Blender 5 o más nuevo** (gratis, blender.org). Si no está en `/Applications` ni en el PATH: `BLENDER=<ruta>`.
- **Chrome** (o el que baja `npx hyperframes`) para dibujar las pantallas; otra ruta con `CHROME=<ruta>`.
- **Tarjeta gráfica:** probado en un Mac con chip Apple. En Linux usa OptiX, CUDA, HIP o oneAPI si los encuentra (sin probar); sin tarjeta tarda horas: quédate con el animado.
- **Modelos:** `python3 ENGINE/realista/bajar.py todo`, una sola vez (unos 120 MB, Poly Haven, licencia CC0), quedan en `HOME/3d-assets/`.
- `letras()` (letras en relieve) solo funciona en Mac con `swift`; en otro sistema usa `carta()` con la palabra.

Voz, subtítulos, música, portada y entrega son los de la skill `content-reel`. Cambian el guion (más corto) y la pantalla.

## Guion

4 frases, 25 a 40 palabras, 12 a 18 s de voz (el video dura 3 s más). Sin personaje con nombre: se habla de objetos y situaciones.

1. La situación, en presente: "Alguien busca una peluquería canina en Google."
2. El golpe, corto: "Salen otras. La tuya no."
3. "Con <marca>, …" con lo que hace, literal y comprobable.
4. Cierre: reel "Comenta PALABRA y te muestro …" (o "Mándaselo a alguien que …"); story "Respóndeme PALABRA y te muestro …".

Si el guion escogido viene de 9 frases, resúmelo a estas 4 sin cambiar el dolor, el nicho ni la promesa, y dilo en el hilo.

## La escena

- **Un objeto protagonista por frase y un cambio visible por frase.** Entre 3 y 6 objetos en total. El objeto tiene que contar la frase sin leer nada: la tarjeta de tu negocio acostada y a oscuras es "la tuya no".
- **La luz cuenta la emoción:** normal en la frase 1, se apaga en el golpe, se prende la lámpara en "Con <marca>".
- **Una sola toma:** la cámara viaja despacio entre 3 o 4 posiciones, sin cortes.
- **Sin personas, manos ni caras.** En 3D se ven falsas. Las personas son del estilo animado.
- **Marcas:** el logo de un tercero sale solo si la frase lo nombra (`marcas/` y `../historia/assets/logos/`). Un tema sin logo propio, como SEO, va en `letras('SEO')`. Nunca insinuar que esa marca nos avala.
- **Pantallas:** capturas reales de tu producto (`HOME/demos.md`). Resultados, chats y nombres de otros negocios, genéricos y sin nombres reales.
- **Zonas:** subtítulos entre y=250 y y=480 (el velo oscurece hasta 640). Lo importante, entre y=520 y y=1550.
- **No repetir set:** dos realistas seguidos cambian al menos la mesa o el fondo y los objetos.

## Pasos

```bash
export CONTENT_HOME=$PWD/.content
R=ENGINE/realista/realista.sh; V=$CONTENT_HOME/videos/<fecha>-<slug>       # rutas absolutas
# 1. guion.json y meta.json como en content-reel, luego la voz
ENGINE/historia/hacer.sh $V voz
# 2. modelos que falten (Poly Haven, CC0; única fuente permitida)
python3 ENGINE/realista/bajar.py buscar suitcase
python3 ENGINE/realista/bajar.py vintage_suitcase
# 3. copia ejemplo/texturas.cjs y escena3d.py a $V y reescríbelos para este guion
$R $V texturas
$R $V previa                 # 30 a 60 s: hoja de la animación completa en previa/hoja.png. Mírala y corrige las veces que haga falta
$R $V previa 200 201 1 100   # un cuadro en calidad final
# 4. render final por tandas de 8 minutos: repite el MISMO comando hasta que diga COMPLETO
$R $V cuadros
# 5. armar, música y portada
$R $V armar
MUSICA=<mp3, ruta absoluta> $R $V render
$R $V portada                # portada.json: {"titulo": "¿…?", "clave": "palabra en rosado", "cuadro": 230}
```

**Cuánto tarda:** en un Mac reciente, unos 4 s por cuadro a 24 por segundo: 16 s de video son unos 390 cuadros y 28 minutos (4 tandas). La primera tanda puede gastar 3 minutos más compilando.

**Las tandas van en primer plano, una después de otra.** No lances el render en segundo plano ni termines el turno esperándolo: en una corrida programada eso corta la producción a la mitad. No renderices dos videos 3D a la vez.

**Si no alcanza:** si dos horas antes de `publish.auto_publish_hour` el render no está COMPLETO, o Blender falla dos veces seguidas por lo mismo, haz la pieza en estilo animado con el guion completo de 9 frases (4 en story), pon `"style": "animado"` en el estado y dilo en el hilo en una línea.

**Si después de renderizar cambias algo**, `rehacer <desde> <hasta>` aparta esos cuadros y `cuadros` los vuelve a hacer. Los demás no se tocan.

## Qué trae `base.py`

| Para | Usa |
|---|---|
| Tiempos | `W[frase][palabra]` (segundo exacto), `S[frase]`, `DUR` |
| Movimiento | `K(t, [(t0, v0), ...])` suave, `s01`, `rebote`, `aparecer(obj, t, t0)`, `caer(t, t0)` |
| Set | `mesa()`, `ambiente(hdr)`, `lampara()` con `.encender(0 a 1)`, `luz(...)`, `exposicion(v)` |
| Objetos | `celular()` con `.mostrar(a, b, mezcla, brillo)`, `carta(n, img)`, `moneda(n, img)`, `letras(texto)`, `losa(...)`, `modelo(nombre, loc, giro, escala)` |
| Materiales | `mat(n, color, rough, metal, img, emit, coat)`; colores `ROSA` y `TINTA` (los `pink` e `ink` de `config.json`) |
| Cámara | `camara(t, [(segundo, (posición, a dónde mira, lente, f, punto en foco)), ...])` |

`poner(t)` deja la escena completa en el segundo `t`. Todo es función de `t`: nada al azar ni que dependa del cuadro anterior, porque los cuadros se renderizan salteados y por tandas. Medidas en metros reales. Amarra cada cambio a su palabra con `W`.

`tex.cjs` trae `buscador`, `tarjeta`, `ficha`, `teclado`, `marca` y `foto(html, archivo, ancho, alto, densidad)` para cualquier otra pantalla.

## Revisión antes de entregar

- En la hoja: nada atravesado ni flotando sin razón, textos derechos y legibles, el protagonista nunca detrás de los subtítulos, y el objeto del golpe se entiende.
- `armar` termina con 0 errores y 0 hallazgos. El aviso de número de frases no aplica a este estilo.
- En el mp4 final, un cuadro por frase y uno en cada cambio de luz.
- Palabras clave rosadas solo en `keys`; la marca escrita como en `brand.md`; ninguna promesa que el producto no cumpla.
