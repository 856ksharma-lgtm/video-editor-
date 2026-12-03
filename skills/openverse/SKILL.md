---
name: openverse
description: Find and download openly licensed images and audio from Openverse (over 800 million Creative Commons and public-domain photos, illustrations, sound effects and music from Wikimedia, Flickr, Freesound and others), and keep the credit line each file needs. Use when a video, reel, page or deck needs stock photos, B-roll stills, sound effects or music that are free to use, when the user asks for "royalty-free", "Creative Commons", "public domain" or "free to use" media, or mentions Openverse. Also use alongside ghost-editor, cinematic-film or Remotion work when it needs real photos or sounds.
---

# openverse

Search Openverse (openverse.org) and download results with their licence and credit, using one stdlib Python script:

```bash
python3 <skill-dir>/scripts/openverse.py search image "<query>" [filters]
python3 <skill-dir>/scripts/openverse.py search audio "<query>" [filters]
python3 <skill-dir>/scripts/openverse.py get image|audio <id>
python3 <skill-dir>/scripts/openverse.py download image|audio <id> --out <project>/assets
```

`--help` on each command lists every flag. Add `--json` to `search` or `get` for machine-readable output.

## Choose the licence first

Pick filters from what the user will do with the file, before searching:

| Use | Filter |
|---|---|
| Anything a business publishes (ads, a brand's channel, a client job, a monetised video) | `--commercial` |
| The file will be cropped, colour-graded, cut, looped, or have text put over it | `--modify` |
| Both (the usual case for video) | `--commercial --modify` |
| No credit possible (e.g. no description or end card) | `--license cc0,pdm` |

`--commercial --modify` leaves CC0, Public Domain Mark, CC BY and CC BY-SA. CC BY-SA makes the edited work share-alike too, so say so if it is picked. Never use an `ND` (no derivatives) file in an edit, and never use an `NC` (non-commercial) file for anything commercial. When unsure what the user will do, ask, or default to `--commercial --modify`.

## Search

Image filters: `--aspect tall|wide|square` (use `tall` for 9:16 reels), `--size large` (for full-screen use), `--category photograph|illustration|digitized_artwork`, `--source wikimedia,flickr`, `--type jpg,png`.

Audio filters: `--category sound_effect|music`, `--min-sec` / `--max-sec`, `--source freesound,jamendo,wikimedia_audio`, `--type mp3,wav`.

`-n` sets results per page (20 at most without an API key), `--page` pages on. Results print one per line: id, licence, file type, size or length, title, creator and source. Show the user a short list and let them choose, or pick on their stated brief and say why.

## Download and credit

`download` saves the file into `--out` and keeps two files there up to date:

- `credits.json`: one entry per file (title, creator, licence, links and a ready credit line).
- `CREDITS.md`: the same as a list, ready to paste into a video description or end card.

Every CC BY and CC BY-SA file must be credited where viewers can see it (description, end card or captions). Tell the user which files need credit and give them the lines from `CREDITS.md`. CC0 and Public Domain files need none, but crediting them is good practice.

The file itself comes from the site that hosts it, not from Openverse. If a download fails because a host is not allowed (a cloud session's network rules) or the host refuses it, use `--thumb` for the small preview Openverse serves itself (fine for picking and drafts, too small for final full-screen use), or send the user the result's `page` link to download it there.

## Limits

- Openverse throttles anonymous use (bursts of a few requests, then waits that can reach several minutes). The script waits and retries by itself and prints `throttled by Openverse, waiting Ns`. Batch what you need into few searches; do not loop over many queries.
- Openverse indexes what the source sites say about licences. For anything high-stakes (ads, broadcast), tell the user to check the licence on the result's `page` before publishing.
- Results can include people and trademarks. A CC licence covers the photo's copyright, not a person's likeness or a brand's trademark.
