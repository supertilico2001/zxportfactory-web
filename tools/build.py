#!/usr/bin/env python3
"""Build a static, bilingual editorial website. Only published records are rendered."""
from pathlib import Path
import json, html, shutil, posixpath, hashlib, re
from datetime import date, datetime, timezone
from xml.etree import ElementTree as ET
from email.utils import format_datetime
from urllib.parse import urlencode
from image_policy import validate_images
from publication import local_publication, publication, publication_day as pubday, publication_key
from forum import render_forum
from archive import PAGE_SIZE, archive_route, archive_count, archive_slice

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'docs'
BASE='https://supertilico2001.github.io/zxportfactory-web/'
REPO='https://github.com/supertilico2001/zxportfactory-web'
FORUM=REPO+'/discussions'
ITCH='https://caviarseries.itch.io/'
ITCH_CATALOGUE=ITCH+'zx-port-factory'
_raw=json.loads((ROOT/'content/news.json').read_text())
items=[a for _,a in sorted(
    ((i,a) for i,a in enumerate(_raw) if a['status']=='published'),
    key=lambda row: publication_key(row[1],row[0]),
    reverse=True,
)]
images=json.loads((ROOT/'content/images.json').read_text())
sources=json.loads((ROOT/'content/sources.json').read_text())
music=[m for m in json.loads((ROOT/'content/music.json').read_text()) if m.get('status')=='published']
sections=json.loads((ROOT/'content/sections.json').read_text())
studio_games=json.loads((ROOT/'content/studio.json').read_text())
for a in items:
    assert a['url'].startswith('https://') and a['slug'] and a['es']['title'] and a['en']['title']
    assert a['image'] in images
assert len({a['slug'] for a in items})==len(items)
validate_images(items,images)
esc=lambda s:html.escape(str(s),quote=True)
CATS={'all':('Todas','All'),'games':('Juegos y ports','Games & ports'),'ports':('Ports y conversiones','Ports & conversions'),'homebrew':('Homebrew','Homebrew'),'hardware':('Hardware','Hardware'),'arcade':('Recreativas','Arcade'),'news':('Noticias','News'),'ai':('IA en desarrollo','AI-assisted'),'ai-news':('Actualidad IA','AI news'),'development':('Desarrollo','Development'),'emulation':('Emulación','Emulation'),'preservation':('Preservación','Preservation'),'culture':('Cultura retro','Retro culture'),'events':('Agenda','Events'),'downloads':('Descargas','Downloads')}
PLATFORMS=[('ZX Spectrum','ZX Spectrum','spectrum'),('Commodore Amiga','Commodore Amiga','amiga'),('Amstrad','Amstrad','amstrad'),('Consolas','Consoles','ps1'),('Arcade','Arcade','arcade'),('Todas las plataformas','All platforms','all')]
ICONS={
'spectrum':'<rect x="3" y="6" width="24" height="17" rx="1"/><path d="M6 17h18M7 10h3m2 0h3m2 0h3m2 0h2M7 14h3m2 0h3m2 0h3m2 0h2"/>',
'amiga':'<rect x="4" y="4" width="22" height="15" rx="2"/><path d="M15 19v4M9 26h12M7 7h16v9H7z"/>',
'amstrad':'<rect x="4" y="8" width="22" height="15" rx="2"/><path d="M7 13h7m-3-3v6m8-3h4m-2 5h4"/>',
'ps1':'<path d="M6 11h18c3 0 5 5 4 9-1 3-4 3-6 0l-2-2H10l-2 2c-2 3-5 3-6 0-1-4 1-9 4-9Z"/><path d="M8 13v6m-3-3h6m10-2h1m2 3h1"/>',
'arcade':'<path d="M9 3h14l2 8-4 7 3 9H6l3-9-3-7Z"/><path d="M9 7h13l-2 9H11zM10 20h10m-5-2v4"/>',
'all':'<rect x="4" y="4" width="9" height="9"/><rect x="17" y="4" width="9" height="9"/><rect x="4" y="17" width="9" height="9"/><rect x="17" y="17" width="9" height="9"/>'}
def tr(lang,es,en):return es if lang=='es' else en
def cat(lang,key):return CATS.get(key,CATS['news'])[0 if lang=='es' else 1]
def route(lang,r=''):return ('en/' if lang=='en' else '')+r
def link(fromdir,target):return posixpath.relpath(target or '.',fromdir or '.')+('/' if target.endswith('/') or target=='' else '')
def versioned_asset(fd,name):
    source=ROOT/'src'/name
    if not source.is_file():source=OUT/'assets'/name
    version=hashlib.sha256(source.read_bytes()).hexdigest()[:12]
    return link(fd,'assets/'+name)+'?v='+version
def lr(lang,fromdir,r=''):return link(fromdir,route(lang,r))
def write(path,content):
    p=OUT/path
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(content,encoding='utf-8')
def date_fmt(lang,d):
    v=date.fromisoformat(d)
    m=['ene','feb','mar','abr','may','jun','jul','ago','sep','oct','nov','dic'] if lang=='es' else ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
    return f'{v.day} {m[v.month-1]} {v.year}'
def publication_label(lang, story):
    value = local_publication(story)
    if not isinstance(value, datetime):
        return date_fmt(lang, value.isoformat())
    day = date_fmt(lang, value.date().isoformat())
    clock = value.strftime('%H:%M %Z')
    return f'<time datetime="{esc(story["published_at"])}">{day} {tr(lang, "a las", "at")} {clock}</time>'

def date_full(lang,d):
    v=date.fromisoformat(d)
    return date_fmt(lang,d)
def brand(lang,fd):
    return f'<a class="brand" href="{lr(lang,fd)}" aria-label="Caviar Series"><span class="brand-lockup"><img src="{versioned_asset(fd,"caviarseries-logo.jpg")}" width="1200" height="600" alt="Caviar Series · caviarseries.com · retro computing"></span></a>'
