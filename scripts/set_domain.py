#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Switch the site domain (e.g. from github.io/budgethomecoffee to budgethomecoffee.is-a.dev).
Usage:
  python scripts/set_domain.py --url https://budgethomecoffee.is-a.dev --cname budgethomecoffee.is-a.dev
  python scripts/set_domain.py --url https://markmilk20020610-art.github.io/budgethomecoffee --cname none
"""
import argparse, json, os, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True, help="site root URL, no trailing slash")
    ap.add_argument("--cname", default="", help="custom domain for public/CNAME, or 'none' to remove it")
    a = ap.parse_args()
    cfg_path = os.path.join(ROOT, "config.json")
    cfg = json.load(open(cfg_path, encoding="utf-8"))
    url = a.url.rstrip("/")
    base_path = urllib.parse.urlparse(url).path.rstrip("/")
    cfg["base_url"] = url
    cfg["base_path"] = base_path
    with open(cfg_path, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)
    cname_path = os.path.join(ROOT, "public", "CNAME")
    if a.cname:
        if a.cname.lower() == "none":
            if os.path.exists(cname_path):
                os.remove(cname_path)
            print("CNAME removed")
        else:
            os.makedirs(os.path.dirname(cname_path), exist_ok=True)
            with open(cname_path, "w", encoding="utf-8") as f:
                f.write(a.cname.strip() + "\n")
            print("CNAME ->", a.cname.strip())
    print(f"base_url = {url}\nbase_path = '{base_path}'\nRun: python scripts/build.py")

if __name__ == "__main__":
    main()
