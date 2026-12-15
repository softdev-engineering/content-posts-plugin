# content-posts · Claude Code plugin

**[English](#english) · [Español](#español) · [Português](#português)**

---

## English

An Instagram post machine packaged as a Claude Code plugin. It researches real customer pains with sources, proposes 3 options per piece in Slack, produces carousels, stories and reels in a "story" format (optional voice + music already mixed), and runs QA before asking for approval.

### Install

```bash
claude plugin marketplace add softdev-engineering/content-posts-plugin
claude plugin install content-posts@tripii-plugins
```

### First run (at the root of your brand's project)

1. `/content-setup`: interviews you and creates `.content/` (brand, strategy, pains, demos, music, config).
2. `/content-research`: 3 options per piece, each in its own Slack thread.
3. `/content-production`: produces the chosen option (or option 1 if nobody chose) and posts it for approval.
4. `/content-reel`: the video format, also usable on its own ("make me a reel about…").

### The publication type decides the structure

| | Reel | Story |
|---|---|---|
| Phrases | 9 (story circle) | 4 |
| Length | 30–40 s | 12–20 s |
| Narrator | third person, a named character | second person, talks to your customer |
| Closing | "Comment WORD and I'll show you…" | "Reply WORD and I'll show you…" (stories can't be saved or commented) |

### Engine vs. brand

| In the plugin (same for everyone) | In each project's `.content/` |
|---|---|
| skills, `engine/historia` (video template and pipeline), `engine/tools` (Slack, voice, music, caption lint, reel timer), `engine/carrusel` | `config.json`, `brand.md`, `strategy.md`, `pains.md`, `demos.md`, `music-style.md`, `pronunciation.json`, `LEARNINGS.md`, `brand/logo.*`, `.env` (keys, never in git), `state/`, `out/`, `videos/` |

### Requirements

`node` ≥ 20, `ffmpeg`, `python3`. Voice: Azure AI Speech (optional; without keys videos come out without voice). Slack: a bot with `chat:write`, `files:write` and `channels:history` in the channel set in `config.json`. The skills and prompts are written in Spanish; the content language comes from `config.json`.

### Not included yet (v0.1)

Thread watcher (recording choices and approvals as people reply), automatic publishing through the Meta API, the default publish deadline, daily analytics and scheduling. Today each step runs by hand or from your own scheduled tasks.

---

## Español

Máquina de posts para Instagram empaquetada como plugin de Claude Code. Investiga dolores reales con fuente, propone 3 opciones por pieza en Slack, produce carruseles, stories y reels en formato historia (voz opcional + música ya mezclada) y hace QA antes de pedir aprobación.

### Instalar

```bash
claude plugin marketplace add softdev-engineering/content-posts-plugin
claude plugin install content-posts@tripii-plugins
```

### Primer uso (en la raíz del proyecto de la marca)

1. `/content-setup`: te entrevista y crea `.content/` (marca, estrategia, dolores, demos, música, config).
2. `/content-research`: 3 opciones por pieza, cada una en su hilo de Slack.
3. `/content-production`: produce la opción escogida (o la 1 si nadie escogió) y la sube para aprobar.
4. `/content-reel`: el formato de video, también suelto ("hazme un reel de…").

### El tipo de publicación decide la estructura

| | Reel | Story |
|---|---|---|
| Frases | 9 (círculo de la historia) | 4 |
| Duración | 30 a 40 s | 12 a 20 s |
| Narrador | tercera persona, un personaje con nombre | segunda persona, le habla a tu cliente |
| Cierre | "Comenta PALABRA y te muestro…" | "Respóndeme PALABRA y te muestro…" (las stories no se guardan ni se comentan) |

### Motor vs. marca

| En el plugin (igual para todos) | En `.content/` de cada proyecto |
|---|---|
| skills, `engine/historia` (plantilla y pipeline de video), `engine/tools` (Slack, voz, música, lint de captions, cronómetro de reels), `engine/carrusel` | `config.json`, `brand.md`, `strategy.md`, `pains.md`, `demos.md`, `music-style.md`, `pronunciation.json`, `LEARNINGS.md`, `brand/logo.*`, `.env` (llaves, nunca en git), `state/`, `out/`, `videos/` |

### Requisitos

`node` ≥ 20, `ffmpeg`, `python3`. Voz: Azure AI Speech (opcional; sin llaves los videos salen sin voz). Slack: un bot con `chat:write`, `files:write` y `channels:history` en el canal de `config.json`.

### Lo que todavía no trae (v0.1)

Vigía de hilos (registrar elección y aprobación al responder), publicación automática por la API de Meta, plazo de publicación por defecto, analítica diaria y programación. Hoy cada paso se corre a mano o con tus propias tareas programadas.

---

## Português

Uma máquina de posts para Instagram empacotada como plugin do Claude Code. Pesquisa dores reais com fonte, propõe 3 opções por peça no Slack, produz carrosséis, stories e reels no formato "história" (voz opcional + música já mixada) e faz QA antes de pedir aprovação.

### Instalar

```bash
claude plugin marketplace add softdev-engineering/content-posts-plugin
claude plugin install content-posts@tripii-plugins
```

### Primeiro uso (na raiz do projeto da marca)

1. `/content-setup`: entrevista você e cria `.content/` (marca, estratégia, dores, demos, música, config).
2. `/content-research`: 3 opções por peça, cada uma na sua thread do Slack.
3. `/content-production`: produz a opção escolhida (ou a 1 se ninguém escolher) e envia para aprovação.
4. `/content-reel`: o formato de vídeo, também avulso ("faça um reel sobre…").

### O tipo de publicação define a estrutura

| | Reel | Story |
|---|---|---|
| Frases | 9 (círculo da história) | 4 |
| Duração | 30 a 40 s | 12 a 20 s |
| Narrador | terceira pessoa, um personagem com nome | segunda pessoa, fala com o seu cliente |
| Fechamento | "Comente PALAVRA e eu te mostro…" | "Me responda PALAVRA e eu te mostro…" (stories não podem ser salvos nem comentados) |

### Motor vs. marca

| No plugin (igual para todos) | Em `.content/` de cada projeto |
|---|---|
| skills, `engine/historia` (template e pipeline de vídeo), `engine/tools` (Slack, voz, música, lint de legendas, cronômetro de reels), `engine/carrusel` | `config.json`, `brand.md`, `strategy.md`, `pains.md`, `demos.md`, `music-style.md`, `pronunciation.json`, `LEARNINGS.md`, `brand/logo.*`, `.env` (chaves, nunca no git), `state/`, `out/`, `videos/` |

### Requisitos

`node` ≥ 20, `ffmpeg`, `python3`. Voz: Azure AI Speech (opcional; sem chaves os vídeos saem sem voz). Slack: um bot com `chat:write`, `files:write` e `channels:history` no canal definido em `config.json`. As skills e os prompts estão em espanhol; o idioma do conteúdo vem do `config.json`.

### Ainda não inclui (v0.1)

Vigia de threads (registrar escolha e aprovação quando alguém responde), publicação automática pela API da Meta, prazo padrão de publicação, analytics diário e agendamento. Hoje cada passo roda manualmente ou pelas suas próprias tarefas agendadas.
