#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate one or more SEO articles with the DeepSeek API and save them as JSON posts.

Usage:
  python scripts/generate.py                 # generate 1 article from keywords.txt queue
  python scripts/generate.py --count 3       # generate 3 articles
  python scripts/generate.py --keyword "cold brew ratio"
  python scripts/generate.py --dry-run       # no API call, writes a sample article (pipeline test)
  python scripts/generate.py --list          # show queue status
"""
import os, sys, json, re, time, argparse, datetime, hashlib, urllib.request, urllib.error, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTENT = os.path.join(ROOT, "content", "posts")
COVERS = os.path.join(ROOT, "site", "static", "covers")
QUEUE = os.path.join(ROOT, "keywords.txt")

def load_env():
    env_path = os.path.join(ROOT, ".env")
    if os.path.isfile(env_path):
        for line in open(env_path, encoding="utf-8"):
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            k, v = k.strip(), v.strip().strip('"').strip("'")
            if k and (k not in os.environ or not os.environ.get(k)):
                os.environ[k] = v

def load_cfg():
    with open(os.path.join(ROOT, "config.json"), encoding="utf-8") as f:
        return json.load(f)

def slugify(s):
    s = re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
    return re.sub(r"-+", "-", s)

def load_queue():
    items = []
    if not os.path.isfile(QUEUE):
        return items
    for line in open(QUEUE, encoding="utf-8"):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = [x.strip() for x in line.split("|")]
        kw = parts[0]
        cluster = parts[1] if len(parts) > 1 and parts[1] else "Brewing Ratios"
        intent = parts[2] if len(parts) > 2 and parts[2] else "informational"
        hint = parts[3] if len(parts) > 3 else ""
        items.append({"keyword": kw, "cluster": cluster, "intent": intent, "hint": hint})
    return items

def load_posts():
    posts = []
    if os.path.isdir(CONTENT):
        for fn in sorted(os.listdir(CONTENT)):
            if fn.endswith(".json"):
                try:
                    posts.append(json.load(open(os.path.join(CONTENT, fn), encoding="utf-8")))
                except Exception:
                    pass
    return posts

# ------------------------------------------------------------------ cover svg
PALETTES = [
    ("#3b2314", "#7a4a24", "#f3e3d0"), ("#2f1b10", "#a35a25", "#f6e7d3"),
    ("#1f2a24", "#5b6e4e", "#f1e9d8"), ("#2b1d2e", "#7b4a63", "#f4e6ee"),
    ("#1c2733", "#3f5d78", "#e9f0f6"), ("#3a2410", "#c07a3e", "#fff3e2"),
]
def xml_esc(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace('"', "&quot;").replace("'", "&apos;"))

def wrap_title(title, width=22, max_lines=3):
    words, lines, cur = title.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 <= width:
            cur = (cur + " " + w).strip()
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = lines[-1].rstrip(".,;:") + "…"
    return lines

def make_cover(slug, title, cluster, brand_name):
    import brand as brandmod
    h = int(hashlib.md5((slug + cluster).encode()).hexdigest(), 16) % len(PALETTES)
    c1, c2, ink = PALETTES[h]
    lines = wrap_title(title)
    tspans = "".join(
        f'<text x="80" y="{318 + i*74}" font-family="Georgia, \'Times New Roman\', serif" font-size="62" font-weight="700" fill="{ink}" filter="url(#tshadow)">{xml_esc(l)}</text>'
        for i, l in enumerate(lines))
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630">
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient>
<radialGradient id="hl" cx="18%" cy="0%" r="75%"><stop offset="0" stop-color="{ink}" stop-opacity="0.20"/><stop offset="1" stop-color="{ink}" stop-opacity="0"/></radialGradient>
<radialGradient id="vg" cx="50%" cy="50%" r="75%"><stop offset="0.55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0.38"/></radialGradient>
<filter id="grain"><feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" stitchTiles="stitch"/><feColorMatrix type="saturate" values="0"/></filter>
<filter id="tshadow" x="-15%" y="-15%" width="130%" height="130%"><feDropShadow dx="0" dy="3" stdDeviation="5" flood-color="#000" flood-opacity="0.38"/></filter>
<filter id="es" x="-25%" y="-25%" width="150%" height="150%"><feDropShadow dx="0" dy="12" stdDeviation="16" flood-color="#000" flood-opacity="0.42"/></filter>
<linearGradient id="goldbar" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ffe7b0"/><stop offset="1" stop-color="#b97a33"/></linearGradient>
{brandmod.emblem_defs("c")}
</defs>
<rect width="1200" height="630" fill="url(#bg)"/>
<rect width="1200" height="630" fill="url(#hl)"/>
<circle cx="1010" cy="140" r="230" fill="{ink}" opacity="0.06"/>
<circle cx="1140" cy="540" r="160" fill="{ink}" opacity="0.07"/>
<g filter="url(#es)">{brandmod.emblem_group("c", 872, 150, 270)}</g>
<text x="80" y="205" font-family="Arial, Helvetica, sans-serif" font-size="22" font-weight="700" letter-spacing="4" fill="{ink}" opacity="0.78">{xml_esc((cluster or "GUIDE").upper())}</text>
{tspans}
<rect x="80" y="556" width="96" height="8" rx="4" fill="url(#goldbar)"/>
<text x="196" y="566" font-family="Arial, Helvetica, sans-serif" font-size="20" font-weight="700" letter-spacing="3" fill="{ink}" opacity="0.72">{xml_esc(brand_name.upper())}</text>
<rect width="1200" height="630" fill="url(#vg)"/>
<rect width="1200" height="630" filter="url(#grain)" opacity="0.10" style="mix-blend-mode:overlay"/>
</svg>'''
    os.makedirs(COVERS, exist_ok=True)
    with open(os.path.join(COVERS, slug + ".svg"), "w", encoding="utf-8") as f:
        f.write(svg)
    return f"covers/{slug}.svg"

# ------------------------------------------------------------------ DeepSeek
def call_deepseek(messages, api_key, model, temperature=0.7, max_tokens=4500):
    url = os.environ.get("DEEPSEEK_BASE_URL", "https://api.deepseek.com").rstrip("/") + "/chat/completions"
    body = json.dumps({"model": model, "messages": messages, "temperature": temperature,
                       "max_tokens": max_tokens, "response_format": {"type": "json_object"}}).encode("utf-8")
    req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"})
    last = None
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", "replace")[:400]
            last = f"HTTP {e.code}: {detail}"
            if e.code in (429, 500, 502, 503, 504):
                time.sleep(4 * (attempt + 1)); continue
            break
        except Exception as e:
            last = str(e); time.sleep(4 * (attempt + 1))
    raise RuntimeError(f"DeepSeek API failed: {last}")

SYSTEM_PROMPT = """You are a senior coffee writer and SEO editor for "Budget Home Coffee", an English blog for beginners who want great coffee at home on a budget.