def header(lang,r,fd):
    alternate='en' if lang=='es' else 'es'
    nav=[
        ('','Portada','Home'),('news/','Noticias','News'),
        ('Retro','Retro',[
            ('news/?filter=games','Juegos y ports','Games & ports'),
            ('news/?filter=hardware','Hardware','Hardware'),('platforms/','Plataformas','Platforms'),
            ('emulation/','Emulación y descargas','Emulation & downloads'),
            ('preservation/','Preservación','Preservation'),('agenda/','Agenda','Calendar')]),
        ('IA','AI',[
            ('ai/','Actualidad IA','AI news'),('lab/','Laboratorio IA','AI lab'),
            ('music/','Música IA','AI Music')]),
        ('Multimedia','Media',[
            ('blog/','Blog','Blog'),('tv/','Vídeo y pódcast','Video & podcasts')]),
        ('community/','Foro','Forum'),('studio/','ZX Port Factory','ZX Port Factory')]
    def nhref(p):
        if '?' in p:
            a,b=p.split('?',1);return lr(lang,fd,a)+'?'+b
        return lr(lang,fd,p)
    section_route = "" if r.startswith("page/") else {"downloads/":"emulation/","podcast/":"tv/"}.get(r,r)
    def navlink(p,x,y):
        active=p==section_route or (p=='news/' and r.startswith('news/') and r!='news/')
        return f'<a href="{esc(nhref(p))}"'+(' class="active"'+(' aria-current="page"' if p==r else '') if active else '')+f'>{tr(lang,x,y)}</a>'
    parts=[]
    for p,x,y in nav:
        if isinstance(y,list):
            active=any(q==section_route for q,_,_ in y)
            parts.append(f'<details class="nav-group'+(' active' if active else '')+f'"><summary>{tr(lang,p,x)}</summary><div class="nav-dropdown">{"".join(navlink(*item) for item in y)}</div></details>')
        else:parts.append(navlink(p,x,y))
    navhtml=''.join(parts)
    return f'''<a href="#main" class="skip">{tr(lang,"Saltar al contenido","Skip to content")}</a>
<div class="topbar"><div class="wrap"><span>{tr(lang,"EDICIÓN INTERNACIONAL · EST. 2026","INTERNATIONAL EDITION · EST. 2026")}</span><div class="top-links"><a href="{lr(lang,fd,"about/")}">{tr(lang,"Quiénes somos","About")}</a><a href="{lr(lang,fd,"feed.xml")}">RSS</a><span class="lang"><a class="{"active" if lang=="es" else ""}" href="{lr("es",fd,r)}" lang="es">ES</a><a class="{"active" if lang=="en" else ""}" href="{lr("en",fd,r)}" lang="en">EN</a></span></div></div></div>
<header class="masthead"><div class="wrap">{brand(lang,fd)}<div class="mast-actions"><a class="button" href="{lr(lang,fd,"community/")}">{tr(lang,"Únete a la comunidad","Join the community")} →</a></div></div></header>
<nav class="nav" aria-label="{tr(lang,"Navegación principal","Main navigation")}"><div class="wrap"><button class="menu-open" type="button" aria-controls="primary-links" aria-expanded="false"><span class="menu-icon" aria-hidden="true"></span>{tr(lang,"Menú","Menu")}</button><div class="nav-links" id="primary-links">{navhtml}</div><button class="search-open" data-search-open><span class="search-icon" aria-hidden="true"></span>{tr(lang,"Buscar","Search")}</button></div></nav>
<dialog id="search-dialog" class="search-dialog"><button class="close" type="button" aria-label="{tr(lang,"Cerrar","Close")}" data-close>×</button><h2>{tr(lang,"Busca en Caviar Series","Search Caviar Series")}</h2><form action="{lr(lang,fd,"news/")}" method="get"><input name="q" type="search" aria-label="{tr(lang,"Buscar noticias","Search stories")}" placeholder="{tr(lang,"Juego, plataforma, autor…","Game, platform, creator…")}"><button class="button">{tr(lang,"Buscar","Search")}</button></form></dialog>'''
def footer(lang,fd):
    return f'''<footer class="footer"><div class="wrap"><div class="footer-grid"><div>{brand(lang,fd)}<p>{tr(lang,"Un medio independiente para quienes siguen jugando, conservando y creando en el universo retro.","An independent magazine for everyone still playing, preserving and creating in the retro universe.")}</p></div><div class="minor"><strong>{tr(lang,"Explora","Explore")}</strong><a href="{lr(lang,fd,"news/")}">{tr(lang,"Noticias y análisis","News & features")}</a><a href="{lr(lang,fd,"music/")}">{tr(lang,"Música IA","AI Music")}</a><a href="{lr(lang,fd,"community/")}">{tr(lang,"Comunidad","Community")}</a><a href="{lr(lang,fd,"about/")}">{tr(lang,"Política editorial y créditos","Editorial policy & credits")}</a><a href="{lr(lang,fd,"feed.xml")}">{tr(lang,"Canal RSS","RSS feed")}</a><a href="{lr(lang,fd,"legal/")}">{tr(lang,"Aviso legal","Legal notice")}</a><a href="{lr(lang,fd,"privacy/")}">{tr(lang,"Política de privacidad","Privacy policy")}</a><a href="{lr(lang,fd,"cookies/")}">{tr(lang,"Política de cookies","Cookie policy")}</a><a href="{lr(lang,fd,"advertising/")}">{tr(lang,"Publicidad y transparencia","Advertising & transparency")}</a></div><div class="minor"><strong>{tr(lang,"Síguenos","Follow us")}</strong><div class="social-list"><a href="{ITCH}" rel="noopener noreferrer">Caviar Series · itch.io ↗</a><span>YouTube</span><span>TikTok</span><span>Instagram</span><span>Facebook</span><span>Discord</span><span>X</span></div><small>{tr(lang,"Canales sociales propios en preparación.","Official social channels are in preparation.")}</small></div></div><div class="copyright">© 2026 Caviar Series · {tr(lang,"Las marcas y juegos citados pertenecen a sus titulares. Ilustraciones de portada y música generadas con IA.","All referenced brands and games belong to their owners. Cover and music illustrations: AI-generated editorial photography.")}</div></div></footer>'''
