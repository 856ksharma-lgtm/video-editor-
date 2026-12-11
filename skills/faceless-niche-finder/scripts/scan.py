#!/usr/bin/env python3
"""Reads public YouTube data through yt-dlp for the faceless-niche-finder skill. No API key, no account.

  python3 scan.py search "query" ["another query" ...] [--per 20] [--when year,any] [--out DIR]
      Searches YouTube for long videos and groups them by channel, best video first.
      (YouTube's search does not list Shorts reliably: to study a Shorts channel, name it to `channels --shorts`.)

  python3 scan.py channels CHANNEL [CHANNEL ...] [--videos 30] [--shorts] [--thumbs 3] [--workers 4] [--out DIR]
      Reads each channel's latest uploads: subscribers, views, upload pace, age, lengths, titles,
      and saves the thumbnails of its biggest videos so you can look at them.
      CHANNEL is a channel id (UC...), an @handle or a channel link.

Every run also writes its full results as JSON in the out folder (default ./niche-scan).
Ages come from YouTube's own labels ("3 months ago", "1 year ago"), so they are as rough as those:
"1+ year ago" means anywhere from one to two years.
"""
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

# YouTube's own search filters for upload date (as they appear in its search links)
WHEN = {"any": None, "year": "EgIIBQ%253D%253D", "month": "EgIIBA%253D%253D", "week": "EgIIAw%253D%253D"}
SHORT_MAX = 180  # seconds: YouTube Shorts can be up to 3 minutes


def ytdlp():
    exe = os.environ.get("YTDLP") or shutil.which("yt-dlp")
    if not exe:
        sys.exit("yt-dlp is not installed. Install it first:\n"
                 "  macOS:   brew install yt-dlp\n"
                 "  Windows: winget install yt-dlp\n"
                 "  any:     pip install -U yt-dlp\n"
                 "or set YTDLP to its path.")
    return exe


def run(args, timeout=240):
    p = subprocess.run([ytdlp(), "--flat-playlist", "-J", "--no-warnings", *args],
                       capture_output=True, text=True, timeout=timeout)
    if p.returncode != 0 or not p.stdout.strip():
        last = (p.stderr.strip().splitlines() or ["no output"])[-1]
        raise RuntimeError(last[:300])
    return json.loads(p.stdout)


def opts(argv, defaults):
    """--name value pairs (and bare --flags) out of argv; the rest are positional."""
    o, pos, i = dict(defaults), [], 0
    while i < len(argv):
        a = argv[i]
        if a.startswith("--"):
            k = a[2:]
            if isinstance(defaults.get(k), bool):
                o[k] = True
            else:
                i += 1
                o[k] = argv[i] if i < len(argv) else ""
        else:
            pos.append(a)
        i += 1
    return o, pos


def is_short(e):
    d = e.get("duration")
    return "/shorts/" in (e.get("url") or "") or (d is not None and d <= SHORT_MAX)


def num(n):
    if n is None:
        return "?"
    for size, unit in ((1e9, "B"), (1e6, "M"), (1e3, "K")):
        if n >= size:
            return f"{n / size:.1f}".rstrip("0").rstrip(".") + unit
    return str(int(n))


def day(ts):
    return time.strftime("%Y-%m", time.gmtime(ts)) if ts else "?"


def ago(ts):
    """YouTube only says "3 months ago" or "1 year ago", so an age is as rough as that."""
    if not ts:
        return "unknown"
    months = int((time.time() - ts) / (30.44 * 86400) + 0.5)
    if months < 1:
        return "this month"
    if months < 12:
        return f"about {months} month{'s' if months > 1 else ''} ago"
    years = months // 12
    return f"{years}+ year{'s' if years > 1 else ''} ago"


def save(out, name, data):
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, name)
    with open(path, "w") as f:
        json.dump(data, f, indent=1)
    return path


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:60] or "scan"