Write a complete, accurate, practical article in English. Strict rules:
1. Never invent first-hand tests, lab results, awards, or personal anecdotes you cannot support. Write practical guidance based on widely accepted brewing science (SCA ratios, extraction principles). Use "we recommend" / "in our experience with budget gear" sparingly and only in a general, non-fabricated way.
2. Be specific: give grams, ratios (1:15 etc.), temperatures in F and C, brew times, grind sizes, and clear step-by-step instructions.
3. Include at least one Markdown table, at least one bulleted list, and 5-8 H2 sections with descriptive headings.
4. Do NOT include the FAQ inside body_md (return it separately in the faq array with 5 items).
5. Internal links: only if related posts are provided, add 1-2 natural links using RELATIVE Markdown links exactly like [anchor text](../other-post-slug/). Never invent other internal links. Do not include external links.
6. No medical, health-cure or safety-guarantee claims. Mention caffeine only in general terms.
7. Do not invent specific product prices or fake Amazon links. Mention product categories and what to look for; a separate review template handles links.
8. Title: <= 60 characters, front-load the target keyword, no clickbait, no year unless essential. meta_description: 140-155 characters. excerpt: 1-2 sentences, 120-160 characters.
9. body_md: 1200-1600 words. Start with a short intro paragraph that answers the query in the first 2 sentences. Use "## " for H2 and "### " for H3. No H1 (the site adds it).
Return ONLY valid JSON matching the requested schema."""

def user_prompt(cfg, item, related):
    rel = "\n".join(f'- {p["title"]} (slug: {p["slug"]})' for p in related) or "(none yet)"
    clusters = ", ".join(c["name"] for c in cfg.get("clusters", []))
    hint = f"\nSuggested angle/title (optional): {item['hint']}" if item.get("hint") else ""
    return f"""Write the next article for Budget Home Coffee.

