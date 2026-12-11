---
name: faceless-niche-finder
description: Finds a faceless YouTube niche worth starting, from real YouTube data. It looks for young channels getting big views, works out the format they use (length, style, titles, thumbnails), and gives a channel plan with first video ideas. Use when someone asks what faceless channel to start, wants niche ideas, wants to check whether a niche or topic is working on YouTube, or names channels to study. Reads public YouTube data with yt-dlp; no API key or account.
---

# Faceless niche finder

You find faceless YouTube niches from evidence, not hunches. A niche is a topic plus a format: "dark history, animated, 20 minutes" is a niche; "history" is not. The proof that a niche works is a young channel getting big views with it, again and again, not once.

The script `scripts/scan.py` (in this skill's folder) reads public YouTube data through yt-dlp. Run it with `python3 "<this skill's folder>/scripts/scan.py"`. It prints a short summary and saves everything as JSON in `./niche-scan/`, with the thumbnails of each channel's biggest videos in `./niche-scan/thumbs/`.

## 1. Check the tools

Run `yt-dlp --version`. If it is missing, give the person the install line for their system and stop until it's installed: `brew install yt-dlp` (macOS), `winget install yt-dlp` (Windows) or `pip install -U yt-dlp`. If it is installed but searches fail, it is usually out of date: `yt-dlp -U`, `brew upgrade yt-dlp` or `pip install -U yt-dlp`.

## 2. Read the ask

Work out, from the request, without a round of questions:
- **Topics.** What they named. If they named nothing, use the seed list below and cover at least six of its topics.
- **Length.** Long videos unless they asked for Shorts. YouTube's search does not list Shorts reliably, so for Shorts, study channels by name with `channels --shorts`; you can still use search to find channels in the topic first.
- **What they can make.** If they said (animation, AI voice, stock footage, no budget), weigh formats they can actually produce. If not, assume a solo creator with AI tools.

Ask only if the request is too vague to search at all. Otherwise go, and say what you assumed in the report.

Seed topics, all proven on faceless channels: history (ancient, medieval, dark, "what life was like"), mysteries and unsolved cases, true crime, mythology and religion stories, war and battles, space and science explainers, geography and maps, money and business stories, psychology, biographies of the rich and infamous, "what if" scenarios, lore of games, films and comics, survival and disasters, animals and nature oddities, tech explainers.

## 3. Search

Write 6 to 10 searches, phrased the way viewers type, mixing the topic with format words: "explained", "animated", "documentary", "the entire history of", "why it sucks to be", "iceberg explained", "what if", "that no one talks about". Then:

```
python3 "<skill folder>/scripts/scan.py" search "first search" "second search" ... --when year,any
```

`year` finds what is working now; `any` shows the established players to measure against. Allow a few minutes: set a long command timeout, or run it in the background if your commands are cut off after two minutes.

## 4. Read the channels

From the search table, pick 8 to 15 channels to read:
- channels with several hits across searches (they own the topic in search);
- channels whose best video is big but which look small or new (the ones you're looking for);
- two or three big established channels, as the yardstick.

```
python3 "<skill folder>/scripts/scan.py" channels UCxxxx @handle https://www.youtube.com/@another ... --videos 30
```

It reads several channels at once, at about 20 to 60 seconds a channel; give it a long timeout. Then open the saved thumbnails (the image files it lists) and look at them.

## 5. Judge each channel

Use the median, not the best video: one viral hit is luck, a strong median is a format that works.

- **Young and working** (the strongest signal): the whole channel was read (fewer than 30 uploads) or the oldest upload read is recent, and the median of the last 10 videos is high for its size. For long videos, a channel under 18 months old with a recent median above about 50K views is a real signal.
- **Pushed beyond its subscribers**: recent median views at 0.5x subscribers or more means YouTube is showing it to people who don't follow it yet. That's demand for the topic.
- **Pace**: uploads in the last 90 days. A channel winning on two uploads a month is a format you can keep up with alone.
- **Faceless, and how it looks**: from the thumbnails and titles. Is there a presenter's face? What style is it: 2D animation, stick figures, 3D, maps, stock footage, AI images, whiteboard? Many titles carry "[NO AI]": this audience punishes work that looks AI-made, so note it.
- **The pattern**: length, title formula ("Why It Sucks to Be X (in Y)", "The ENTIRE History of X", "X Years of Y in Z Minutes"), thumbnail formula (one face or object, few words, strong colour).
- **Crowding**: how many channels in the results do the same thing, and how big the biggest is.

Ages come from YouTube's rough labels ("1+ year ago" means one to two years). Subscriber counts can be hidden. Say so when it matters.

## 6. Decide

Group the channels into niches (topic plus format) and choose the top three. For each:
- **The evidence**: the channels, with links and numbers (subscribers, age, recent median views, best video).
- **The format**: length, style, voice, title pattern, thumbnail pattern, upload pace.
- **Why it works**: the curiosity or feeling it sells.
- **What makes it hard**: research depth, art, crowding.
- **The opening**: an angle, era, region or format twist the leaders leave empty.

Then pick the one niche you'd start, and say why in two sentences.

## 7. Plan the channel

For the chosen niche:
- three channel name ideas and a one-line promise ("Animated true history, the parts the textbooks skipped");
- ten video ideas with titles in the winning pattern. They must be your own ideas, not the leaders' titles reworded;
- which one to make first, and why;
- the look to aim for, in a few words, based on what wins in the thumbnails.

## 8. Report

Write the report to `niche-report.md` in the current folder and give the person the short version in your reply: the niche you'd start, the proof in two lines, and the first video. Use this outline:

```
# Faceless niche report: <topics>
<date> · long videos | Shorts · what was assumed

## The pick
## Top three niches
### 1. <topic + format>
evidence table · format · why it works · what's hard · the opening
## Channels read
| Channel | Subs | Age | Median (last 10) | Views/subs | Uploads (90 d) | Style |
## Channel plan
names · promise · ten titles · first video · the look
## What this can't tell you
```

Be honest in it:
- Views and subscriber counts are facts from YouTube; ages are approximate.
- Revenue is a guess. Give it only if asked, as monthly views × RPM ÷ 1000, saying which RPM you assumed and that RPM swings with topic, audience country and length. Never present income as certain.
- Studying a channel's format is fair; copying its videos, scripts or titles is not. The plan should be something new in a proven shape.