def search(argv):
    o, queries = opts(argv, {"per": "20", "when": "year,any", "out": "niche-scan"})
    if not queries:
        sys.exit('Give at least one search, e.g. scan.py search "ancient history explained"')
    per, whens = int(o["per"]), [w.strip() for w in o["when"].split(",") if w.strip() in WHEN]
    videos, failed = {}, []
    for q in queries:
        for w in whens or ["any"]:
            url = "https://www.youtube.com/results?search_query=" + urllib.parse.quote_plus(q)
            if WHEN[w]:
                url += "&sp=" + WHEN[w]
            try:
                res = run(["--playlist-end", str(per), url], timeout=120)
            except Exception as e:  # one failed search should not stop the others
                failed.append(f"{q} ({w}): {e}")
                continue
            for e in res.get("entries") or []:
                if not e.get("id") or not e.get("channel_id") or is_short(e):
                    continue
                v = videos.setdefault(e["id"], {
                    "id": e["id"], "title": e.get("title"), "views": e.get("view_count"),
                    "seconds": e.get("duration"), "channel": e.get("channel"), "channel_id": e["channel_id"],
                    "url": f"https://www.youtube.com/watch?v={e['id']}", "found_by": []})
                v["found_by"].append(f"{q} ({w})")
    channels = {}
    for v in videos.values():
        c = channels.setdefault(v["channel_id"], {"channel": v["channel"], "channel_id": v["channel_id"], "videos": []})
        c["videos"].append(v)
    for c in channels.values():
        c["videos"].sort(key=lambda v: v["views"] or 0, reverse=True)
        c["best_views"] = c["videos"][0]["views"] or 0
    ranked = sorted(channels.values(), key=lambda c: c["best_views"], reverse=True)
    path = save(o["out"], f"search-{slug(' '.join(queries))}.json", {"queries": queries, "when": whens, "channels": ranked, "failed": failed})

    print(f"{len(videos)} long videos from {len(channels)} channels. Best video per channel:\n")
    print("| # | Channel | Channel id | Hits | Best views | Best video |")
    print("|---|---|---|---|---|---|")
    for i, c in enumerate(ranked[:40], 1):
        b = c["videos"][0]
        print(f"| {i} | {c['channel']} | {c['channel_id']} | {len(c['videos'])} | {num(b['views'])} | {(b['title'] or '')[:70]} |")
    for f in failed:
        print(f"\nSearch failed: {f}")
    print(f"\nFull results: {path}")


def channel_url(c, tab=""):
    c = c.strip().rstrip("/")
    if c.startswith("UC") and len(c) == 24:
        base = f"https://www.youtube.com/channel/{c}"
    elif c.startswith("@"):
        base = f"https://www.youtube.com/{c}"
    else:
        base = re.sub(r"/(videos|shorts|streams|featured|about|playlists)$", "", c)
    return base + tab


