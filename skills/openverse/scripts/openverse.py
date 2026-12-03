#!/usr/bin/env python3
"""Search Openverse (openly licensed images and audio) and download results with their credits.

    openverse.py search image "mountain sunrise" [--commercial] [--modify] [--license cc0,by]
                 [--source wikimedia,flickr] [--aspect tall|wide|square] [--size large|medium|small]
                 [--type jpg,png] [--category photograph|illustration|digitized_artwork]
                 [-n 10] [--page 1] [--json]
    openverse.py search audio "rain on window" [--min-sec 10] [--max-sec 120]
                 [--category sound_effect|music|podcast|audiobook|news|pronunciation] [...same filters]
    openverse.py get image|audio <id> [--json]                  full details of one result
    openverse.py download image|audio <id> --out DIR [--thumb]  saves the file, appends DIR/CREDITS.md and DIR/credits.json

Stdlib only. Anonymous API use is rate limited; throttled requests wait and retry on their own.
"""
import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

API = "https://api.openverse.org/v1"
UA = "openverse-skill/1.0 (Claude Code skill)"
EP = {"image": "images", "audio": "audio"}
ASPECT = {"tall": "tall", "wide": "wide", "square": "square", "portrait": "tall", "landscape": "wide"}


def request(url, raw=False, tries=6):
    for attempt in range(tries):
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*" if raw else "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
                return (data, r.headers.get("Content-Type", "")) if raw else json.loads(data)
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "replace")
            if e.code == 429 and attempt < tries - 1:
                m = re.search(r"available in (\d+) second", body)
                wait = int(m.group(1)) + 1 if m else int(e.headers.get("Retry-After") or 10)
                print(f"throttled by Openverse, waiting {wait}s", file=sys.stderr)
                time.sleep(min(wait, 120))
                continue
            sys.exit(f"HTTP {e.code} for {url}: {body[:300]}")
        except urllib.error.URLError as e:
            host = urllib.parse.urlparse(url).hostname
            sys.exit(f"could not reach {host}: {e.reason} (in a Claude Code cloud session the host may need to be allowed)")
    sys.exit("still throttled after several retries; try again in a minute")


def license_name(r):
    lic = (r.get("license") or "").lower()
    ver = r.get("license_version") or ""
    if lic in ("cc0", "pdm"):
        return "CC0 1.0" if lic == "cc0" else "Public Domain Mark 1.0"
    return f"CC {lic.upper()} {ver}".strip()


def credit_line(r):
    title = r.get("title") or "Untitled"
    by = r.get("creator") or "unknown creator"
    return f'"{title}" by {by}, {license_name(r)} ({r.get("license_url") or ""}), via {r.get("source") or r.get("provider")}: {r.get("foreign_landing_url") or ""}'


def summary(kind, r):
    out = {
        "id": r["id"], "title": r.get("title"), "creator": r.get("creator"),
        "license": license_name(r), "source": r.get("source"), "filetype": r.get("filetype"),
        "url": r.get("url"), "page": r.get("foreign_landing_url"),
    }
    if kind == "image":
        out["size"] = f'{r.get("width")}x{r.get("height")}' if r.get("width") else None
    else:
        out["seconds"] = round(r["duration"] / 1000, 1) if r.get("duration") else None
    return out


def cmd_search(a):
    q = {"q": a.query, "page_size": a.n, "page": a.page}
    lt = [x for x, on in (("commercial", a.commercial), ("modification", a.modify)) if on]
    if lt:
        q["license_type"] = ",".join(lt)
    for key, val in (("license", a.license), ("source", a.source), ("extension", a.type), ("category", a.category)):
        if val:
            q[key] = val
    if a.kind == "image":
        if a.aspect:
            q["aspect_ratio"] = ASPECT.get(a.aspect, a.aspect)
        if a.size:
            q["size"] = a.size
    else:
        if a.min_sec or a.max_sec:
            # the API filters by length buckets; the exact range is applied below
            q["length"] = ",".join(b for b, lo, hi in (("shortest", 0, 30), ("short", 30, 120), ("medium", 120, 600), ("long", 600, 1e9))
                                   if (a.max_sec or 1e9) > lo and (a.min_sec or 0) < hi)
    d = request(f"{API}/{EP[a.kind]}/?{urllib.parse.urlencode(q)}")
    rows = [summary(a.kind, r) for r in d.get("results", [])]
    if a.kind == "audio" and (a.min_sec or a.max_sec):
        rows = [r for r in rows if r["seconds"] is not None and (a.min_sec or 0) <= r["seconds"] <= (a.max_sec or 1e9)]
    if a.json:
        print(json.dumps({"result_count": d.get("result_count"), "page": a.page, "page_count": d.get("page_count"), "results": rows}, indent=1))
        return
    print(f'{d.get("result_count", 0)} matches, page {a.page} of {d.get("page_count", 0)}')
    for r in rows:
        extra = r.get("size") or (f'{r["seconds"]}s' if r.get("seconds") is not None else "")
        print(f'{r["id"]}  {r["license"]:<16} {r["filetype"] or "?":<5} {extra:<10} {(r["title"] or "")[:50]!r} by {(r["creator"] or "?")[:30]} [{r["source"]}]')


