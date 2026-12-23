#!/usr/bin/env python3
"""Check all HTML relative links and assets plus RSS syntax."""
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.parse import urlsplit,unquote
from xml.etree import ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]/'docs'
class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links=[]
        self.ids=set()
    def handle_starttag(self,tag,attrs):
        for k,v in attrs:
            if k in ('href','src','action') and v:self.links.append(v)
            if k=='id' and v:self.ids.add(v)
def parse(path):
    p=Links()
    p.feed(path.read_text())
    return p
errors=[]
pages={page.resolve():parse(page) for page in ROOT.rglob('*.html')}
for page,p in pages.items():
    for href in p.links:
        u=urlsplit(href)
        if u.scheme or u.netloc:continue
        target=(page.parent/unquote(u.path)).resolve() if u.path else page
        if target.is_dir():target=target/'index.html'
        if not target.is_file():
            errors.append((str(page.relative_to(ROOT)),href))
            continue
        if u.fragment and target in pages and unquote(u.fragment) not in pages[target].ids:
            errors.append((str(page.relative_to(ROOT)),href+' (missing fragment)'))
for css in ROOT.rglob('*.css'):
    for ref in re.findall(r'url\(\s*[\"\']?([^\"\')]+)',css.read_text()):
        u=urlsplit(ref.strip())
        if u.scheme or u.netloc or not u.path:continue
        target=(css.parent/unquote(u.path)).resolve()
        if not target.is_file():errors.append((str(css.relative_to(ROOT)),ref))
for p in ROOT.rglob('*.xml'):ET.parse(p)
if errors:
    for row in errors:print(row)
    raise SystemExit(1)
print(f'Validated {len(list(ROOT.rglob("*.html")))} HTML pages, relative links, stylesheet assets and XML feeds.')
