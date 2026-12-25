#!/usr/bin/env python3
"""Check all HTML relative links and assets plus RSS syntax."""
from html.parser import HTMLParser
from pathlib import Path
import re, json, posixpath
from image_policy import validate_images
from archive import archive_count,archive_route,archive_slice
from urllib.parse import urlsplit,unquote
from xml.etree import ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]/'docs'
class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links=[]
        self.ids=set()
        self.story_visuals=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='img' and 'data-story-image' in a:self.story_visuals.append(a.get('src'))
        for k,v in attrs:
            if k in ('href','src','action') and v:self.links.append(v)
            if k=='id' and v:self.ids.add(v)
def parse(path):
    p=Links()
    p.feed(path.read_text())
    return p
errors=[]
_raw=json.loads((ROOT.parent/'content/news.json').read_text())
stories=[a for a in _raw if a.get('status')=='published']
_pos={a['slug']:i for i,a in enumerate(_raw)}
images=json.loads((ROOT.parent/'content/images.json').read_text())
validate_images(stories,images,ROOT.parent)
def expected_visual(story,rel_page):
    im=images[story['image']]
    return posixpath.relpath(im['local'],str(rel_page.parent)) if im.get('local') else im['url']
pages={page.resolve():parse(page) for page in ROOT.rglob('*.html')}
for prefix in ('','en/'):
    # El orden editorial es el de build.py: primero lo último publicado
    # (published_at y, dentro del día, orden de alta en content/news.json).
    ordered=sorted(stories,key=lambda a:(a.get('published_at') or a['date'],_pos[a['slug']]),reverse=True)
    for n in range(1,archive_count(ordered)+1):
        archive=Path(prefix+archive_route(n)+'index.html')
        actual=pages[(ROOT/archive).resolve()].story_visuals
        expected=[expected_visual(a,archive) for a in archive_slice(ordered,n)]
        if actual!=expected:errors.append((str(archive),'story visuals do not match reviewed manifest/page order'))
    index=json.loads((ROOT/(prefix+'news/archive.json')).read_text())
    if [row['slug'] for row in index]!=[a['slug'] for a in ordered]:errors.append((prefix+'news/archive.json','incomplete or misordered search index'))
    for row,a in zip(index,ordered):
        parser=Links(); parser.feed(row['html'])
        if parser.story_visuals!=[expected_visual(a,Path(prefix+'news/index.html'))]:errors.append((row['slug'],'search index image missing or stale'))
    for a in stories:
        rel_page=Path(prefix+'news/'+a['slug']+'/index.html')
        p=pages.get((ROOT/rel_page).resolve())
        if not p or p.story_visuals!=[expected_visual(a,rel_page)]:errors.append((str(rel_page),'story visual missing or stale'))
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
