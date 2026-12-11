# Claude Code skills

Skills for making video and animation with Claude Code, collected from their original repositories, plus an install script.

## What's here

**Stored in this repo** (MIT licence, each skill keeps its licence file):

| Skill | Source | What it does |
|---|---|---|
| ffmpeg-skill | [kajisho5/ffmpeg-skill](https://github.com/kajisho5/ffmpeg-skill) | Edit video and audio with local FFmpeg |
| ghost-editor | [kurbaitaev/ghost-editor](https://github.com/kurbaitaev/ghost-editor) | Turn a talking-head recording into a finished vertical reel |
| reanimate | [niazmorshed2007/reanimate](https://github.com/niazmorshed2007/reanimate) | Clone an animation from a site or video, verified frame by frame |
| cinematic-film | [Moh4696/cinematic-skill](https://github.com/Moh4696/cinematic-skill) | Narrated cinematic films made from code |
| huashu-art-motion | [alchaincyf/huashu-art-motion](https://github.com/alchaincyf/huashu-art-motion) | Art-style and explainer animation (instructions in Chinese) |
| gsap-* (8) | [greensock/gsap-skills](https://github.com/greensock/gsap-skills) | GSAP animation: core, timeline, ScrollTrigger, plugins, React, other frameworks, utils, performance |
| 11 animation skills | [artemnovitckii/claude-animation-skills](https://github.com/artemnovitckii/claude-animation-skills) | breakdown, dan-koe, graph, kurzgesagt, low-poly, map-route, minecraft, minimalistic-graphics, stick-figure, zach-d-films, zach-3d-films (in `bundles/`, kept together with their kit) |
| explainer-default, explainer-engaging, explainer-high-energy, motion-broll, object-separation, sound-effects | [Barty-Bart/motion-graphics](https://github.com/Barty-Bart/motion-graphics) | Code-rendered product explainers and promos, motion B-roll for talking-head videos, background separation (SAM 2) and sound-effect passes |
| faceless-niche-finder | [sayfullahtheOG/faceless-niche-finder](https://github.com/sayfullahtheOG/faceless-niche-finder) | Find a YouTube niche worth starting from real YouTube data (young channels with big views), with a channel plan. No API key |
| reverse-niche | [jutsuhq/reverse-niche-skill](https://github.com/jutsuhq/reverse-niche-skill) | Break down competitor channels (YouTube, Shorts, TikTok): outliers, flops, hooks, titles, format fatigue, video ideas |
| openverse | written for this repo | Find and download openly licensed images and audio from Openverse, with credit lines |

**Downloaded from their own repos by `restore.sh`:**

| Skill | Source | Why not stored here |
|---|---|---|
| remotion-* (14) | [remotion-dev/skills](https://github.com/remotion-dev/skills) | No licence for redistribution |
| content-research-writer, competitive-ads-extractor, lead-research-assistant | [ComposioHQ/awesome-claude-skills](https://github.com/ComposioHQ/awesome-claude-skills) | Repo is Apache-2.0 but has no licence file to keep beside copies, so `restore.sh` fetches these three research skills |
| lemo-opuscar | [lemomo-ai/lemo-opuscar](https://github.com/lemomo-ai/lemo-opuscar) | Its instructions are CC BY-NC (non-commercial). On first use it downloads its style library into `~/lemo-opuscar`. Needs ffmpeg 7+ (Ubuntu 24.04 has 6.1): `restore.sh` installs a checked static build into `~/.local/opt/ffmpeg7`, used only by this skill |
| designer-skills (33 plugins: the repo's 9, with 111 skills and slash commands such as `/start-here`, plus 24 from the author's program-management, design-leadership, AI-design and inclusive-design repos) | [Owl-Listener/designer-skills](https://github.com/Owl-Listener/designer-skills) | Packaged as Claude Code plugins: `restore.sh` installs them with `claude plugin install` |
| motion-graphic (plugin) | [JakeB-5/motion-graphic-skill](https://github.com/JakeB-5/motion-graphic-skill) | Packaged as a Claude Code plugin (MIT); `restore.sh` also installs puppeteer-core for its checker |
| threejs-* (28) | [scottstts/Threejs-Awesome-Graphics-Agent-Skills](https://github.com/scottstts/Threejs-Awesome-Graphics-Agent-Skills) | Installed with its own npm installer (MIT) |
| watch (plugin) | [bradautomates/claude-video](https://github.com/bradautomates/claude-video) | Packaged as a Claude Code plugin (MIT) |
| hyperframes (plugin, 9 skills) | [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) | Packaged as a Claude Code plugin (Apache-2.0) |
| OpenMontage (project, with 49 project skills) | [openmontageinc/openmontage](https://github.com/openmontageinc/openmontage) | A whole project (AGPL), not a skill folder. Installed only with `--openmontage`, into `~/openmontage`; open that folder to use it |

See [GUIDE.md](GUIDE.md) for every skill grouped by what you want to make, and how to use them in a new chat.

## Install

```bash
bash restore.sh
```

Copies the skills into `~/.claude/skills` and installs their dependencies. Options: `--no-deps` installs the skills only; `--openmontage` also clones and sets up OpenMontage. Start a new Claude Code session afterwards so the skills load.

API keys are never stored here. ghost-editor's Gemini key goes in `~/.claude/skills/ghost-editor/.env`.

In a Claude Code cloud session, some downloads need their hosts allowed in the environment's network settings: `mixkit.co` and `assets.mixkit.co` (ghost-editor sounds), `api.openverse.org`, `cdn.freesound.org`, `upload.wikimedia.org` and `live.staticflickr.com` (openverse), `johnvansickle.com` (ffmpeg 7 for lemo-opuscar).

## Local changes to the originals

- **ghost-editor:** the retired Gemini models `gemini-2.5-flash` and `gemini-2.5-pro` are replaced with `gemini-3.5-flash`.
- **reanimate, animation kit, huashu-art-motion:** Playwright is pinned to 1.63.0, to use the Chromium already installed in Claude Code cloud sessions.
- **Animation kit:** `restore.sh` gets GSAP from npm instead of cdnjs, and skips onnxruntime's GPU download (needed for HyperFrames on machines without a GPU).
- **ffmpeg-skill, ghost-editor:** their `.github` CI folders are left out.
