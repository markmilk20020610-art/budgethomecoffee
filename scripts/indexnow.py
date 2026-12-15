#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Notify IndexNow (Bing / Yandex / Naver / Seznam) about new URLs in dist/sitemap.xml."""
import os, re, json, argparse, urllib.request, urllib.error, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=20, help="max article URLs to submit")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    cfg = json.load(open(os.path.join(ROOT, "config.json"), encoding="utf-8"))
    sm_path = os.path.join(ROOT, "dist", "sitemap.xml")
    if not os.path.isfile(sm_path):
        print("No dist/sitemap.xml - run scripts/build.py first"); return
    base = cfg["base_url"].rstrip("/")
    host = urllib.parse.urlparse(base).netloc
    key = cfg.get("indexnow_key", "")
    locs = re.findall(r"<loc>([^<]+)</loc>", open(sm_path, encoding="utf-8").read())
    urls = [u for u in locs if "/posts/" in u and not u.rstrip("/").endswith("/posts")][:a.limit]
    if not urls:
        print("No article URLs found"); return
    payload = {"host": host, "key": key, "keyLocation": f"{base}/{key}.txt", "urlList": urls}
    if a.dry_run:
        print("DRY-RUN payload:", json.dumps(payload, indent=1)); return
    req = urllib.request.Request("https://api.indexnow.org/indexnow", data=json.dumps(payload).encode("utf-8"),
                                 headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            print(f"IndexNow submitted {len(urls)} URLs -> HTTP {r.status}")
    except urllib.error.HTTPError as e:
        print(f"IndexNow HTTP {e.code}: {e.read().decode('utf-8', 'replace')[:300]}")
    except Exception as e:
        print("IndexNow error:", e)

if __name__ == "__main__":
    main()
