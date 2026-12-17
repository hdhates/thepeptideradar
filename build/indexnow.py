"""Ping IndexNow (Bing, Yandex, Seznam, Naver...) with every URL in sitemap.xml.

Run after a deploy is live: python3 build/indexnow.py
"""
import json
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KEY = "a7afd4f6828444209aaf1e77dfaf3519"
HOST = "thepeptideradar.com"

urls = re.findall(r"<loc>([^<]+)</loc>", (ROOT / "sitemap.xml").read_text(encoding="utf-8"))
body = json.dumps({"host": HOST, "key": KEY, "keyLocation": f"https://{HOST}/{KEY}.txt", "urlList": urls}).encode()
req = urllib.request.Request("https://api.indexnow.org/indexnow", data=body,
                             headers={"Content-Type": "application/json; charset=utf-8"})
with urllib.request.urlopen(req, timeout=20) as r:
    print(f"IndexNow: HTTP {r.status} for {len(urls)} URLs")