Target keyword: {item['keyword']}
Content cluster (pick exactly one from this list): {clusters}  -> preferred: {item['cluster']}
Search intent: {item['intent']}{hint}
Today's date: {datetime.date.today().isoformat()}

Existing related posts (use for 1-2 relative internal links where natural):
{rel}

Return a JSON object with EXACTLY these keys:
{{
 "title": string,
 "slug": string (kebab-case, <= 60 chars, derived from the keyword),
 "meta_description": string,
 "excerpt": string,
 "cluster": string (one of the cluster names above),
 "tags": [3-5 short strings],
 "target_keyword": string,
 "affiliate": boolean (true only if the article recommends buying gear),
 "cover_alt": string,
 "takeaways": [4-5 short strings],
 "body_md": string (Markdown, 1200-1600 words),
 "faq": [{{"q": string, "a": string}} x 5]
}}"""

def sanitize_body(md, valid_slugs):
    """Keep only relative internal links that point to existing posts; strip external links."""
    def repl(m):
        text, url = m.group(1), m.group(2)
        mm = re.match(r"^\.\./([a-z0-9\-]+)/?$", url)
        if mm and mm.group(1) in valid_slugs:
            return f"[{text}](../{mm.group(1)}/)"
        return text
    md = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", repl, md)
    return md

def fix_meta(desc, keyword):
    desc = re.sub(r"\s+", " ", (desc or "").strip())
    if len(desc) > 158:
        cut = desc[:155]
        cut = cut[:cut.rfind(" ")].rstrip(",;:- ")
        desc = cut + "."
    if len(desc) < 70 and keyword:
        desc = (desc + f" Practical tips for {keyword}, with ratios, times and fixes.").strip()
    return desc

def expand_if_short(cfg, data, item, related, api_key, model, min_words=1100, max_words=1650):
    words = len(re.findall(r"\b\w+\b", data.get("body_md", "")))
    if words >= min_words:
        return data
    try:
        msgs = [{"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt(cfg, item, related)},
                {"role": "assistant", "content": json.dumps(data, ensure_ascii=False)},
                {"role": "user", "content": f"The body_md is only {words} words, which is too short. Expand it to {max_words} words (keep the same keyword, title and structure, add concrete numbers, steps, examples and one more H2 section). Return the COMPLETE JSON object again with all keys."}]
        resp = call_deepseek(msgs, api_key, model, max_tokens=5000)
        content = resp["choices"][0]["message"]["content"]
        try:
            d2 = json.loads(content)
        except Exception:
            m = re.search(r"\{.*\}", content, re.S)
            d2 = json.loads(m.group(0)) if m else None
        if d2 and len(re.findall(r"\b\w+\b", d2.get("body_md", ""))) > words:
            u1 = data.get("usage", {}); u2 = resp.get("usage", {})
            d2["usage"] = {"total_tokens": (u1.get("total_tokens") or 0) + (u2.get("total_tokens") or 0)}
            nw = len(re.findall(r"\b\w+\b", d2.get("body_md", "")))
            print(f"    expanded {words} -> {nw} words")
            return d2
    except Exception as e:
        print("    expand failed, keeping original:", e)
    return data

def generate_one(cfg, item, api_key, model, dry=False):
    existing = load_posts()
    used = {p.get("target_keyword", "").lower() for p in existing}
    if item["keyword"].lower() in used and not dry:
        print(f"SKIP (already written): {item['keyword']}")
        return None
    # related posts: same cluster first
    related = [p for p in existing if p.get("cluster") == item["cluster"]][:4] or existing[:4]
    if dry:
        data = {
            "title": f"{item['keyword'].title()} - Test Article",
            "slug": slugify(item["keyword"]),
            "meta_description": "Dry-run sample article generated without calling the DeepSeek API.",
            "excerpt": "This is a dry-run sample used to test the publishing pipeline end to end.",
            "cluster": item["cluster"], "tags": ["sample"], "target_keyword": item["keyword"],
            "affiliate": False, "cover_alt": item["keyword"], "takeaways": ["Sample takeaway one.", "Sample takeaway two."],
            "body_md": f"## What is {item['keyword']}?\n\nThis is a dry-run sample paragraph.\n\n| Method | Ratio |\n|---|---|\n| Pour over | 1:16 |\n| French press | 1:15 |\n\n- Point one\n- Point two\n",
            "faq": [{"q": "Is this a real article?", "a": "No, it is a dry-run sample."}],
            "usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
        }
    else:
        resp = call_deepseek([{"role": "system", "content": SYSTEM_PROMPT},
                              {"role": "user", "content": user_prompt(cfg, item, related)}], api_key, model)
        content = resp["choices"][0]["message"]["content"]
        try:
            data = json.loads(content)
        except Exception:
            m = re.search(r"\{.*\}", content, re.S)
            if not m:
                raise RuntimeError("Model did not return JSON")
            data = json.loads(m.group(0))
        data["usage"] = resp.get("usage", {})
    # normalize
    data["slug"] = slugify(data.get("slug") or item["keyword"])
    data["target_keyword"] = item["keyword"]
    data.setdefault("cluster", item["cluster"])
    data.setdefault("tags", [])
    data.setdefault("faq", [])
    data.setdefault("takeaways", [])
    data.setdefault("affiliate", False)
    data["body_md"] = data.get("body_md", "").strip()
    valid_slugs = {p["slug"] for p in existing}
    if not dry:
        data = expand_if_short(cfg, data, item, related, api_key, model)
    data["body_md"] = sanitize_body(data.get("body_md", "").strip(), valid_slugs)
    data["meta_description"] = fix_meta(data.get("meta_description", ""), item["keyword"])
    words = len(re.findall(r"\b\w+\b", data["body_md"]))
    data["reading_minutes"] = max(3, round(words / 220))
    today = datetime.date.today().isoformat()
    data["date"] = today
    data["updated"] = today
    cover = None
    pex = os.environ.get("PEXELS_API_KEY", "").strip()
    if pex and not dry:
        cover = fetch_pexels(item["keyword"], data["slug"], pex)
    data["cover"] = cover or make_cover(data["slug"], data["title"], data["cluster"], cfg["brand"])
    data["cover_alt"] = data.get("cover_alt") or data["title"]
    data["word_count"] = words
    os.makedirs(CONTENT, exist_ok=True)
    out_path = os.path.join(CONTENT, data["slug"] + ".json")
    if os.path.exists(out_path):
        print(f"SKIP (file exists): {out_path}")
        return None
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    u = data.get("usage", {})
    print(f"OK  [{data['cluster']}] {data['title']}  ({words} words, {data['reading_minutes']} min, tokens={u.get('total_tokens')}) -> content/posts/{data['slug']}.json")
    return data

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--count", type=int, default=1)
    ap.add_argument("--keyword", default="")
    ap.add_argument("--cluster", default="Brewing Ratios")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    load_env()
    cfg = load_cfg()
    queue = load_queue()
    if a.list:
        existing = load_posts()
        used = {p.get("target_keyword", "").lower() for p in existing}
        for i, it in enumerate(queue):
            print(f"{'x' if it['keyword'].lower() in used else ' '} {i+1:>2}. {it['keyword']}  [{it['cluster']} / {it['intent']}]")
        print(f"\nposts: {len(existing)}, queue: {len(queue)}, remaining: {sum(1 for it in queue if it['keyword'].lower() not in used)}")
        return
    api_key = os.environ.get("DEEPSEEK_API_KEY", "").strip()
    model = os.environ.get("DEEPSEEK_MODEL", "deepseek-chat")
    if not a.dry_run and not api_key:
        print("ERROR: DEEPSEEK_API_KEY is missing. Put it in autoblog/.env  (DEEPSEEK_API_KEY=sk-...) or set the env var.")
        sys.exit(1)
    existing = load_posts()
    used = {p.get("target_keyword", "").lower() for p in existing}
    if a.keyword:
        todo = [{"keyword": a.keyword, "cluster": a.cluster, "intent": "informational", "hint": ""}]
    else:
        todo = [it for it in queue if it["keyword"].lower() not in used][:a.count]
    if not todo:
        print("Queue is empty. Add keywords to keywords.txt")
        return
    for it in todo:
        try:
            generate_one(cfg, it, api_key, model, dry=a.dry_run)
        except Exception as e:
            print("FAILED:", it["keyword"], "->", e)
            sys.exit(2)
        if len(todo) > 1:
            time.sleep(2)

if __name__ == "__main__":
    main()
