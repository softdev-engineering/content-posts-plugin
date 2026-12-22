---
name: content-doctor
description: Revisa que la máquina de posts (plugin content-posts) esté sana y dice cómo arreglar lo que no. Corre un chequeo sin publicar nada (configuración, archivos de la marca, llaves, canal, oyente en vivo, programación, herramientas, voz, errores en los logs y piezas trabadas) y explica cada problema en palabras simples. Úsala cuando digan "no me llegan las opciones", "el bot no responde", "no se publicó", "algo falla", "revisa la máquina de contenido" o después de configurar.
---

# Doctor de la máquina de posts

**Idioma:** todo lo que lee el público o el equipo sale en `config.json → language` (sin dato, español). Si es `en`, lee antes `ENGINE/lang/en.md` y usa sus frases en lugar de las de esta skill.

`ENGINE` = dos carpetas arriba de esta skill. `HOME` = `$CONTENT_HOME` o `.content/` en la raíz del proyecto. Habla en el idioma y tratamiento de `HOME/brand.md`.

## 1. Chequeo

`CONTENT_HOME=HOME bash ENGINE/tools/doctor.sh`. No publica nada ni cambia archivos. Una línea por revisión: ✅ bien, ⚠️ funciona con límites, ❌ hay que arreglarlo.

Si la persona contó un síntoma ("no me llegan las opciones del jueves"), además:
- Lee `HOME/state/<fecha>-<pieza>.json` de esa pieza: `status`, `thread_ts`, `last_seen_ts`.
- Lee las últimas 40 líneas del log que corresponde (`HOME/logs/research.log`, `production.log`, `watch.log` o `listen.log`).
- Si hay hilo, `channel.mjs thread --thread <thread_ts> --since <last_seen_ts>` para ver si hay respuestas que nadie atendió.

## 2. Diagnóstico

Muestra primero los ❌, luego los ⚠️, y omite los ✅ salvo un resumen de una línea ("el resto está bien: canal, programación, ffmpeg…"). Para cada problema: qué pasa, por qué importa en una frase, y cómo se arregla.

| Problema | Arreglo |
|---|---|
| Falta `config.json` o archivos de la marca | skill `content-setup` |
| Canal ❌, llaves, bot fuera del canal, chat de Telegram no encontrado | skill `content-connect` |
| `.env` sin `.gitignore` o con permisos abiertos | arréglalo tú con su sí (agregar la línea, `chmod 600`) |
| Oyente apagado | `bash ENGINE/tools/schedule.sh install` (lo relanza el cron) |
| Sin programación | `schedule.sh print` y, con su sí, `install` |
| Falta ffmpeg, node ≥ 20 o python3 | el comando de instalación para su sistema; no lo instales sin su sí |
| Voz sin configurar | opcional: paso de voz de `content-setup`, o seguir solo con música |
| Error en un log | explícalo con la línea del log; si es de red o del canal, `content-connect`; si es de una skill, cuéntalo tal cual |
| Pieza trabada (`producing` hace horas, sin hilo) | qué pasó según su log, y la acción: reintentar la producción de esa pieza (`content-production <fecha>-<pieza>`) o volver a publicar las opciones (`content-research <fecha>`) |
| Respuestas sin atender en un hilo | corre la skill `content-watch` |

## 3. Arreglar

Ofrece arreglar lo que se arregla desde aquí, de a uno y con su sí. Lo que requiere a la persona (crear un bot, instalar algo, pegar una llave) explícalo paso a paso o pásalo a `content-connect`. Al final vuelve a correr `doctor.sh` y muestra solo lo que cambió.