def schema_json(lang,r,title,desc,story=None,image=None):
    canonical=BASE+route(lang,r)
    org=BASE+'#organization'
    site=BASE+'#website'
    graph=[
        {"@type":"Organization","@id":org,"name":"Caviar Series","url":BASE,
         "logo":{"@type":"ImageObject","url":BASE+"assets/caviarseries-logo.jpg"}},
        {"@type":"WebSite","@id":site,"name":"Caviar Series","url":BASE,
         "inLanguage":["es","en"],"publisher":{"@id":org}},
        {"@type":"WebPage","@id":canonical+"#webpage","url":canonical,
         "name":title,"description":desc,"inLanguage":lang,"isPartOf":{"@id":site}}
    ]
    if story:
        article={"@type":"NewsArticle","@id":canonical+"#article","headline":title,
                 "description":desc,"inLanguage":lang,"url":canonical,
                 "mainEntityOfPage":{"@id":canonical+"#webpage"},
                 "author":{"@id":org},"publisher":{"@id":org},
                 "image":[image],"citation":[story["url"]]+[q["url"] for q in story.get("related_sources",[])],"articleSection":cat(lang,story["category"])}
        # Only publish schema dates when the editorial publication date is explicitly recorded.
        # The existing date value is the selected source's date, not guaranteed to be the site's publication date.
        if story.get("published_at"):article["datePublished"]=story["published_at"]
        if story.get("modified_at"):article["dateModified"]=story["modified_at"]
        graph.append(article)
    return json.dumps({"@context":"https://schema.org","@graph":graph},ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')

def page(lang,r,title,desc,body,story=None):
    fd=route(lang,r).rstrip('/')
    canonical=BASE+route(lang,r)
    path=route(lang,r)+'index.html'
    alternate='en' if lang=='es' else 'es'
    # Keep the editorial headline intact; concise search titles can be curated per language.
    full_title=(story[lang].get('seo_title',title) if story else title)+' · Caviar Series'
    if story:desc=story[lang].get('seo_description',desc)
    if story:
        im=images[story["image"]]
        share_image=BASE+im["local"] if im.get("local") else im["url"]
        share_alt=image_alt(lang,im)+' · '+image_label(lang,im)
    elif r=='music/':
        share_image=BASE+'assets/music-studio.webp'
        share_alt=tr(lang,"Estación musical retro, ilustración editorial","Retro music workstation, editorial illustration")
    else:
        share_image=BASE+'assets/caviarseries-logo.jpg'
        share_alt='Caviar Series · retro computing'
    og_type='article' if story else 'website'
    schema=schema_json(lang,r,title,desc,story,share_image)
    # Public Google Search Console URL-prefix ownership tag. Keep on the root homepage.
    verification='<meta name="google-site-verification" content="O1ypfQi3pZvRfkGQRT2_fcWFxoH1zM2W9P3YWhlCb0k" />' if lang=="es" and not r else ""
    home_style=f'<link rel="stylesheet" href="{versioned_asset(fd,"home.css")}">' if not r else ''
    editorial_style = (
        f'<link rel="stylesheet" href="{versioned_asset(fd,"editorial.css")}">'
        if not r or r.startswith('page/') or story else ''
    )
    archive_assets = ''
    if r == 'news/' or r.startswith('news/page/'):
        archive_assets = (f'<link rel="stylesheet" href="{versioned_asset(fd, "archive-filters.css")}">'
                          f'<script src="{versioned_asset(fd, "archive-filters.js")}" defer></script>')
    ad_style=f'<link rel="stylesheet" href="{versioned_asset(fd,"retelia.css")}">' if not r or story else ''
    doc=f'''<!doctype html><html lang="{lang}"><head><meta charset="utf-8">{verification}<meta name="viewport" content="width=device-width, initial-scale=1"><meta name="theme-color" content="#101116"><title>{esc(full_title)}</title><meta name="description" content="{esc(desc)}"><link rel="canonical" href="{canonical}"><link rel="alternate" hreflang="{alternate}" href="{BASE+route(alternate,r)}"><link rel="alternate" hreflang="{lang}" href="{canonical}"><link rel="alternate" hreflang="x-default" href="{BASE+route("es",r)}"><link rel="alternate" type="application/rss+xml" href="{lr(lang,fd,"feed.xml")}"><meta property="og:type" content="{og_type}"><meta property="og:site_name" content="Caviar Series"><meta property="og:title" content="{esc(full_title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:image" content="{esc(share_image)}"><meta property="og:image:alt" content="{esc(share_alt)}"><meta property="og:url" content="{canonical}"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{esc(full_title)}"><meta name="twitter:description" content="{esc(desc)}"><meta name="twitter:image" content="{esc(share_image)}"><meta name="twitter:image:alt" content="{esc(share_alt)}"><script type="application/ld+json">{schema}</script><link rel="icon" href="{versioned_asset(fd,"caviarseries-icon.svg")}"><link rel="preload" href="{link(fd,"assets/fonts/zx-spectrum-unicode.woff")}" as="font" type="font/woff" crossorigin><link rel="stylesheet" href="{versioned_asset(fd,"style.css")}">{home_style}{ad_style}{editorial_style}<script src="{versioned_asset(fd,"app.js")}" defer></script>{archive_assets}</head><body>{header(lang,r,fd)}<main id="main" class="wrap">{body}</main>{footer(lang,fd)}</body></html>'''
    write(path,doc)
def image_src(im,fd):
    return link(fd,im['local']) if im.get('local') else im['url']
def image_alt(lang,im):
    return im["alt_"+lang]
def image_label(lang,im):
    if im['kind']=='source_preview':
        if im['origin']=='official':return tr(lang,"Fuente oficial","Official source")
        if im['origin']=='release':return tr(lang,"Ficha del proyecto","Project release")
        return tr(lang,"Reportaje original","Original report")
    if im['kind']=='editorial_illustration':return tr(lang,"Ilustración editorial","Editorial illustration")
    return tr(lang,"Foto relacionada","Related photo") if im['relation']=='related' else tr(lang,"Imagen del producto","Product image")
def image_credit(im):
    credit=f'<a href="{esc(im["page"])}" rel="noopener noreferrer">{esc(im["credit"])}</a>'
    if im.get('license_url'):credit+=f' · <a href="{esc(im["license_url"])}">{esc(im["license"])}</a>'
    return credit
def visual(lang,im,fd,lazy=True):
    loading=' loading="lazy" decoding="async"' if lazy else ' decoding="async"'
    return f'<img data-story-image src="{esc(image_src(im,fd))}" alt="{esc(image_alt(lang,im))}" width="{im["width"]}" height="{im["height"]}"{loading} referrerpolicy="no-referrer"><span class="image-unavailable" hidden>{tr(lang,"Imagen no disponible · abrir fuente","Image unavailable · open source")}</span>'
def story_figure(lang,im,fd):
    label=image_label(lang,im)
    return f'<figure class="article-photo"><a class="article-visual" href="{esc(im["page"])}" rel="noopener noreferrer" aria-label="{tr(lang,"Abrir la fuente de la imagen","Open image source")}: {esc(image_alt(lang,im))}">{visual(lang,im,fd,False)}</a><figcaption>{esc(label)}: {esc(image_alt(lang,im))}. {image_credit(im)}</figcaption></figure>'
def card(lang,a,fd,heading="h3"):
    im=images[a['image']]
    target=lr(lang,fd,'news/'+a['slug']+'/')
    ai_label=f'<span class="category">{cat(lang,"ai")}</span>' if a.get('ai_assisted') else ''
    # A source-declared social preview is a link to that exact source, not a local copy.
    art_target=im["page"] if im["kind"]=="source_preview" else target
    art_action=tr(lang,"Abrir la fuente","Open source") if im["kind"]=="source_preview" else tr(lang,"Leer noticia","Read story")
    if isinstance(publication(a), datetime):
        card_date = publication_label(lang,a)
    else:
        card_date = f'<time datetime="{a["date"]}">{date_fmt(lang,a["date"])}</time>'
    return f'''<article class="card" data-ai="{str(bool(a.get('ai_assisted'))).lower()}" data-category="{esc(a["category"])}" data-platform="{esc(a["platform"])}" data-topics="{esc(" ".join(a.get("topics",[])))}"><a class="card-art story-media" href="{esc(art_target)}" rel="noopener noreferrer" aria-label="{art_action}: {esc(a[lang]["title"])}">{visual(lang,im,fd)}<span class="image-label">{image_label(lang,im)} ↗</span></a><div class="card-body"><div class="card-meta"><span class="category">{cat(lang,a["category"])}</span><span>{esc(a["platform"])}</span>{ai_label}</div><{heading}><a href="{target}">{esc(a[lang]["title"])}</a></{heading}><p>{esc(a[lang]["summary"])}</p><div class="card-source"><span>{card_date}<span class="source-name">{esc(a["source"])}</span></span><a href="{target}" aria-label="{tr(lang,"Leer","Read")}: {esc(a[lang]["title"])}">{tr(lang,"Leer","Read")} →</a></div></div></article>'''
def filters(lang):
    groups = [
        ('Retro', 'Retro', ('games', 'ports', 'homebrew', 'hardware', 'arcade')),
        ('IA', 'AI', ('ai-news', 'ai')),
        ('Técnica', 'Technical', ('development', 'emulation')),
        ('Cultura', 'Culture', ('preservation', 'culture', 'events', 'downloads')),
    ]

    def control(key):
        active = key == 'all'
        return (f'<button type="button" class="filter{" active" if active else ""}" '
                f'data-filter="{key}" aria-pressed="{str(active).lower()}">{cat(lang, key)}</button>')

    dropdowns = ''.join(
        f'<details class="filter-group" name="archive-filters"><summary>{tr(lang, es, en)}</summary>'
        f'<div class="filter-options">{"".join(control(key) for key in keys)}</div></details>'
        for es, en, keys in groups
    )
    label = tr(lang, 'Filtrar noticias', 'Filter news')
    return f'<div class="filters archive-filters" role="group" aria-label="{label}">{control("all")}{dropdowns}</div>'
def newsgrid(lang,fd,rows,heading="h3"):
    return '<div class="news-grid">'+''.join(card(lang,x,fd,heading) for x in rows)+'</div><p id="empty-results" class="empty" hidden>'+tr(lang,'No se han encontrado noticias para esta búsqueda.','No stories match this search.')+'</p>'
def newsfeed(lang,fd,rows,heading="h3"):
    groups=[]
    for day in dict.fromkeys(pubday(a) for a in rows):
        groups.append(f'<section class="date-group"><h2 class="feed-date"><time datetime="{day}">{date_fmt(lang,day)}</time></h2>'+''.join(card(lang,a,fd,heading) for a in rows if pubday(a)==day)+'</section>')
    return '<div class="news-grid news-feed">'+''.join(groups)+'</div><p id="empty-results" class="empty" hidden>'+tr(lang,'No se han encontrado noticias para esta búsqueda.','No stories match this search.')+'</p>'
def home_route(n):
    return "" if n == 1 else f"page/{n}/"

def archive_pagination(lang,fd,n,total,route_for=archive_route):
    if total<=1:return ''
    def anchor(i,label,rel=''):
        destination = lr(lang, fd, route_for(i))
        if route_for is home_route and i == 1:
            destination += '#latest'
        return f'<a href="{destination}"'+(f' rel="{rel}"' if rel else '')+f'>{label}</a>'
    last_visible = min(total, max(5, n+2)) if route_for is home_route else min(total, n+2)
    pages=sorted({1,total,*range(max(1,n-2),last_visible+1)})
    links=[]
    if n>1:links.append(anchor(n-1,tr(lang,'← Más recientes','← Newer'),'prev'))
    last=0
    for i in pages:
        if last and i>last+1:links.append('<span aria-hidden="true">…</span>')
        links.append(f'<span aria-current="page">{i}</span>' if i==n else anchor(i,str(i)))
        last=i
    if n<total:links.append(anchor(n+1,tr(lang,'Más antiguas →','Older →'),'next'))
    return f'<nav class="archive-pagination" aria-label="{tr(lang,"Páginas de noticias","News pages")}">{"".join(links)}</nav>'
def editorial_rail(lang,fd):
    links=[('ai/','Actualidad IA','AI news'),('lab/','Laboratorio retro + IA','Retro & AI lab'),('emulation/','Emulación y descargas','Emulation & downloads'),('preservation/','Preservación','Preservation'),('agenda/','Agenda retro','Retro calendar'),('news/?filter=games','Juegos y ports','Games & ports'),('news/?filter=hardware','Hardware retro','Retro hardware'),('news/?filter=arcade','Recreativas','Arcade'),('platforms/','Todas las plataformas','All platforms')]
    def href(r):
        path,sep,query=r.partition('?')
        return lr(lang,fd,path)+sep+query
    topics=''.join(f'<a href="{href(r)}">{tr(lang,es,en)} <span aria-hidden="true">→</span></a>' for r,es,en in links)
    return f'<aside class="editorial-rail" aria-label="{tr(lang,"Explorar la revista","Explore the magazine")}"><section class="rail-panel"><h2>{tr(lang,"Explora la escena","Explore the scene")}</h2><div class="rail-links">{topics}</div></section><section class="rail-panel rail-studio"><span class="rail-kicker">Slider &amp; Wolfman</span><h2>ZX Port Factory</h2><p>{tr(lang,"Nuestro estudio de conversiones y desarrollo retro.","Our retro development and porting studio.")}</p><a href="{lr(lang,fd,"studio/")}">{tr(lang,"Visitar el estudio","Visit the studio")} →</a></section><section class="rail-panel"><h2>{tr(lang,"La comunidad","The community")}</h2><div class="rail-links"><a href="{lr(lang,fd,"community/")}">{tr(lang,"Foro retro e IA","Retro & AI forum")} →</a><a href="{lr(lang,fd,"music/")}">{tr(lang,"Música IA","AI Music")} →</a><a href="{lr(lang,fd,"tv/")}">{tr(lang,"Vídeo y pódcast","Video & podcasts")} →</a><a href="{lr(lang,fd,"feed.xml")}">RSS →</a></div></section></aside>'
def retelia_banner(lang, fd, placement):
    if placement == 'cover':
        category, artwork = 'componentes-de-ordenador', 'componentes-studio'
        title = tr(lang, 'El próximo PC empieza aquí.', 'Your next PC starts here.')
        action = tr(lang, 'Ver componentes', 'Browse components')
    else:
        category, artwork = 'perifericos/monitores', 'monitor-studio'
        title = tr(lang, 'Cambia de perspectiva.', 'Change your perspective.')
        action = tr(lang, 'Ver monitores', 'Browse monitors')
    assets = 'assets/retelia/'
    label = tr(lang, 'Publicidad', 'Advertisement')
    return f'''<aside class="retelia-banner retelia-banner--{placement}" aria-label="{label} · Retelia">
      <a href="https://retelia.com/{category}" rel="sponsored noreferrer">
        <div class="retelia-banner__copy">
          <div class="retelia-banner__brand">
            <img src="{link(fd, assets+'logo.svg')}" width="27" height="27" alt="">
            <strong>Retelia</strong><small>{label}</small>
          </div>
          <strong class="retelia-banner__headline">{title}</strong>
          <span class="retelia-banner__cta">{action} <span aria-hidden="true">↗</span></span>
        </div>
        <div class="retelia-banner__art" aria-hidden="true">
          <img src="{versioned_asset(fd,'retelia/'+artwork+'.webp')}" width="960" height="540" loading="lazy" decoding="async" alt="">
        </div>
      </a>
    </aside>'''
def cover(lang,fd,rows):
    return '<section class="cover-section"><div class="cover-heading"><h1>'+tr(lang,'La escena retro, hoy','The retro scene, today')+'</h1><a href="'+lr(lang,fd,'news/')+'">'+tr(lang,'Todas las noticias','All news')+' →</a></div><div class="cover-mosaic">'+card(lang,rows[0],fd,'h2')+'<div class="cover-secondary">'+''.join(card(lang,a,fd,'h2') for a in rows[1:])+'</div></div></section>'
def highlight_text(text,phrases):
    if not phrases:return esc(text)
    pattern='('+'|'.join(re.escape(x) for x in sorted(phrases,key=len,reverse=True))+')'
    return ''.join(f'<strong class="story-highlight">{esc(part)}</strong>' if i%2 else esc(part) for i,part in enumerate(re.split(pattern,text)))
def sectionhead(lang,title,fd,target=None):
    anchor=f'<a href="{lr(lang,fd,target)}">{tr(lang,"Ver todo","View all")} →</a>' if target else ''
    return f'<div class="section-head"><h2>{title}</h2>{anchor}</div>'
def platforms(lang,fd):
    p=[]
    for es,en,key in PLATFORMS:
        query= '' if key=='all' else ('?filter=console' if key=='ps1' else '?filter='+{'spectrum':'ZX Spectrum','amiga':'Commodore Amiga','amstrad':'Amstrad','arcade':'arcade'}[key].replace(' ','%20'))
        p.append(f'<a class="platform platform-{key}" href="{lr(lang,fd,"news/")}{query}"><svg viewBox="0 0 30 30" aria-hidden="true">{ICONS[key]}</svg><span>{tr(lang,es,en)} →</span></a>')
    for label,query in [('Commodore 64','C64'),('MSX','MSX'),('Atari','Atari'),('PC DOS / Windows','dos'),('Nintendo / Game Boy','Nintendo'),('Sega','Sega'),('PlayStation','PlayStation'),('Neo Geo','Neo Geo')]:
        p.append(f'<a class="platform platform-all" href="{lr(lang,fd,"news/")}?{urlencode({"filter":query})}"><span>{esc(label)} →</span></a>')
    return '<div class="platform-grid">'+''.join(p)+'</div>'
def feature(lang,fd):
    return f'''<div class="feature-grid"><article class="feature feature-music"><div><h3>{tr(lang,"Música IA","AI Music")}</h3><p>{tr(lang,"Bandas sonoras, chiptune y música retro creada con inteligencia artificial.","Soundtracks, chiptune and retro music created with artificial intelligence.")}</p><a class="button" href="{lr(lang,fd,"music/")}">{tr(lang,"Explorar música","Explore music")} →</a></div></article><div class="feature-stack"><article class="feature feature-podcast"><div class="feature-icon" aria-hidden="true">◉</div><div><h3>Podcast</h3><p>{tr(lang,"Conversaciones con desarrolladores e historias de la escena.","Conversations with developers and stories from the scene.")}</p><a href="{lr(lang,fd,"podcast/")}">{tr(lang,"Escuchar podcast","Explore podcast")} →</a></div></article><article class="feature feature-tv"><div class="feature-icon" aria-hidden="true">▶</div><div><h3>Retro TV</h3><p>{tr(lang,"Gameplays, comparativas y reportajes de la comunidad.","Gameplay, comparisons and features from the community.")}</p><a href="{lr(lang,fd,"tv/")}">{tr(lang,"Explorar vídeos","Explore videos")} →</a></div></article><article class="feature feature-forum"><div class="feature-icon" aria-hidden="true">▦</div><div><h3>{tr(lang,"Comunidad y foro","Community & forum")}</h3><p>{tr(lang,"Comparte tus proyectos, dudas y descubrimientos.","Share your projects, questions and discoveries.")}</p><a href="{lr(lang,fd,"community/")}">{tr(lang,"Entrar al foro","Open the forum")} →</a></div></article></div></div>'''
def studio(lang,fd):
    return f'''<section class="section studio"><div><div class="studio-tag">{tr(lang,"Desarrollo propio · Slider & Wolfman","In-house development · Slider & Wolfman")}</div><h2>ZX Port Factory</h2><p>{tr(lang,"Nuestro estudio de conversiones y experimentación retro. Un espacio propio dentro de una revista que también celebra el trabajo de todos los demás creadores.","Our own retro porting and experimentation studio. A dedicated space within a magazine that also celebrates the work of every other creator.")}</p></div><a class="button" href="{lr(lang,fd,"studio/")}">{tr(lang,"Visitar el estudio","Visit the studio")} →</a></section>'''
def intro(lang,title,desc,eyebrow=None):
    return f'<div class="page-head">{f"<div class=eyebrow>{eyebrow}</div>" if eyebrow else ""}<h1>{title}</h1><p>{desc}</p></div>'
def prune_paged_directories(lang, path, total):
    old=OUT/route(lang, path)
    if old.is_dir():
        for folder in old.iterdir():
            if folder.is_dir() and folder.name.isdigit() and (int(folder.name)<2 or int(folder.name)>total):
                shutil.rmtree(folder)

transparency_pages = json.loads((ROOT / 'content/transparency.json').read_text(encoding='utf-8'))
for lang in ('es','en'):
    for info in transparency_pages:
        entry = info[lang]
        title, description = entry['title'], entry['description']
        sections_html = ''.join(
            f'<h2>{esc(heading)}</h2><p>{paragraph}</p>'
            for heading, paragraph in entry['sections']
        )
        body = intro(lang, title, description) + f'<section class="prose">{sections_html}</section>'
        page(lang, info['route'], title, description, body)
    # Feature the newest story; older pinned stories cannot displace newer editions.
    top=items[:3]
    if len(top)==3 and len({a['platform'] for a in top})<3:
        alternate=next((a for a in items[3:9] if a['date']==top[2]['date'] and a['platform'] not in {b['platform'] for b in top}),None)
        if alternate:top=top[:2]+[alternate]
    latest = [a for a in items if a not in top]
    home_page_size = 6
    home_total = max(1, (len(latest) + home_page_size - 1) // home_page_size)
    home_title = tr(lang, 'Noticias, homebrew y cultura retro', 'News, homebrew and retro culture')
    home_description = tr(lang, 'Noticias y lanzamientos de videojuegos retro, homebrew, ports, hardware, microordenadores, consolas clásicas y recreativas.', 'Discover retro gaming news, homebrew releases, game ports, classic consoles, home computers, arcade games and hardware.')
    prune_paged_directories(lang, 'page/', home_total)
    for n in range(1, home_total+1):
        home_path = home_route(n)
        fd = route(lang, home_path).rstrip('/')
        start = (n-1) * home_page_size
        rows = latest[start:start+home_page_size]
        latest_title = tr(lang, 'Últimas noticias', 'Latest news')
        pagination = archive_pagination(lang, fd, n, home_total, home_route)
        label = f'{tr(lang, "Página", "Page")} {n}'
        if n == 1:
            heading = sectionhead(lang, latest_title, fd, 'news/')
            before = cover(lang, fd, top) + retelia_banner(lang, fd, 'cover')
            after = '<section class="section">'+sectionhead(lang,tr(lang,'Explora por plataforma','Explore by platform'),fd,'platforms/')+platforms(lang,fd)+'</section><section class="section">'+sectionhead(lang,tr(lang,'Más allá de las noticias','Beyond the news'),fd)+feature(lang,fd)+'</section>'+studio(lang,fd)
        else:
            heading = f'<div class="section-head"><h1>{latest_title} <span class="meta">· {label}</span></h1></div>'
            before = after = ''
        listing = f'<section id="latest" class="section">{heading}<div class="editorial-layout"><div>{newsfeed(lang, fd, rows)}{pagination}</div>{editorial_rail(lang, fd)}</div></section>'
        title = home_title if n == 1 else f'{latest_title} · {label}'
        description = home_description if n == 1 else f'{label} · {home_description}'
        page(lang, home_path, title, description, before+listing+after)
    # Real crawlable pages; search fetches the complete archive only when needed.
    archive_dir=route(lang,'news/').rstrip('/')
    total=archive_count(items)
    archive_index=[{'slug':a['slug'],'date':pubday(a),'day':date_fmt(lang,pubday(a)),
        'category':a['category'],'platform':a['platform'],'topics':a.get('topics',[]),
        'ai':bool(a.get('ai_assisted')),'text':a[lang]['title']+' '+a[lang]['summary']+' '+a['source']+' '+a['platform'],
        'html':card(lang,a,archive_dir)} for a in items]
    write(route(lang,'news/archive.json'),json.dumps(archive_index,ensure_ascii=False,separators=(',',':')))
    prune_paged_directories(lang, 'news/page/', total)
    for n in range(1,total+1):
        r=archive_route(n);fd=route(lang,r).rstrip('/')
        title=tr(lang,'Todas las noticias','All news')+(f' · {tr(lang,"Página","Page")} {n}' if n>1 else '')
        description=tr(lang,'La actualidad de los juegos, las conversiones, las máquinas y la comunidad retro.','The latest in games, ports, machines and the retro community.')
        meta=tr(lang,'Últimas noticias de juegos retro, nuevos ports, conversiones, homebrew, hardware y recreativas. Explora la actualidad por sistema.','Latest retro gaming news, new ports, homebrew, hardware and arcade releases. Browse the scene by platform.')
        if n>1:meta=f'{tr(lang,"Página","Page")} {n} · '+meta
        rows=archive_slice(items,n)
        range_text=f'{(n-1)*PAGE_SIZE+1 if rows else 0}–{min(n*PAGE_SIZE,len(items))} {tr(lang,"de","of")} {len(items)}'
        search=f'<div class="archive-search"><input type="search" id="news-search" placeholder="{tr(lang,"Buscar por título, juego o plataforma…","Search title, game or platform…")}" aria-label="{tr(lang,"Buscar noticias","Search news")}"></div>'
        stats=f'<p class="meta archive-stats" aria-live="polite"><span id="result-count">{len(items)}</span> {tr(lang,"resultados","results")} · <span id="archive-range">{range_text}</span></p>'
        body=intro(lang,title,description)+search+filters(lang)+stats+f'<div class="editorial-layout"><div id="archive-results" data-archive-index="{lr(lang,fd,"news/archive.json")}" data-archive-root="{lr(lang,fd,"news/")}" data-page-size="{PAGE_SIZE}">'+newsfeed(lang,fd,rows)+archive_pagination(lang,fd,n,total)+f'<p id="archive-error" class="notice" hidden>{tr(lang,"No se ha podido cargar el archivo completo. Inténtalo de nuevo.","The complete archive could not be loaded. Please try again.")}</p></div>'+editorial_rail(lang,fd)+'</div>'
        page(lang,r,tr(lang,'Noticias','News')+(f' · {tr(lang,"Página","Page")} {n}' if n>1 else ''),meta,body)
    for sec in sections:
        r=sec['route'];fd=route(lang,r).rstrip('/');d=sec[lang]
        selected=[a for a in items if a['category']==sec['topic'] or sec['topic'] in a.get('topics',[]) or (sec['topic']=='ai-lab' and (a.get('ai_assisted') or 'development' in a.get('topics',[]))) or (sec['topic']=='preservation' and a['category']=='culture')]
        body=intro(lang,esc(d['title']),esc(d['description']))+f'<section class="prose"><p>{esc(d["intro"])}</p></section>'
        if r == 'emulation/':
            body+=f'<p><a class="button-secondary" href="{lr(lang,fd,"downloads/")}">{tr(lang,"Ir a Retro Descargas","Browse retro downloads")} →</a></p>'
        elif r == 'downloads/':
            body+=f'<p><a class="button-secondary" href="{lr(lang,fd,"emulation/")}">{tr(lang,"Ver emulación y herramientas","Browse emulation and tools")} →</a></p>'
        if selected:
            body+='<section class="section">'+sectionhead(lang,tr(lang,'Noticias y proyectos','News & projects'),fd)+newsfeed(lang,fd,selected)+'</section>'
        else:
            body+=f'<p class="notice">{tr(lang,"Pronto publicaremos artículos propios en esta sección.","Original articles in this section are coming soon.")}</p>'
        if sec.get('briefs'):
            briefs=''.join(f'<li><time datetime="{b["date"]}">{date_fmt(lang,b["date"])}</time> · <a href="{esc(b["url"])}" rel="noopener noreferrer">{esc(b[lang]["title"])} ↗</a><p>{esc(b[lang]["text"])}</p></li>' for b in sec['briefs'])
            body+=f'<section class="section prose"><h2>{tr(lang,"Radar de anuncios oficiales","Official announcement radar")}</h2><p>{tr(lang,"Selección editorial de enlaces externos; no son pruebas propias ni artículos de la revista.","Editorial selection of external links; not our own tests or original magazine articles.")}</p><ul>{briefs}</ul></section>'
        body+=f'<p><a href="{lr(lang,fd,"community/")}">{tr(lang,"Debatir y proponer novedades en el foro","Discuss and suggest news in the forum")} →</a></p>'
        page(lang,r,d['title'],d['description'],body)
    r='platforms/';fd=route(lang,r).rstrip('/')
    body=intro(lang,tr(lang,'Todas las plataformas','All platforms'),tr(lang,'De los microordenadores de 8 y 16 bits a las consolas clásicas y las máquinas arcade.','From 8- and 16-bit home computers to classic consoles and arcade cabinets.'))+platforms(lang,fd)+f'<section class="section prose"><h2>{tr(lang,"Cobertura en expansión","Growing coverage")}</h2><p>{tr(lang,"ZX Spectrum, Spectrum Next, Amiga, Amstrad, Commodore 64, MSX, Atari, BBC Micro, PC DOS, Nintendo, Sega, Sony, Neo Geo y recreativas. Envíanos noticias de cualquier sistema en el foro.","ZX Spectrum, Spectrum Next, Amiga, Amstrad, Commodore 64, MSX, Atari, BBC Micro, DOS PC, Nintendo, Sega, Sony, Neo Geo and arcade. Submit news about any system in the forum.")}</p><p><a href="{FORUM}">{tr(lang,"Proponer una noticia","Submit a story")} ↗</a></p></section>'
    body+=f'<section class="section prose"><h2>{tr(lang,"Noticias por sistema","Stories by system")}</h2><ul>'
    for a in items:
        body+=f'<li><strong>{esc(a["platform"])}</strong> · <a href="{lr(lang,fd,"news/"+a["slug"]+"/")}">{esc(a[lang]["title"])}</a></li>'
    body+='</ul></section>'
    page(lang,r,tr(lang,'Plataformas','Platforms'),tr(lang,'Descubre noticias y juegos de ZX Spectrum, Spectrum Next, Commodore Amiga, Amstrad, consolas clásicas y máquinas arcade.','Explore retro news and games for ZX Spectrum, Spectrum Next, Commodore Amiga, Amstrad, classic consoles and arcade systems.'),body)
    r='blog/';fd=route(lang,r).rstrip('/')
    body=intro(lang,tr(lang,'Blog editorial','Editorial blog'),tr(lang,'Opinión, reportajes, entrevistas y cultura retro.','Opinion, features, interviews and retro culture.'))+f'<article class="article-body"><h2 style="margin:15px 0">{tr(lang,"Una casa para toda la escena retro","A home for the entire retro scene")}</h2><p>{tr(lang,"Caviar Series nace con una idea: dar visibilidad a las personas que siguen desarrollando, preservando y disfrutando de los sistemas clásicos. ZX Port Factory, el laboratorio de ports y conversiones de Slider y Wolfman, forma parte de nuestro ADN, pero la revista mira mucho más allá de nuestros proyectos.","Caviar Series has a simple purpose: to spotlight the people who keep developing, preserving and enjoying classic systems. ZX Port Factory, Slider and Wolfman’s porting lab, is part of our identity, but the magazine looks far beyond our own projects.")}</p><p>{tr(lang,"Queremos reunir el homebrew de microordenador, los ports de consola, la preservación de recreativas, el hardware y las historias de sus creadores. Las fuentes y sus autores siempre tendrán el protagonismo que merecen.","We want to bring together home-computer homebrew, console ports, arcade preservation, hardware and the stories of their creators. Sources and creators will always receive the recognition they deserve.")}</p><p><a href="{lr(lang,fd,"about/")}">{tr(lang,"Conoce nuestra política editorial","Read our editorial policy")} →</a></p></article>'
    page(lang,r,tr(lang,'Blog editorial','Editorial blog'),tr(lang,'Reportajes, opinión, entrevistas y cultura de videojuegos retro, dedicados a sus desarrolladores y a la preservación de sistemas clásicos.','Features, opinion, interviews and retro gaming culture, celebrating developers and the preservation of classic systems.'),body)
    r='podcast/';fd=route(lang,r).rstrip('/')
    body=intro(lang,'Caviar Series Podcast',tr(lang,'Conversaciones sobre desarrollo, hardware, historia y actualidad retro.','Conversations about development, hardware, history and retro news.'))+f'<p><a class="button-secondary" href="{lr(lang,fd,"tv/")}">{tr(lang,"Ver vídeos en Retro TV","Watch videos on Retro TV")} →</a></p>'+f'<div class="notice">{tr(lang,"Nuestro primer episodio está en preparación. Aún no hay episodios propios publicados.","Our first episode is in preparation. No original episodes have been published yet.")}</div><section class="prose"><h2>{tr(lang,"Podcast de la comunidad","Community podcasts")}</h2><p><a href="https://www.elmundodelspectrum.com/">{tr(lang,"El Mundo del Spectrum","El Mundo del Spectrum")} ↗</a> — {tr(lang,"actualidad y cultura del Spectrum.","Spectrum news and culture.")}</p><h2>{tr(lang,"Propón un invitado o un tema","Suggest a guest or topic")}</h2><p><a href="{FORUM}">{tr(lang,"Comparte tu idea en el foro","Share your idea in the forum")} ↗</a></p></section>'
    body+=f'<section class="section prose"><h2>{tr(lang,"Qué queremos conversar","What we want to discuss")}</h2><p>{tr(lang,"Buscamos conversaciones con quienes desarrollan juegos nuevos, adaptan clásicos, reparan máquinas o preservan software. Nos interesan tanto los retos técnicos de los sistemas originales como las decisiones creativas detrás de una conversión: controles, memoria, gráficos y sonido.","We want to talk to people making new games, adapting classics, repairing machines or preserving software. We are interested in both the constraints of original hardware and the creative decisions behind a port: controls, memory, graphics and sound.")}</p><p>{tr(lang,"Si estás trabajando en un proyecto, cuéntanos qué plataforma utilizas, qué dificultad has resuelto y dónde podemos conocer tu trabajo. Mientras preparamos el programa, consulta los proyectos cubiertos por la revista y propón preguntas en el foro.","If you are working on a project, tell us the platform, a problem you solved and where readers can find your work. While the show is being prepared, explore projects covered by the magazine and suggest questions in the forum.")}</p><ul><li><a href="{lr(lang,fd,"news/")}">{tr(lang,"Noticias y proyectos de la escena retro","Retro scene news and projects")}</a></li><li><a href="{lr(lang,fd,"studio/")}">{tr(lang,"Conversiones de Caviar Series","Caviar Series ports")}</a></li></ul></section>'
    page(lang,r,tr(lang,'Podcast de videojuegos retro','Retro gaming podcast'),tr(lang,'El espacio de podcast de Caviar Series: conversaciones sobre historia, hardware, programación, videojuegos y la comunidad retro.','Caviar Series’ podcast section: conversations about history, hardware, game development and the retro gaming community.'),body)
    r='tv/';fd=route(lang,r).rstrip('/')
    body=intro(lang,'Retro TV',tr(lang,'Vídeos, lanzamientos, gameplays y documentales de la escena.','Videos, releases, gameplay and documentaries from the scene.'))+f'<p><a class="button-secondary" href="{lr(lang,fd,"podcast/")}">{tr(lang,"Explorar el pódcast","Explore the podcast")} →</a></p>'+f'<div class="notice">{tr(lang,"Los canales oficiales de Caviar Series están en preparación. Aquí iremos reuniendo nuestros vídeos y selecciones de la comunidad.","Official Caviar Series channels are in preparation. This is where our videos and community picks will appear.")}</div><section class="prose"><h2>{tr(lang,"Selección de la comunidad","Community pick")}</h2><p><a href="https://www.youtube.com/watch?v=zGwI1e2INY8" rel="noopener noreferrer">Super NES – Nintendo Classics – December 2026 Game Updates ↗</a></p><p>{tr(lang,"Vídeo publicado por Nintendo. Enlace externo; no es una producción de Caviar Series.","Video published by Nintendo. External link; not a Caviar Series production.")}</p></section>'
    body+=f'<section class="section prose"><h2>{tr(lang,"Qué encontrarás en Retro TV","What Retro TV will cover")}</h2><p>{tr(lang,"Queremos reunir demostraciones de juegos nuevos y conversiones, comparativas de versiones, pruebas en hardware real y vídeos de preservación. Identificaremos la plataforma y el autor de cada vídeo, y diferenciaremos el contenido propio de los enlaces a otros creadores.","We aim to bring together demonstrations of new games and ports, version comparisons, real-hardware tests and preservation videos. We will identify each video's platform and creator and distinguish our own productions from links to other creators.")}</p><p>{tr(lang,"¿Has grabado una prueba en un ZX Spectrum, un Amiga, una consola o una recreativa? Comparte el enlace, el modelo exacto y la versión probada. Si estás leyendo una noticia, puedes seguir el enlace original para conocer el material publicado por su autor.","Have you recorded a test on a ZX Spectrum, Amiga, console or arcade cabinet? Share the link, exact model and version tested. When reading a story, follow its original source to find material published by the creator.")}</p><ul><li><a href="{lr(lang,fd,"news/")}">{tr(lang,"Novedades y lanzamientos","News and releases")}</a></li><li><a href="{lr(lang,fd,"community/")}">{tr(lang,"Compartir vídeos con la comunidad","Share videos with the community")}</a></li></ul></section>'
    page(lang,r,tr(lang,'Retro TV · Vídeos y gameplays','Retro TV · Video and gameplay'),tr(lang,'Selección de vídeos, novedades, gameplays y documentales de videojuegos retro, consolas clásicas y escenas de desarrollo independiente.','Selected retro gaming videos, news, gameplay and documentaries covering classic consoles and independent game development.'),body)
    r='music/';fd=route(lang,r).rstrip('/')
    music_cards=[]
    for m in music:
        tags=' · '.join(esc(t) for t in m.get('tags',[]))
        typ=tr(lang,'Selección externa','External selection') if m.get('type')=='external' else tr(lang,'Original · Música IA','Original · AI Music')
        player=''
        if m.get('audio'):
            player=f'<audio controls preload="metadata" src="{link(fd,m["audio"])}" aria-label="{esc(m[lang]["title"])}"></audio>'
        external=f'<a class="button-secondary" href="{esc(m["url"])}" rel="noopener noreferrer">{tr(lang,"Escuchar en la web original","Listen on original site")} ↗</a>' if m.get('url') else ''
        music_cards.append(f'<article class="music-card"><div class="music-art" aria-hidden="true"><div class="record-disc"><i></i></div><div class="signal-bars"><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i></div></div><div class="music-copy"><div class="meta category">{typ} · {tags}</div><h2>{esc(m[lang]["title"])}</h2><div class="meta">{esc(m["artist"])}</div><p>{esc(m[lang]["description"])}</p>{player}{external}</div></article>')
    body=intro(lang,tr(lang,'Música IA','AI Music'),tr(lang,'El sonido del pasado, creado con las herramientas del futuro. Bandas sonoras originales, chiptune, synthwave y música para videojuegos retro.','The sound of the past, created with the tools of the future. Original soundtracks, chiptune, synthwave and music for retro games.'))
    body+=f'<section class="music-banner"><div><h2>{tr(lang,"Del chip al algoritmo.","From chip to algorithm.")}</h2><p>{tr(lang,"Un espacio para descubrir nuevas composiciones, conocer procesos creativos y dar voz a músicos y desarrolladores de la comunidad.","A place to discover new compositions, explore creative processes and showcase musicians and developers from the community.")}</p><a class="button" href="{FORUM}">{tr(lang,"Envíanos tu música","Submit your music")} ↗</a></div><div class="music-equalizer" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i></div></section>'
    body+='<section class="section">'+sectionhead(lang,tr(lang,'Escucha y descubre','Listen & discover'),fd)+('<div class="music-list">'+''.join(music_cards)+'</div>' if music_cards else f'<p class="notice">{tr(lang,"La biblioteca está en preparación.","The library is in preparation.")}</p>')+'</section>'
    body+=f'<section class="section"><div class="section-head"><h2>{tr(lang,"Explora sonidos","Explore sounds")}</h2></div><div class="music-genres"><div><h3>Chiptune / 8-bit</h3><p>{tr(lang,"Ondas y arpegios inspirados en la informática clásica.","Waves and arpeggios inspired by classic computing.")}</p></div><div><h3>16-bit / Tracker</h3><p>{tr(lang,"La cultura sonora de Amiga y las consolas de 16 bits.","The sound culture of Amiga and 16-bit consoles.")}</p></div><div><h3>Synthwave</h3><p>{tr(lang,"Sintetizadores, ritmos electrónicos y estética ochentera.","Synthesizers, electronic rhythms and a vintage aesthetic.")}</p></div><div><h3>{tr(lang,"Bandas sonoras","Soundtracks")}</h3><p>{tr(lang,"Composiciones originales para juegos, demos y proyectos retro.","Original compositions for games, demos and retro projects.")}</p></div></div></section>'
    body+=f'<section class="section studio"><div><h2>{tr(lang,"Comparte tus creaciones","Share your creations")}</h2><p>{tr(lang,"Envíanos un enlace a tu tema, título, género, proceso de IA utilizado y créditos. Solo publicaremos material original o con autorización para su uso; las selecciones externas enlazan a su fuente. La biblioteca de temas propios se está preparando.","Send us a link to your track, title, genre, AI process and credits. We will only publish original material or material authorised for use; external selections link to their source. Our original-track library is in preparation.")}</p></div><a class="button" href="{FORUM}">{tr(lang,"Proponer una canción","Submit a track")} ↗</a></section>'
    page(lang,r,tr(lang,'Música IA','AI Music'),tr(lang,'Descubre música retro creada con IA, chiptune, synthwave y bandas sonoras originales para juegos y demos. Comparte tus creaciones.','Explore AI-generated retro music, chiptune, synthwave and original soundtracks for games and demos. Share your own creations.'),body)
    r='community/';fd=route(lang,r).rstrip('/')
    body=render_forum(lang,lr(lang,fd,'news/'),lr(lang,fd,'about/'))
    page(lang,r,tr(lang,'Foro retro e IA','Retro & AI forum'),tr(lang,'Foro internacional de Caviar Series: IA aplicada al retro, microordenadores, consolas, homebrew, hardware y comunidad.','Caviar Series’ international forum: AI-assisted retro, classic computers, consoles, homebrew, hardware and community.'),body)
    r='studio/';fd=route(lang,r).rstrip('/')
    body=intro(lang,'ZX Port Factory',tr(lang,'Slider & Wolfman · Laboratorio de puertos y conversiones de Caviar Series.','Slider & Wolfman · Caviar Series’ own porting and conversion lab.'))+f'<div class="studio"><div><div class="studio-tag">ZX Spectrum · Commodore Amiga</div><h2>{tr(lang,"Conversiones y experimentación retro","Retro ports and experimentation")}</h2><p>{tr(lang,"Aquí compartiremos los avances del estudio, las pruebas técnicas y los enlaces a sus publicaciones. También damos espacio a otros desarrolladores en la sección de noticias.","Here we will share the studio's developments, technical tests and publication links. We also showcase other developers in the news section.")}</p></div><div class="studio-links"><a class="button" href="{ITCH}">{tr(lang,"Ver todos los juegos","Browse all games")} ↗</a><a class="button-secondary" href="{ITCH_CATALOGUE}">{tr(lang,"Catálogo ZX Port Factory","ZX Port Factory catalogue")} ↗</a></div></div>'
    body+=f'<section class="section prose"><h2>{tr(lang,"Juegos y conversiones del estudio","Games and ports from the studio")}</h2><p>{tr(lang,"Este catálogo reúne los proyectos de ZX Port Factory publicados en itch.io. Antes de descargar, comprueba los requisitos de memoria, el modelo compatible y las instrucciones de cada ficha; algunas ediciones se actualizan con nuevas pruebas y correcciones.","This catalogue gathers Caviar Series projects published on itch.io. Before downloading, check the memory requirements, supported model and instructions on each project page; some editions receive updates as testing and fixes continue.")}</p>'
    for group,heading in [('amiga','Commodore Amiga'),('spectrum','ZX Spectrum')]:
        body+=f'<h3>{heading}</h3><ul>'
        for g in studio_games:
            if g['group']!=group:continue
            body+=f'<li><a href="{esc(g["url"])}" rel="noopener noreferrer">{esc(g["title"])} ↗</a> · {esc(g["platform"])}. {esc(g[lang])}</li>'
        body+='</ul>'
    body+=f'<p>{tr(lang,"Consulta siempre la ficha original para conocer el estado de cada versión.","Always check the original project page for its current release status.")} <a href="{ITCH_CATALOGUE}">{tr(lang,"Catálogo original de Caviar Series","Original ZX Port Factory catalogue")} ↗</a>.</p><h2>{tr(lang,"Participa en las pruebas","Help test the projects")}</h2><p>{tr(lang,"Si pruebas una conversión, puedes comunicar el modelo de máquina, la configuración, el archivo descargado y los pasos para reproducir cualquier incidencia. Queremos que cada publicación sea fácil de evaluar tanto en emuladores como en equipos originales.","If you test a port, share the machine model, configuration, downloaded file and steps to reproduce any issue. We want every release to be easy to evaluate on emulators and original machines alike.")} <a href="{lr(lang,fd,"community/")}">{tr(lang,"Ir a la comunidad","Visit the community")}</a>.</p></section>'
    page(lang,r,tr(lang,'ZX Port Factory · Juegos y conversiones','ZX Port Factory · Games and ports'),tr(lang,'ZX Port Factory, Slider y Wolfman: conversiones y experimentación para ZX Spectrum y Commodore Amiga. Explora nuestro catálogo en itch.io.','ZX Port Factory, Slider and Wolfman: game ports and experiments for ZX Spectrum and Commodore Amiga. Browse our catalogue on itch.io.'),body)
    r='about/';fd=route(lang,r).rstrip('/')
    credits=''.join(f'<li>{esc(image_alt(lang,v))} — {image_credit(v)}</li>' for v in images.values())
    body=intro(lang,tr(lang,'Acerca de Caviar Series','About Caviar Series'),tr(lang,'Revista independiente y bilingüe de retro e IA. ZX Port Factory es nuestro laboratorio de ports y conversiones.','An independent, bilingual magazine about retro computing and AI. ZX Port Factory is our porting and conversion lab.'))+f'<div class="prose"><h2>{tr(lang,"Política editorial","Editorial policy")}</h2><p>{tr(lang,"Publicamos artículos originales con contexto histórico y técnico, detalles comprobables y enlaces identificados a las fuentes. Distinguimos hechos confirmados, información atribuida y opinión. No reproducimos artículos completos ni copiamos imágenes de terceros sin permiso o licencia. Las vistas previas enlazan a la página que ha designado esa imagen para compartir; no se almacenan en nuestro servidor. Cada noticia tiene una imagen específica y revisada. Las imágenes relacionadas deben identificarse como tales, nunca como capturas reales.","We publish original articles with historical and technical context, verifiable details and clearly identified source links. We distinguish confirmed facts, attributed information and opinion. We do not reproduce full articles or copy third-party images without permission or a suitable licence. Linked previews point to the source page that designated the image for sharing; they are not stored on our server. Each story uses a distinct, reviewed visual. Related images must be labelled as such, never as actual screenshots.")}</p><p>{tr(lang,"El proyecto incorpora asistencia de IA para descubrir noticias, preparar borradores y traducir. La redacción automática puede publicar noticias ordinarias verificadas bajo controles editoriales; las entradas excepcionales siguen pendientes de revisión humana. Corrige o aporta información en el foro.","The project uses AI assistance to discover news, prepare drafts and translate them. Automated editors may publish verified ordinary news under editorial controls; exceptional entries still require human review. Report corrections or contribute information in the forum.")}</p><h2>{tr(lang,"Tipografía","Typography")}</h2><p>{tr(lang,"ZX Spectrum Unicode, de Jorge Ferrer, es una recreación libre del tipo de letra del Sinclair ZX Spectrum, con caracteres españoles.","ZX Spectrum Unicode by Jorge Ferrer is an open-font recreation of the Sinclair ZX Spectrum typeface, with Spanish characters.")} <a href="https://github.com/jfsebastian/zx-spectrum-unicode-font">ZX Spectrum Unicode ↗</a> · <a href="{link(fd,"assets/fonts/Unlicense-ZX-Spectrum.txt")}">Unlicense</a>. {tr(lang,"La revista utiliza Epilogue en titulares e IBM Plex Sans en artículos, navegación y listados.","The magazine uses Epilogue for headlines and IBM Plex Sans for articles, navigation and listings.")} <a href="{link(fd,"assets/fonts/epilogue-OFL.txt")}">Epilogue OFL</a> · <a href="{link(fd,"assets/fonts/ibm-plex-sans-LICENSE.txt")}">IBM Plex Sans OFL</a>.</p><h2>{tr(lang,"Créditos de imágenes","Image credits")}</h2><ul>{credits}</ul><p>{tr(lang,"Las imágenes editoriales de portada y música son ilustraciones generadas con IA. Las imágenes de noticias son vistas previas enlazadas de sus fuentes o imágenes autorizadas con créditos y licencia; no se sustituyen por fotos genéricas de la plataforma. La web no contiene seguimiento publicitario ni formularios de registro. GitHub gestiona el foro y su autenticación.","The cover and music images are AI-generated editorial illustrations. News visuals are linked source previews or authorised images with credit and licence; generic platform photos are not used as substitutes. The site contains no advertising trackers or registration forms. GitHub manages the forum and authentication.")}</p><h2>{tr(lang,"Correcciones y contacto","Corrections & contact")}</h2><p><a href="{FORUM}">{tr(lang,"Contacta mediante el foro","Contact us through the forum")} ↗</a></p></div>'
    page(lang,r,tr(lang,'Acerca de y política editorial','About & editorial policy'),tr(lang,'Conoce la revista independiente Caviar Series, su política editorial, criterios de uso de IA, créditos de imágenes y correcciones.','Meet the independent Caviar Series magazine, its editorial policy, AI guidelines, image credits and corrections.'),body)
    for a in items:
        r='news/'+a['slug']+'/';fd=route(lang,r).rstrip('/')
        im=images[a['image']]
        subheads=a[lang].get('subheadings',{})
        highlights=a[lang].get('highlights',[])
        assert isinstance(highlights,list) and len(highlights)<=3 and all(isinstance(h,str) and 2<=len(h)<=90 and sum(p.count(h) for p in a[lang]['body'])==1 for h in highlights), f"Invalid highlights: {a['slug']} ({lang})"
        paras=''.join((f'<h2>{esc(subheads[str(i)])}</h2>' if str(i) in subheads else '')+f'<p>{highlight_text(x,highlights)}</p>' for i,x in enumerate(a[lang]['body']))
        words=len(' '.join(a[lang]['body']).split())
        reading=max(1,(words+179)//180)
        readtime=f'{reading} {tr(lang,"min de lectura","min read")}' 
        ai_label=f' / <span class="category">{cat(lang,"ai")}</span>' if a.get('ai_assisted') else ''
        extra=''.join(f'<li><a href="{esc(q["url"])}" rel="noopener noreferrer">{esc(q["name"])} ↗</a></li>' for q in a.get('related_sources',[]))
        extra=f'<p><strong>{tr(lang,"Más fuentes","Further sources")}</strong></p><ul>{extra}</ul>' if extra else ''
        published=f' · {tr(lang,"Publicado","Published")}: {publication_label(lang,a)}' if a.get('published_at') else ''
        body=f'''<article class="article"><div class="meta"><a href="{lr(lang,fd,"news/")}">{tr(lang,"Noticias","News")}</a> / <span class="category">{cat(lang,a["category"])}</span> / {esc(a["platform"])}{ai_label}</div><h1>{esc(a[lang]["title"])}</h1><p class="lead">{esc(a[lang]["summary"])}</p><div class="meta">{tr(lang,"Fecha de la fuente","Source date")}: {date_fmt(lang,a["date"])}{published} · {readtime} · {tr(lang,"Fuente:","Source:")} {esc(a["source"])}</div>{story_figure(lang,im,fd)}<div class="article-body">{paras}</div><div class="source-box"><strong>{tr(lang,"Fuente original","Original source")}</strong><p><a href="{esc(a["url"])}" rel="noopener noreferrer">{esc(a["source"])} — {tr(lang,"Leer noticia original","Read original story")} ↗</a></p>{extra}</div><a class="button-secondary" href="{lr(lang,fd,"community/")}">{tr(lang,"Comentar en el foro","Discuss in the forum")} →</a></article>'''
        body+=retelia_banner(lang,fd,'article')
        related=sorted((b for b in items if b['slug']!=a['slug']),key=lambda b:(b['platform']==a['platform'],b['category']==a['category'],b['date']),reverse=True)[:3]
        if related:
            body+=f'<section class="section prose"><h2>{tr(lang,"Sigue explorando la escena retro","Keep exploring the retro scene")}</h2><ul>'+''.join(f'<li><a href="{lr(lang,fd,"news/"+b["slug"]+"/")}">{esc(b[lang]["title"])}</a> · {esc(b["platform"])}</li>' for b in related)+'</ul></section>'
        page(lang,r,a[lang]['title'],a[lang]['summary'],body,story=a)
    dc='http://purl.org/dc/elements/1.1/'
    ET.register_namespace('dc',dc)
    rss=ET.Element('rss',{'version':'2.0'});chan=ET.SubElement(rss,'channel')
    for k,v in [('title','Caviar Series'),('link',BASE+route(lang)),('description',tr(lang,'Noticias retro e IA','Retro and AI news')),('language',lang)]:ET.SubElement(chan,k).text=v
    for a in items:
        i=ET.SubElement(chan,'item')
        u=BASE+route(lang,'news/'+a['slug']+'/')
        for k,v in [('title',a[lang]['title']),('link',u),('guid',u),('description',a[lang]['summary'])]:ET.SubElement(i,k).text=v
        value=publication(a)
        if isinstance(value,datetime):
            ET.SubElement(i,'pubDate').text=format_datetime(value.astimezone(timezone.utc),usegmt=True)
        else:
            ET.SubElement(i,f'{{{dc}}}date').text=value.isoformat()
    write(route(lang,'feed.xml'),'<?xml version="1.0" encoding="UTF-8"?>\n'+ET.tostring(rss,encoding='unicode'))
(OUT/'assets').mkdir(parents=True,exist_ok=True)
for f in ('style.css','app.js','home.css','editorial.css','retelia.css','archive-filters.css','archive-filters.js'):shutil.copyfile(ROOT/'src'/f,OUT/'assets'/f)
write('.nojekyll','')
pages=sorted(OUT.rglob('index.html'))
SITEMAP_NS='http://www.sitemaps.org/schemas/sitemap/0.9'
XHTML_NS='http://www.w3.org/1999/xhtml'
ET.register_namespace('',SITEMAP_NS)
ET.register_namespace('xhtml',XHTML_NS)
site_map=ET.Element(f'{{{SITEMAP_NS}}}urlset')
for p in pages:
    rel=p.parent.relative_to(OUT).as_posix()
    relative='' if rel=='.' else rel+'/'
    language='en' if relative.startswith('en/') else 'es'
    content_route=relative[3:] if language=='en' else relative
    entry=ET.SubElement(site_map,f'{{{SITEMAP_NS}}}url')
    ET.SubElement(entry,f'{{{SITEMAP_NS}}}loc').text=BASE+relative
    for code,target in [('es',route('es',content_route)),('en',route('en',content_route)),('x-default',route('es',content_route))]:
        ET.SubElement(entry,f'{{{XHTML_NS}}}link',{'rel':'alternate','hreflang':code,'href':BASE+target})
write('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n'+ET.tostring(site_map,encoding='unicode'))
write('robots.txt','User-agent: *\nAllow: /\nSitemap: '+BASE+'sitemap.xml\n')
print(f'Built {len(pages)} bilingual pages, {len(items)} published stories.')
