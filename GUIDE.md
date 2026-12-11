# Video skills guide

Every skill installed by `restore.sh`, grouped by what you want to make. You don't have to name a skill: describe the video and Claude picks the matching one. Naming one (or typing `/skill-name`) forces it.

## Starting a new chat

1. Start a new Claude Code session and choose the **video-skills** environment (the cloud environment menu). Its setup installs every skill below before Claude starts. The first start takes several minutes.
2. Upload your footage, or give a link, and say what you want, for example: *"Edit my-video.mov into a 9:16 reel in Clean OS style."*
3. Ask for the finished file when it is done: Claude saves it in the session and sends it to you.

For ghost-editor's B-roll checks, give Claude your Gemini key when it asks (it is never stored in the repo).

## 0. Show Claude a video

| Skill | Use it for | Example request |
|---|---|---|
| /watch (plugin) | Claude watches a video file or link: frames plus transcript, or Gemini watches the whole thing. Good for "make it like this one" and for reviewing your own cut | "/watch my-reel.mp4 and tell me where the pacing drags" |

In cloud sessions YouTube links can't be downloaded (its video servers are blocked); with the Gemini option, Google watches YouTube links itself. Transcribing a local file needs WhisperX (1.5 GB, set up on first use) or a Groq or OpenAI key.

## 0b. Research before you film

| Skill | Use it for | Example request |
|---|---|---|
| faceless-niche-finder | Find a YouTube niche worth starting: young channels getting big views, their format, and a channel plan with first video ideas (reads public YouTube data with yt-dlp, no API key) | "Find me a faceless niche in history or mysteries" |
| reverse-niche | Break down competitor channels: outliers, flops, hooks, titles, formula, format fatigue, and ideas to beat them | "Analyse these 3 Shorts channels and tell me what works" |
| content-research-writer | Research a topic with sources and citations, sharpen hooks, and outline a script | "Research the history of chai and outline a 60 s script" |
| competitive-ads-extractor | See what competitors' ads say and which angles work (Facebook, LinkedIn ad libraries) | "What are skincare brands saying in their ads?" |
| lead-research-assistant | Find brands or companies to pitch, with how to reach them | "Find 10 brands that sponsor tech creators" |

The two niche skills read public YouTube pages with yt-dlp. In cloud sessions YouTube can block it (it already blocks video downloads there); on your own computer they work as intended. reverse-niche downloads videos only for its optional contact sheets.

## 1. Edit footage you recorded

| Skill | Use it for | Example request |
|---|---|---|
| ghost-editor | Raw talking-head recording to a finished vertical reel: best takes, pauses cut, captions, sound effects, B-roll, 19 styles | "Edit this into a reel in Seoul list style" |
| ffmpeg-skill | Any plain edit: cut, join, crop to 9:16, speed, subtitles, loudness, platform export | "Cut 0:12 to 0:48 and export for TikTok" |
| motion-broll | Motion-graphic B-roll timed to what the speaker says | "Add animated B-roll to this talk using the transcript" |
| sound-effects | A proper sound pass on a motion-graphics video | "Add sound effects and music to this promo" |
| object-separation | Cut a person or product out of the background (SAM 2; slow without a GPU) | "Separate the presenter from the background" |
| remotion-captions | Word-timed animated captions | "Transcribe this and add bouncing captions" |

## 2. Explainers, promos and films made from code

| Skill | Style | Example request |
|---|---|---|
| explainer-default | Clean 45-90 s product demo with the app's UI rebuilt | "Make a product demo for my note-taking app" |
| explainer-engaging | 10-30 s one-take journey through a workflow | "One-shot explainer of how an order gets delivered" |
| explainer-high-energy | 12-20 s beat-synced hype promo | "A launch teaser for our new feature" |
| motion-graphic | Single-file canvas motion graphic with sound, phone-ready | "A 20 s intro animation about coffee brewing" |
| cinematic-film | Narrated documentary-style film over photos, maps and documents | "A 2-minute documentary on the Wright brothers" |
| lemo-opuscar | Short films in named art styles (oil painting, ukiyo-e, satellite briefing, teardown) | "A 30 s ukiyo-e style film about tea" |
| huashu-art-motion | 35 art styles brought to life, explainer grammars (instructions in Chinese; ask in English or Chinese) | "Animate this idea as a watercolour explainer" |
| stick-figure | Cartoon stick-figure "what if" explainer | "What if the Moon disappeared? Stick-figure reel" |
| zach-d-films / zach-3d-films | 3D cartoon "what if" short | "Could a bullet stop another bullet? 3D short" |
| kurzgesagt | Flat-vector space and science shot | "Planets to scale between Earth and the Moon" |
| graph, map-route, breakdown, minecraft, low-poly, dan-koe, minimalistic-graphics | One-shot reel visuals: growth chart, route map, exploded phone, voxel build, PS1 look, line art | "Animate 0 to 100K followers as a line graph" |
| OpenMontage | Full video-production pipeline (open `~/openmontage`; only with `restore.sh --openmontage`) | "In openmontage: make a 60 s animated explainer" |

## 3. Copy a look or an animation

| Skill | Use it for |
|---|---|
| reanimate | Clone an animation from a website, gif or video, checked frame by frame |
| reverse-any-video (HyperFrames) | Break down a video you like and rebuild it |
| style-sampling (HyperFrames) | Capture a reference's look to reuse |

## 4. Engines and libraries (used under the skills above, or directly)

| Group | Skills | Use it for |
|---|---|---|
| Remotion | remotion-best-practices (start here), -create, -render, -studio, -captions, -elements, -markup, -interactivity, -maps, -multimedia, -saas, -docs, -upgrade, -license | Videos written in React |
| HyperFrames | hyperframes, hyperframes-cli, hyperframes-registry, media-use, slideshow, figma, remotion-to-hyperframes, reverse-any-video, style-sampling | Videos written in HTML |
| GSAP | gsap-core, -timeline, -scrolltrigger, -plugins, -react, -frameworks, -utils, -performance | Animation timing and easing |
| Three.js | threejs-skill-router (start here) and 27 more: planets, ocean, water, clouds, terrain, vegetation, lighting, shadows, bloom, colour grading, VFX | 3D scenes and effects |

## 5. Photos, sound and music

| Skill | Use it for |
|---|---|
| openverse | Free-to-use photos, sound effects and music, with the credit lines saved |
| media-use (HyperFrames) | Bringing media into HyperFrames videos |
| ghost-editor library | Its own sound effects and music beds |

## 6. Design (plugins from designer-skills)

33 plugins for design work around a video: research, UX strategy, UI design, design systems, interaction design, prototyping, visual critique, design ops, plus program management, design leadership, AI design and inclusive design. Type `/start-here` to be pointed to the right one.

## Good to know

- Rendering long or 3D-heavy videos is slow on a cloud machine without a GPU. Start with short pieces.
- Openverse slows down after a few searches in a row; the skill waits by itself.
- A finished video lives in the session until the session ends: download it or ask Claude to put it somewhere durable.
