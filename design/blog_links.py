#!/usr/bin/env python3
"""Tie the blog to the main site: a clear title on /blog/ and a link to Computers & Systems under every article.

The blog in static/blog/ is finished Hugo output built outside this repository, so copying in a new build
wipes these edits. Run `python3 design/blog_links.py` after each new build; running it twice changes nothing.
"""
from pathlib import Path

BLOG = Path(__file__).resolve().parent.parent / "static" / "blog"
TITLE = "Laptop &amp; Computer Blog, Parker, CO - GloWILD"
SECTION_PAGES = {"laptops", "finds", "tags", "about", "page"}
END = '</section><footer class="pt-8 max-w-prose print:hidden">'
MARK = 'id="glowild-help"'
HELP = (f'<p {MARK} class="max-w-prose">Need a hand with a computer at your business? Sergei sets up and fixes '
        'computers, Wi-Fi and printers in and around Parker, CO. '
        '<a href="/services/computers-systems/" style="text-decoration:underline">See Computers &amp; Systems</a>.</p>')

home = BLOG / "index.html"
s = home.read_text()
s = s.replace("<title>GloWILD</title>", f"<title>{TITLE}</title>")
for tag in ('<meta name=title content="GloWILD">', '<meta property="og:title" content="GloWILD">', '<meta name=twitter:title content="GloWILD">'):
    s = s.replace(tag, tag.replace('content="GloWILD"', f'content="{TITLE}"'))
if TITLE not in s:
    raise SystemExit("blog home page: title not found, the blog's markup has changed")
home.write_text(s)

for page in sorted(BLOG.glob("*/*/index.html")):
    if page.parent.name in SECTION_PAGES or page.parent.parent.name == "tags":
        continue
    s = page.read_text()
    if MARK not in s:
        if s.count(END) != 1:
            raise SystemExit(f"{page}: end of article not found, the blog's markup has changed")
        page.write_text(s.replace(END, END + HELP))
    print("linked", page.relative_to(BLOG))