def cmd_get(a):
    r = request(f"{API}/{EP[a.kind]}/{a.id}/")
    if a.json:
        print(json.dumps(r, indent=1))
    else:
        print(json.dumps(summary(a.kind, r), indent=1))
        print("credit:", credit_line(r))


def cmd_download(a):
    r = request(f"{API}/{EP[a.kind]}/{a.id}/")
    os.makedirs(a.out, exist_ok=True)
    if a.thumb:
        url, ext = f"{API}/{EP[a.kind]}/{a.id}/thumb/", "jpg"
    else:
        url = r.get("url")
        ext = (r.get("filetype") or os.path.splitext(urllib.parse.urlparse(url).path)[1].lstrip(".") or "bin").lower()
    data, ctype = request(url, raw=True)
    if ctype.startswith("text/html"):
        sys.exit(f"{url} returned a web page, not a media file; try --thumb or download it from {r.get('foreign_landing_url')}")
    slug = re.sub(r"[^a-z0-9]+", "-", (r.get("title") or a.kind).lower()).strip("-")[:40] or a.kind
    path = os.path.join(a.out, f"{slug}-{a.id[:8]}.{ext}")
    with open(path, "wb") as f:
        f.write(data)
    entry = {"file": os.path.basename(path), "id": a.id, "kind": a.kind, "title": r.get("title"), "creator": r.get("creator"),
             "creator_url": r.get("creator_url"), "license": license_name(r), "license_url": r.get("license_url"),
             "source": r.get("source"), "page": r.get("foreign_landing_url"), "credit": credit_line(r), "thumbnail_only": bool(a.thumb)}
    cj = os.path.join(a.out, "credits.json")
    credits = json.load(open(cj, encoding="utf-8")) if os.path.exists(cj) else []
    credits = [c for c in credits if c.get("file") != entry["file"]] + [entry]
    json.dump(credits, open(cj, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    with open(os.path.join(a.out, "CREDITS.md"), "w", encoding="utf-8") as f:
        f.write("# Credits\n\n" + "".join(f'- `{c["file"]}`: {c["credit"]}\n' for c in credits))
    print(f"saved {path} ({len(data) // 1024} KB)")
    print("credit:", entry["credit"])


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search")
    s.add_argument("kind", choices=["image", "audio"])
    s.add_argument("query")
    s.add_argument("--commercial", action="store_true", help="only licences that allow commercial use")
    s.add_argument("--modify", action="store_true", help="only licences that allow changes (cropping, editing, remixing)")
    s.add_argument("--license", help="comma list: cc0,pdm,by,by-sa,by-nd,by-nc,by-nc-sa,by-nc-nd")
    s.add_argument("--source", help="comma list of sources, e.g. wikimedia,flickr,freesound")
    s.add_argument("--type", help="file extensions, e.g. jpg,png or mp3,wav")
    s.add_argument("--category")
    s.add_argument("--aspect", help="image: tall, wide or square")
    s.add_argument("--size", help="image: small, medium or large")
    s.add_argument("--min-sec", type=float)
    s.add_argument("--max-sec", type=float)
    s.add_argument("-n", type=int, default=10, help="results per page (max 20 without an API key)")
    s.add_argument("--page", type=int, default=1)
    s.add_argument("--json", action="store_true")
    g = sub.add_parser("get")
    g.add_argument("kind", choices=["image", "audio"])
    g.add_argument("id")
    g.add_argument("--json", action="store_true")
    d = sub.add_parser("download")
    d.add_argument("kind", choices=["image", "audio"])
    d.add_argument("id")
    d.add_argument("--out", required=True)
    d.add_argument("--thumb", action="store_true", help="small preview served by Openverse itself")
    a = p.parse_args()
    {"search": cmd_search, "get": cmd_get, "download": cmd_download}[a.cmd](a)


if __name__ == "__main__":
    main()
