"""Check every internal link, picture and #heading in the built site; stops with an error if one leads nowhere.

Usage: hugo --minify, then  python3 design/link_check.py [built folder, default public]
"""
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else "public")
SITE = "https://glowilds.com"


class Page(HTMLParser):
    def __init__(self, file):
        super().__init__()
        self.ids, self.links = set(), []
        self.feed(file.read_text())

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.ids.add(a.get("id"))
        self.links += [a[k] for k in ("href", "src") if a.get(k)]
        self.links += re.findall(r"url\(['\"]?([^'\")]+)", a.get("style") or "")
        if a.get("property") == "og:image":
            self.links.append(a["content"])


pages = {f: Page(f) for f in ROOT.rglob("*.html")}
assert pages, f"no pages in {ROOT}: build the site first"
broken = set()
for file, page in pages.items():
    for link in page.links:
        u = urlsplit(link.removeprefix(SITE) or "/")
        if u.scheme or u.netloc:
            continue  # another site, or mailto: and tel:
        target = ROOT / unquote(u.path).lstrip("/") if u.path.startswith("/") else file.parent / unquote(u.path) if u.path else file
        if target.is_dir():
            target /= "index.html"
        if not target.exists() or (u.fragment and target in pages and u.fragment not in pages[target].ids):
            broken.add(f"{file.relative_to(ROOT)}: {link}")
if broken:
    sys.exit("Broken links:\n" + "\n".join(sorted(broken)))
print(f"Links: ok ({len(pages)} pages)")
