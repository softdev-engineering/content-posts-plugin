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

### Usage examples

Commands and Slack replies are in Spanish because the skills are written in Spanish.

**From Claude Code (slash commands or plain words)**

```text
/content-setup
/content-research                      # researches the days due today, per research_days in config.json
/content-research 2026-12-18           # researches the pieces of one production date
/content-production                    # produces everything chosen or due today
/content-production 2026-12-18-story   # produces only that piece (<date>-<piece>)
/content-reel una story sobre clientes que preguntan precios por DM, palabra PRECIO
/content-reel un reel de 9 frases sobre reservas perdidas, solo música
/content-reel un reel con mi voz, te paso el audio      # waits for your recording
```

**Replies in the Slack thread of each piece**

| You write | What happens |
|---|---|
| `2` | option 2 is chosen |
| `2, cambia el gancho por "¿Te pasa esto?"` | option 2 with your corrections |
| `sin voz` / `solo música` | the video comes out with music and subtitles only, no TTS |
| `la grabo yo`, then a voice note or audio file | it waits for your recording and syncs the subtitles to it; if it does not arrive by production time, it uses the default voice |
| `sin música` | voice only |

If nobody chooses by `auto_choice_hour`, option 1 is produced.

**Video pipeline by hand** (`ENGINE` = the plugin's `engine/` folder; the skills resolve it for you)

```bash
export CONTENT_HOME=$PWD/.content
ENGINE/historia/hacer.sh out/mi-story voz                       # default voice (config.json → voice)
VOZ=jorge RATE=-4% ENGINE/historia/hacer.sh out/mi-story voz      # another voice and speed
ENGINE/historia/hacer.sh out/mi-story grabada ~/nota-de-voz.m4a   # your own recording
ENGINE/historia/hacer.sh out/mi-story muda                      # music only, no TTS
ENGINE/historia/hacer.sh out/mi-story armar                     # build + lint + contact sheet; warns if phrases/length don't match the type
MUSICA=pista.mp3 ENGINE/historia/hacer.sh out/mi-story render   # final video + a -sin-musica twin
SIN_MUSICA=1 ENGINE/historia/hacer.sh out/mi-story render       # voice only
ENGINE/historia/hacer.sh out/mi-story portada                   # cover image + cover on frame 0
ENGINE/tools/music.sh preview pista.mp3 muestra.mp3 10          # 25 s sample from second 10
```

| Parameter | Where | Default |
|---|---|---|
| `"tipo"` | the video's `meta.json` | `reel` (`reel`, `reel-demo`, `story`) |
| `VOZ`, `RATE` | env, step `voz` | `config.json → voice`, `-8%` |
| `VOZ_SENTENCE_MS`, `VOZ_COMMA_MS` | env, step `voz` | `650`, `250` |
| `MUSICA`, `SIN_VOZ=1`, `SIN_MUSICA=1` | env, step `render` | music is required unless `SIN_MUSICA=1` |
| `calendar`, `research_days` | `config.json` | which pieces each weekday and when to research them |
| `publish.auto_choice_hour` | `config.json` | `04:00` |
| `niches`, `vague_audience_regex` | `config.json` | used by the caption lint |
| `slack.channel` | `config.json` | channel id where the threads go |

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

### Ejemplos de uso

**Desde Claude Code (comandos o palabras normales)**

```text
/content-setup
/content-research                      # investiga los días que tocan hoy, según research_days de config.json
/content-research 2026-12-18           # investiga las piezas de una fecha de producción
/content-production                    # produce todo lo escogido o lo que vence hoy
/content-production 2026-12-18-story   # produce solo esa pieza (<fecha>-<pieza>)
/content-reel una story sobre clientes que preguntan precios por DM, palabra PRECIO
/content-reel un reel de 9 frases sobre reservas perdidas, solo música
/content-reel un reel con mi voz, te paso el audio      # espera tu grabación
```

**Respuestas en el hilo de Slack de cada pieza**

| Escribes | Qué pasa |
|---|---|
| `2` | queda escogida la opción 2 |
| `2, cambia el gancho por "¿Te pasa esto?"` | la opción 2 con tus correcciones |
| `sin voz` / `solo música` | el video sale solo con música y subtítulos, sin TTS |
| `la grabo yo`, y luego una nota de voz o un audio | espera tu grabación y sincroniza los subtítulos con ella; si no llega a la hora de producción, sale con la voz por defecto |
| `sin música` | solo voz |

Si nadie escoge antes de `auto_choice_hour`, se produce la opción 1.

**El pipeline de video a mano** (`ENGINE` = la carpeta `engine/` del plugin; las skills la encuentran solas)

```bash
export CONTENT_HOME=$PWD/.content
ENGINE/historia/hacer.sh out/mi-story voz                       # voz por defecto (config.json → voice)
VOZ=jorge RATE=-4% ENGINE/historia/hacer.sh out/mi-story voz      # otra voz y velocidad
ENGINE/historia/hacer.sh out/mi-story grabada ~/nota-de-voz.m4a   # tu propia grabación
ENGINE/historia/hacer.sh out/mi-story muda                      # solo música, sin TTS
ENGINE/historia/hacer.sh out/mi-story armar                     # arma + lint + hoja de cuadros; avisa si frases o duración no cuadran con el tipo
MUSICA=pista.mp3 ENGINE/historia/hacer.sh out/mi-story render   # video final + su gemelo -sin-musica
SIN_MUSICA=1 ENGINE/historia/hacer.sh out/mi-story render       # solo voz
ENGINE/historia/hacer.sh out/mi-story portada                   # portada + portada en el cuadro 0
ENGINE/tools/music.sh preview pista.mp3 muestra.mp3 10          # muestra de 25 s desde el segundo 10
```

| Parámetro | Dónde | Por defecto |
|---|---|---|
| `"tipo"` | el `meta.json` del video | `reel` (`reel`, `reel-demo`, `story`) |
| `VOZ`, `RATE` | variable de entorno, paso `voz` | `config.json → voice`, `-8%` |
| `VOZ_SENTENCE_MS`, `VOZ_COMMA_MS` | variable de entorno, paso `voz` | `650`, `250` |
| `MUSICA`, `SIN_VOZ=1`, `SIN_MUSICA=1` | variable de entorno, paso `render` | la música es obligatoria salvo con `SIN_MUSICA=1` |
| `calendar`, `research_days` | `config.json` | qué piezas lleva cada día y cuándo se investigan |
| `publish.auto_choice_hour` | `config.json` | `04:00` |
| `niches`, `vague_audience_regex` | `config.json` | los usa el lint de captions |
| `slack.channel` | `config.json` | id del canal donde van los hilos |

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

### Exemplos de uso

Os comandos e as respostas no Slack ficam em espanhol, porque as skills estão em espanhol.

**No Claude Code (comandos ou palavras normais)**

```text
/content-setup
/content-research                      # pesquisa os dias previstos para hoje, conforme research_days do config.json
/content-research 2026-12-18           # pesquisa as peças de uma data de produção
/content-production                    # produz tudo o que foi escolhido ou vence hoje
/content-production 2026-12-18-story   # produz só essa peça (<data>-<peça>)
/content-reel una story sobre clientes que preguntan precios por DM, palabra PRECIO
/content-reel un reel de 9 frases sobre reservas perdidas, solo música
/content-reel un reel con mi voz, te paso el audio      # espera a sua gravação
```

**Respostas na thread do Slack de cada peça**

| Você escreve | O que acontece |
|---|---|
| `2` | a opção 2 fica escolhida |
| `2, cambia el gancho por "¿Te pasa esto?"` | a opção 2 com as suas correções |
| `sin voz` / `solo música` | o vídeo sai só com música e legendas, sem TTS |
| `la grabo yo`, e depois um áudio | espera a sua gravação e sincroniza as legendas com ela; se não chegar até a hora da produção, sai com a voz padrão |
| `sin música` | só voz |

Se ninguém escolher até `auto_choice_hour`, a opção 1 é produzida.

**O pipeline de vídeo manualmente** (`ENGINE` = a pasta `engine/` do plugin; as skills a encontram sozinhas)

```bash
export CONTENT_HOME=$PWD/.content
ENGINE/historia/hacer.sh out/mi-story voz                       # voz padrão (config.json → voice)
VOZ=jorge RATE=-4% ENGINE/historia/hacer.sh out/mi-story voz      # outra voz e velocidade
ENGINE/historia/hacer.sh out/mi-story grabada ~/nota-de-voz.m4a   # a sua própria gravação
ENGINE/historia/hacer.sh out/mi-story muda                      # só música, sem TTS
ENGINE/historia/hacer.sh out/mi-story armar                     # monta + lint + folha de quadros; avisa se frases ou duração não batem com o tipo
MUSICA=pista.mp3 ENGINE/historia/hacer.sh out/mi-story render   # vídeo final + a versão -sin-musica
SIN_MUSICA=1 ENGINE/historia/hacer.sh out/mi-story render       # só voz
ENGINE/historia/hacer.sh out/mi-story portada                   # capa + capa no quadro 0
ENGINE/tools/music.sh preview pista.mp3 muestra.mp3 10          # amostra de 25 s a partir do segundo 10
```

| Parâmetro | Onde | Padrão |
|---|---|---|
| `"tipo"` | o `meta.json` do vídeo | `reel` (`reel`, `reel-demo`, `story`) |
| `VOZ`, `RATE` | variável de ambiente, passo `voz` | `config.json → voice`, `-8%` |
| `VOZ_SENTENCE_MS`, `VOZ_COMMA_MS` | variável de ambiente, passo `voz` | `650`, `250` |
| `MUSICA`, `SIN_VOZ=1`, `SIN_MUSICA=1` | variável de ambiente, passo `render` | a música é obrigatória, exceto com `SIN_MUSICA=1` |
| `calendar`, `research_days` | `config.json` | quais peças em cada dia e quando pesquisá-las |
| `publish.auto_choice_hour` | `config.json` | `04:00` |
| `niches`, `vague_audience_regex` | `config.json` | usados pelo lint de legendas |
| `slack.channel` | `config.json` | id do canal onde ficam as threads |

### Motor vs. marca

| No plugin (igual para todos) | Em `.content/` de cada projeto |
|---|---|
| skills, `engine/historia` (template e pipeline de vídeo), `engine/tools` (Slack, voz, música, lint de legendas, cronômetro de reels), `engine/carrusel` | `config.json`, `brand.md`, `strategy.md`, `pains.md`, `demos.md`, `music-style.md`, `pronunciation.json`, `LEARNINGS.md`, `brand/logo.*`, `.env` (chaves, nunca no git), `state/`, `out/`, `videos/` |

### Requisitos

`node` ≥ 20, `ffmpeg`, `python3`. Voz: Azure AI Speech (opcional; sem chaves os vídeos saem sem voz). Slack: um bot com `chat:write`, `files:write` e `channels:history` no canal definido em `config.json`. As skills e os prompts estão em espanhol; o idioma do conteúdo vem do `config.json`.

### Ainda não inclui (v0.1)

Vigia de threads (registrar escolha e aprovação quando alguém responde), publicação automática pela API da Meta, prazo padrão de publicação, analytics diário e agendamento. Hoje cada passo roda manualmente ou pelas suas próprias tarefas agendadas.
