# content-posts (plugin de Claude Code)

Máquina de posts para Instagram empaquetada como plugin de Claude Code: investiga dolores reales con fuente, propone 3 opciones por pieza en Slack, produce carruseles, stories y reels en formato historia (voz opcional + música mezclada) y hace QA antes de pedir aprobación.

## Instalar

```bash
claude plugin marketplace add softdev-engineering/content-posts-plugin
claude plugin install content-posts@tripii-plugins
```

## Primer uso (en la raíz del proyecto de la marca)

1. `/content-setup` → entrevista y crea `.content/` (marca, estrategia, dolores, demos, música, config).
2. `/content-research` → 3 opciones por pieza en su hilo de Slack.
3. `/content-production` → produce la opción escogida (o la 1 si nadie escogió) y la sube para aprobar.
4. `/content-reel` → el formato de video, también suelto ("hazme un reel de…").

## Motor vs. marca

| Va en el plugin (igual para todos) | Va en `.content/` de cada proyecto |
|---|---|
| skills, `engine/historia` (plantilla y pipeline de video), `engine/tools` (Slack, voz, música, lint de captions, cronómetro de reels), `engine/carrusel` | `config.json`, `brand.md`, `strategy.md`, `pains.md`, `demos.md`, `music-style.md`, `pronunciation.json`, `LEARNINGS.md`, `brand/logo.*`, `.env` (llaves, nunca en git), `state/`, `out/`, `videos/` |

## Requisitos

`node` ≥ 20, `ffmpeg`, `python3`. Voz: Azure AI Speech (opcional; sin llaves los videos salen sin voz). Slack: un bot con `chat:write`, `files:write`, `channels:history` en el canal de `config.json`.

## Lo que todavía no trae (v0.1)

Vigía de hilos (registrar elección/aprobación al responder), publicación automática por la API de Meta, plazo de publicación por defecto, analítica diaria y programación (launchd / tareas en la nube). Hoy cada paso se corre a mano o con tus propias tareas programadas.
