# Claude Code skills

18 Claude Code skills: 4 MIT-licensed skills stored here, plus the 14 Remotion skills, which the install script downloads from Remotion's own repo (they have no licence for redistribution, so they are not copied here).

| Skill | Source | What it does |
|---|---|---|
| ffmpeg-skill | [kajisho5/ffmpeg-skill](https://github.com/kajisho5/ffmpeg-skill) | Edit video and audio with local FFmpeg |
| ghost-editor | [kurbaitaev/ghost-editor](https://github.com/kurbaitaev/ghost-editor) | Turn a talking-head recording into a finished vertical reel |
| remotion-* (14, downloaded by `restore.sh`) | [remotion-dev/skills](https://github.com/remotion-dev/skills) | Make videos in code with Remotion |
| reanimate | [niazmorshed2007/reanimate](https://github.com/niazmorshed2007/reanimate) | Clone an animation from a site or video, verified frame by frame |
| cinematic-film | [Moh4696/cinematic-skill](https://github.com/Moh4696/cinematic-skill) | Narrated cinematic films made from code |

Each skill stored here keeps its original MIT licence file.

## Install

```bash
bash restore.sh
```

It copies the skills into `~/.claude/skills` and installs their dependencies. `bash restore.sh --no-deps` installs the skills only, without dependencies. Start a new Claude Code session afterwards so they load.

ghost-editor's Gemini key is not stored here: put `GEMINI_API_KEY=...` in `~/.claude/skills/ghost-editor/.env`.

## Local changes to the originals

- **ghost-editor:** the retired Gemini models `gemini-2.5-flash` and `gemini-2.5-pro` are replaced with `gemini-3.5-flash`.
- **reanimate:** Playwright is pinned to 1.63.0 instead of 1.64.1, to use the Chromium already installed in Claude Code cloud sessions.
- **ffmpeg-skill, ghost-editor:** their `.github` CI folders are left out.
