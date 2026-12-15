#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""QA checker for the built site (run after build.py --local).
Checks: content fields, word counts, meta lengths, covers, duplicate slugs,
broken internal links/assets, nav/footer links, single H1, JSON-LD validity,
sitemap/RSS coverage, orphan pages.
Usage: python scripts/check_site.py
"""
import os, re, json, sys, glob, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(ROOT, "dist_local")
POSTS = os.path.join(ROOT, "content", "posts")

errors, warns = [], []

def err(m): errors.append(m)
def warn(m): warns.append(m)

def target_exists(url_path):
    p = url_path.split("#")[0].split("?")[0]
    if not p.startswith("/"):
        return True  # relative links inside markdown handled separately
    rel = p.lstrip("/")
    cand = os.path.join(DIST, rel)
    if p.endswith("/") or rel == "":
        return os.path.isfile(os.path.join(cand, "index.html"))
    return os.path.isfile(cand) or os.path.isfile(os.path.join(cand, "index.html"))

def main():
    cfg = json.load(open(os.path.join(ROOT, "config.json"), encoding="utf-8"))
    clusters = {c["name"] for c in cfg["clusters"]}
    # ---------- content checks
    posts, slugs, titles, keywords = [], set(), {}, {}
    for fn in sorted(os.listdir(POSTS)):
        if fn.endswith(".json"):
            posts.append(json.load(open(os.path.join(POSTS, fn), encoding="utf-8")))
    slugs = {p["slug"] for p in posts}
    if len(slugs) != len(posts):
        err("duplicate slug detected")
    for p in posts:
        slug = p["slug"]
        t = p["title"]
        if t in titles:
            err(f"duplicate title: {t}")
        titles[t] = slug
        kw = p.get("target_keyword", "")
        if kw in keywords:
            err(f"duplicate target keyword: {kw}")
        keywords[kw] = slug
        for f in ["title", "meta_description", "excerpt", "body_md", "cluster", "date", "cover"]:
            if not p.get(f):
                err(f"{slug}: missing field {f}")
        if p.get("cluster") not in clusters:
            err(f"{slug}: unknown cluster {p.get('cluster')}")
        wc = len(re.findall(r"\b\w+\b", p.get("body_md", "")))
        if wc < 1100:
            warn(f"{slug}: only {wc} words (<1100)")
        md = len(p.get("meta_description", ""))
        if md > 160:
            err(f"{slug}: meta_description {md} chars (>160)")
        if md < 70:
            warn(f"{slug}: meta_description short ({md} chars)")
        if len(t) > 68:
            warn(f"{slug}: title {len(t)} chars (>68)")
        if len(p.get("faq", [])) < 4:
            err(f"{slug}: faq only {len(p.get('faq', []))}")
        if len(p.get("takeaways", [])) < 3:
            warn(f"{slug}: takeaways only {len(p.get('takeaways', []))}")
        cov = os.path.join(ROOT, "site", "static", p.get("cover", ""))
        if not os.path.isfile(cov):
            err(f"{slug}: cover missing {p.get('cover')}")
        # markdown links inside body
        for m in re.finditer(r"\]\(([^)\s]+)\)", p.get("body_md", "")):
            u = m.group(1)
            if u.startswith("http"):
                err(f"{slug}: external link in body: {u}")
            elif u.startswith("../"):
                tgt = u[3:].strip("/")
                if tgt not in slugs:
                    err(f"{slug}: broken internal link {u}")
            else:
                err(f"{slug}: unexpected link format {u}")
    if len(posts) < 15:
        warn(f"only {len(posts)} posts")

    # ---------- HTML checks
    html_files = [f for f in glob.glob(os.path.join(DIST, "**", "*.html"), recursive=True)]
    linked = set()
    for f in html_files:
        rel = os.path.relpath(f, DIST).replace("\\", "/")
        h = open(f, encoding="utf-8").read()
        if h.count("<h1") != 1:
            err(f"{rel}: h1 count = {h.count('<h1')}")
        if "<title>" not in h or "<meta name=\"description\"" not in h:
            err(f"{rel}: missing title/description")
        if 'rel="canonical"' not in h:
            err(f"{rel}: missing canonical")
        for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', h, re.S):
            try:
                json.loads(m.group(1))
            except Exception as e:
                err(f"{rel}: invalid JSON-LD: {e}")
        for m in re.finditer(r'(?:href|src)="([^"]+)"', h):
            u = html.unescape(m.group(1))
            if u.startswith(("http://", "https://", "mailto:", "#", "data:")):
                continue
            if not u.startswith("/"):
                # resolve relative URL against the current page directory
                base_dir = os.path.dirname(rel)
                resolved = os.path.normpath(os.path.join(base_dir, u.split("#")[0])).replace("\\", "/")
                if resolved.startswith(".."):
                    err(f"{rel}: relative URL escapes site root {u}")
                    continue
                if not target_exists("/" + resolved):
                    err(f"{rel}: broken relative link {u} -> {resolved}")
                else:
                    linked.add(resolved + ("index.html" if (resolved.endswith("/") or resolved == "") else ""))
                continue
            if not target_exists(u):
                err(f"{rel}: broken link/asset {u}")
            tgt = u.split("#")[0].lstrip("/")
            if tgt.endswith("/") or tgt == "":
                linked.add((tgt + "index.html") if tgt else "index.html")
            else:
                linked.add(tgt)
    # orphan html pages (not linked from anywhere)
    for f in html_files:
        rel = os.path.relpath(f, DIST).replace("\\", "/")
        if rel in ("404.html",):
            continue
        if rel not in linked:
            warn(f"orphan page (no inbound link): {rel}")
    # ---------- sitemap / rss
    sm = open(os.path.join(DIST, "sitemap.xml"), encoding="utf-8").read()
    locs = re.findall(r"<loc>([^<]+)</loc>", sm)
    for p in posts:
        if not any(u.endswith(f"/posts/{p['slug']}/") for u in locs):
            err(f"sitemap missing post {p['slug']}")
    rss = open(os.path.join(DIST, "rss.xml"), encoding="utf-8").read()
    if rss.count("<item>") != min(20, len(posts)):
        err(f"rss item count {rss.count('<item>')} != {min(20, len(posts))}")
    # ---------- report
    print(f"posts={len(posts)} html={len(html_files)} sitemap_urls={len(locs)}")
    if warns:
        print("\nWARNINGS:")
        for w in warns: print("  -", w)
    if errors:
        print("\nERRORS:")
        for e in errors: print("  -", e)
        sys.exit(1)
    print("\nOK: no errors" + (f", {len(warns)} warnings" if warns else ""))

if __name__ == "__main__":
    main()