def read_channel(c, n, shorts, thumbs, out):
    try:
        d = run(["--playlist-end", str(n), "--extractor-args", "youtubetab:approximate_date", channel_url(c, "/shorts" if shorts else "/videos")])
    except Exception as e:
        return {"input": c, "error": str(e)}
    # YouTube leaves the subscriber count out of some page loads at random; asking again usually gets it
    for _ in range(3):
        if d.get("channel_follower_count") is not None:
            break
        try:
            d["channel_follower_count"] = run(["--playlist-end", "1", channel_url(c)], timeout=90).get("channel_follower_count")
        except Exception:
            pass
    es = [e for e in d.get("entries") or [] if e.get("id")]
    now = time.time()
    views = [e["view_count"] for e in es if e.get("view_count") is not None]
    stamps = sorted(e["timestamp"] for e in es if e.get("timestamp"))
    secs = [e["duration"] for e in es if e.get("duration")]
    subs = d.get("channel_follower_count")
    top = sorted(es, key=lambda e: e.get("view_count") or 0, reverse=True)
    r = {
        "input": c, "channel": d.get("channel") or d.get("uploader") or d.get("title"),
        "channel_id": d.get("channel_id"), "url": d.get("channel_url") or channel_url(c),
        "subscribers": subs, "videos_read": len(es), "whole_channel_read": len(es) < n,
        "oldest_read": ago(stamps[0]) if stamps else None, "oldest_read_month": day(stamps[0]) if stamps else None,
        "newest": ago(stamps[-1]) if stamps else None,
        "uploads_last_30_days": sum(1 for t in stamps if now - t <= 30 * 86400),
        "uploads_last_90_days": sum(1 for t in stamps if now - t <= 90 * 86400),
        "median_views": int(statistics.median(views)) if views else None,
        "median_views_last_10": int(statistics.median(views[:10])) if views else None,
        "median_minutes": round(statistics.median(secs) / 60, 1) if secs else None,
        "views_per_subscriber": round(statistics.median(views[:10]) / subs, 2) if views and subs else None,
        "top_videos": [{"title": e.get("title"), "views": e.get("view_count"), "minutes": round((e.get("duration") or 0) / 60, 1),
                        "posted": ago(e.get("timestamp")), "url": f"https://www.youtube.com/watch?v={e['id']}"} for e in top[:5]],
        "latest_titles": [e.get("title") for e in es[:12]],
        "thumbnails": [],
    }
    for i, e in enumerate(top[:thumbs], 1):
        folder = os.path.join(out, "thumbs", slug(r["channel"] or c))
        os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, f"{i}-{e['id']}.jpg")
        try:
            urllib.request.urlretrieve(f"https://i.ytimg.com/vi/{e['id']}/hqdefault.jpg", path)
            r["thumbnails"].append(path)
        except Exception:
            pass
    return r


def channels(argv):
    o, chans = opts(argv, {"videos": "30", "shorts": False, "thumbs": "3", "workers": "4", "out": "niche-scan"})
    if not chans:
        sys.exit("Give at least one channel: a channel id (UC...), an @handle or a link.")
    n, k = int(o["videos"]), int(o["thumbs"])
    print(f"Reading {len(chans)} channel(s), up to {n} {'Shorts' if o['shorts'] else 'videos'} each. "
          "About 20-60 seconds per channel, several at once.\n", flush=True)
    with ThreadPoolExecutor(max_workers=max(1, int(o["workers"]))) as pool:
        results = list(pool.map(lambda c: read_channel(c, n, o["shorts"], k, o["out"]), chans))
    path = save(o["out"], f"channels-{slug(' '.join(chans))[:40]}-{int(time.time())}.json", results)
    for r in results:
        if r.get("error"):
            print(f"## {r['input']}\nCould not read it: {r['error']}\n")
            continue
        age = (f"whole channel read ({r['videos_read']} uploads): first upload {r['oldest_read']}" if r["whole_channel_read"]
               else f"has more than {r['videos_read']} uploads; the oldest read was {r['oldest_read']}")
        print(f"## {r['channel']}  ({r['url']})")
        print(f"- subscribers: {num(r['subscribers']) if r['subscribers'] else 'hidden'}; {age}")
        print(f"- uploads: {r['uploads_last_30_days']} in 30 days, {r['uploads_last_90_days']} in 90 days; median length {r['median_minutes']} min")
        print(f"- views: median {num(r['median_views'])}, median of last 10 {num(r['median_views_last_10'])}"
              + (f", {r['views_per_subscriber']}x subscribers" if r["views_per_subscriber"] is not None else ""))
        print("- biggest: " + "; ".join(f"{num(t['views'])} \"{(t['title'] or '')[:60]}\" ({t['posted']})" for t in r["top_videos"][:3]))
        print("- latest titles: " + " | ".join((t or "")[:60] for t in r["latest_titles"][:8]))
        if r["thumbnails"]:
            print("- thumbnails saved: " + ", ".join(r["thumbnails"]))
        print()
    print(f"Full results: {path}")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "search":
        search(sys.argv[2:])
    elif cmd == "channels":
        channels(sys.argv[2:])
    else:
        sys.exit(__doc__)
