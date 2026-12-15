"""Build the title/body files used when opening or updating the review PR.

Usage: python scripts/pr_body.py [base-ref]
Writes pr_title.txt and pr_body.md into the current directory and prints the title.
"""
import datetime
import json
import os
import subprocess
import sys


def main():
    base = sys.argv[1] if len(sys.argv) > 1 else "origin/main"
    files = subprocess.check_output(
        ["git", "diff", "--name-only", f"{base}...HEAD", "--", "content/posts"],
        text=True,
    ).split()
    posts = []
    for f in files:
        if f.endswith(".json") and os.path.exists(f):
            with open(f, encoding="utf-8") as fh:
                posts.append(json.load(fh))

    today = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")
    n = len(posts)
    rows = "\n".join(
        "| {i} | {title} | {cluster} | {wc} | `{slug}` |".format(
            i=i + 1,
            title=p.get("title", ""),
            cluster=p.get("cluster", ""),
            wc=p.get("word_count", ""),
            slug=p.get("slug", ""),
        )
        for i, p in enumerate(posts)
    )

    body = f"""## Draft articles waiting for your review

Generated automatically by DeepSeek on {today} (UTC). {n} new article(s) in this pull request:

| # | Title | Cluster | Words | Slug |
|---|-------|---------|-------|------|
{rows}

### What was already checked (automated QA)
- Word count >= 1100, meta description / title length within limits
- Exactly 5 FAQs, takeaways list, single H1, JSON-LD (Article + FAQPage), cover image
- Internal links point to existing pages, no duplicate slugs / titles / target keywords
- sitemap.xml, rss.xml and navigation / footer links all valid

### What you do
- **Merge this pull request** -> the `deploy` job rebuilds the site, publishes to GitHub Pages and pings IndexNow. That is the only action needed.
- **Close this pull request** -> the drafts are discarded; the next scheduled run starts fresh from `main`.
- Optional: skim the diff under *Files changed*; if you want a tweak, leave a review comment or edit the JSON file directly in the PR.

_This PR is refreshed automatically on the next Mon / Wed / Fri run (15:00 Beijing time) until it is merged or closed._
"""

    with open("pr_body.md", "w", encoding="utf-8") as fh:
        fh.write(body)

    title = f"Draft for review: {today} ({n} new article{'s' if n != 1 else ''})"
    with open("pr_title.txt", "w", encoding="utf-8") as fh:
        fh.write(title)
    print(title)


if __name__ == "__main__":
    main()
