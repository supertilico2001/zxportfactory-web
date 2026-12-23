#!/usr/bin/env python3
"""Build a static, bilingual editorial website. Only published records are rendered."""
from pathlib import Path
import json, html, shutil, posixpath
from datetime import date
from xml.etree import ElementTree as ET
from email.utils import formatdate
from urllib.parse import urlencode

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'docs'
BASE='https://supertilico2001.github.io/zxportfactory-web/'
REPO='https://github.com/supertilico2001/zxportfactory-web'
FORUM=REPO+'/discussions'
ITCH='https://zxportfactory.itch.io/'
items=sorted([a for a in json.loads((ROOT/'content/news.json').read_text()) if a['status']=='published'],key=lambda a:a['date'],reverse=True)
images=json.loads((ROOT/'content/images.json').read_text())
sources=json.loads((ROOT/'content/sources.json').read_text())
for a in items:
    assert a['url'].startswith('https://') and a['slug'] and a['es']['title'] and a['en']['title']
    assert a['image'] in images
assert len({a['slug'] for a in items})==len(items)
esc=lambda s:html.escape(str(s),quote=True)
CATS={'all':('Todas','All'),'ports':('Ports y conversiones','Ports & conversions'),'homebrew':('Homebrew','Homebrew'),'hardware':('Hardware','Hardware'),'arcade':('Recreativas','Arcade'),'news':('Noticias','News')}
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
def lr(lang,fromdir,r=''):return link(fromdir,route(lang,r))
def write(path,content):
    p=OUT/path
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(content,encoding='utf-8')
def date_fmt(lang,d):
    v=date.fromisoformat(d)
    m=['ene','feb','mar','abr','may','jun','jul','ago','sep','oct','nov','dic'] if lang=='es' else ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
    return f'{v.day} {m[v.month-1]} {v.year}'
def date_full(lang,d):
    v=date.fromisoformat(d)
    return date_fmt(lang,d)
def brand(lang,fd):
    return f'<a class="brand" href="{lr(lang,fd)}" aria-label="ZX Port Factory"><span class="brand-mark" aria-hidden="true">ZX</span><span><span class="brand-title">ZX <strong>PORT</strong> FACTORY</span><small>{tr(lang,"LA ESCENA RETRO, HOY","THE RETRO SCENE, TODAY")}</small></span></a>'
def header(lang,r,fd):
    alternate='en' if lang=='es' else 'es'
    nav=[('', 'Portada','Home'),('news/','Noticias','News'),('news/?filter=ports','Ports','Ports'),('news/?filter=hardware','Hardware','Hardware'),('platforms/','Plataformas','Platforms'),('blog/','Blog','Blog'),('podcast/','Podcast','Podcast'),('tv/','Retro TV','Retro TV'),('community/','Foro','Forum'),('studio/','Caviar Series','Caviar Series')]
    def nhref(p):
        if '?' in p:
            a,b=p.split('?',1);return lr(lang,fd,a)+'?'+b
        return lr(lang,fd,p)
    navhtml=''.join(f'<a href="{esc(nhref(p))}" class="{"active" if p==r else ""}">{tr(lang,x,y)}</a>' for p,x,y in nav)
    return f'''<a href="#main" class="skip">{tr(lang,"Saltar al contenido","Skip to content")}</a>
<div class="topbar"><div class="wrap"><span>{tr(lang,"EDICIÓN INTERNACIONAL · EST. 2026","INTERNATIONAL EDITION · EST. 2026")}</span><div class="top-links"><a href="{lr(lang,fd,"about/")}">{tr(lang,"Quiénes somos","About")}</a><a href="{lr(lang,fd,"feed.xml")}">RSS</a><span class="lang"><a class="{"active" if lang=="es" else ""}" href="{lr("es",fd,r)}" lang="es">ES</a><a class="{"active" if lang=="en" else ""}" href="{lr("en",fd,r)}" lang="en">EN</a></span></div></div></div>
<header class="masthead"><div class="wrap">{brand(lang,fd)}<div class="mast-actions"><span class="stripes" aria-hidden="true"><i></i><i></i><i></i><i></i></span><a class="button" href="{FORUM}">{tr(lang,"Únete a la comunidad","Join the community")} ↗</a></div></div></header>
<nav class="nav" aria-label="{tr(lang,"Navegación principal","Main navigation")}"><div class="wrap">{navhtml}<button class="search-open" data-search-open>{tr(lang,"Buscar","Search")} ⌕</button></div></nav>
<div class="ticker"><div class="wrap"><strong>● {tr(lang,"Últimas noticias","Latest news")}</strong><a href="{lr(lang,fd,"news/"+items[0]["slug"]+"/")}">{esc(items[0][lang]["title"])}</a></div></div>
<dialog id="search-dialog" class="search-dialog"><button class="close" type="button" aria-label="{tr(lang,"Cerrar","Close")}" data-close>×</button><h2>{tr(lang,"Busca en ZX Port Factory","Search ZX Port Factory")}</h2><form action="{lr(lang,fd,"news/")}" method="get"><input name="q" type="search" aria-label="{tr(lang,"Buscar noticias","Search stories")}" placeholder="{tr(lang,"Juego, plataforma, autor…","Game, platform, creator…")}"><button class="button">{tr(lang,"Buscar","Search")}</button></form></dialog>'''
def footer(lang,fd):
    return f'''<footer class="footer"><div class="wrap"><div class="footer-grid"><div>{brand(lang,fd)}<p>{tr(lang,"Un medio independiente para quienes siguen jugando, conservando y creando en el universo retro.","An independent magazine for everyone still playing, preserving and creating in the retro universe.")}</p></div><div class="minor"><strong>{tr(lang,"Explora","Explore")}</strong><a href="{lr(lang,fd,"news/")}">{tr(lang,"Noticias y análisis","News & features")}</a><a href="{lr(lang,fd,"community/")}">{tr(lang,"Comunidad","Community")}</a><a href="{lr(lang,fd,"about/")}">{tr(lang,"Política editorial y créditos","Editorial policy & credits")}</a><a href="{lr(lang,fd,"feed.xml")}">{tr(lang,"Canal RSS","RSS feed")}</a></div><div class="minor"><strong>{tr(lang,"Síguenos","Follow us")}</strong><div class="social-list"><a href="{ITCH}" rel="noopener noreferrer">itch.io ↗</a><span>YouTube</span><span>TikTok</span><span>Instagram</span><span>Facebook</span><span>Discord</span><span>X</span></div><small>{tr(lang,"Canales sociales propios en preparación.","Official social channels are in preparation.")}</small></div></div><div class="copyright">© 2026 ZX Port Factory · {tr(lang,"Las marcas y juegos citados pertenecen a sus titulares. Foto de portada: ilustración editorial generada con IA.","All referenced brands and games belong to their owners. Cover: AI-generated editorial illustration.")}</div></div></footer>'''
def page(lang,r,title,desc,body):
    fd=route(lang,r).rstrip('/')
    canonical=BASE+route(lang,r)
    path=route(lang,r)+'index.html'
    alternate='en' if lang=='es' else 'es'
    doc=f'''<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="theme-color" content="#111316"><title>{esc(title)} · ZX Port Factory</title><meta name="description" content="{esc(desc)}"><link rel="canonical" href="{canonical}"><link rel="alternate" hreflang="{alternate}" href="{BASE+route(alternate,r)}"><link rel="alternate" hreflang="{lang}" href="{canonical}"><link rel="alternate" type="application/rss+xml" href="{lr(lang,fd,"feed.xml")}"><meta property="og:title" content="{esc(title)} · ZX Port Factory"><meta property="og:description" content="{esc(desc)}"><meta property="og:image" content="{BASE}assets/hero.webp"><meta property="og:url" content="{canonical}"><link rel="icon" href="{link(fd,"assets/favicon.png")}"><link rel="stylesheet" href="{link(fd,"assets/style.css")}"><script src="{link(fd,"assets/app.js")}" defer></script></head><body>{header(lang,r,fd)}<main id="main" class="wrap">{body}</main>{footer(lang,fd)}</body></html>'''
    write(path,doc)
def card(lang,a,fd):
    im=images[a['image']]
    target=lr(lang,fd,'news/'+a['slug']+'/')
    return f'''<article class="card" data-category="{esc(a["category"])}" data-platform="{esc(a["platform"])}"><a class="card-art {a["image"]}" href="{target}" aria-label="{esc(a[lang]["title"])}"><img src="{esc(im["url"])}" alt="{esc(im["alt"])}" loading="lazy" decoding="async" referrerpolicy="no-referrer"><span class="image-label">{tr(lang,"Foto de archivo","Archive photo")}</span></a><div class="card-body"><div class="meta"><span class="category">{cat(lang,a["category"])}</span> · {esc(a["platform"])}</div><h3><a href="{target}">{esc(a[lang]["title"])}</a></h3><p>{esc(a[lang]["summary"])}</p><div class="card-source"><span>{date_fmt(lang,a["date"])} · {esc(a["source"])}</span><a href="{target}">{tr(lang,"Leer","Read")} →</a></div></div></article>'''
def filters(lang):
    return '<div class="filters" aria-label="'+tr(lang,'Filtrar noticias','Filter news')+'">'+''.join(f'<button class="filter {"active" if k=="all" else ""}" data-filter="{k}" aria-pressed="{"true" if k=="all" else "false"}">{cat(lang,k)}</button>' for k in ('all','ports','homebrew','hardware','arcade'))+'</div>'
def newsgrid(lang,fd,rows):
    return '<div class="news-grid">'+''.join(card(lang,x,fd) for x in rows)+'</div><p id="empty-results" class="empty" hidden>'+tr(lang,'No se han encontrado noticias para esta búsqueda.','No stories match this search.')+'</p>'
def sectionhead(lang,title,fd,target=None):
    anchor=f'<a href="{lr(lang,fd,target)}">{tr(lang,"Ver todo","View all")} →</a>' if target else ''
    return f'<div class="section-head"><h2>{title}</h2>{anchor}</div>'
def platforms(lang,fd):
    p=[]
    for es,en,key in PLATFORMS:
        query= '' if key=='all' else ('?filter=console' if key=='ps1' else '?filter='+{'spectrum':'ZX Spectrum','amiga':'Commodore Amiga','amstrad':'Amstrad','arcade':'arcade'}[key].replace(' ','%20'))
        p.append(f'<a class="platform" href="{lr(lang,fd,"news/")}{query}"><svg viewBox="0 0 30 30" aria-hidden="true">{ICONS[key]}</svg><span>{tr(lang,es,en)} →</span></a>')
    return '<div class="platform-grid">'+''.join(p)+'</div>'
def feature(lang,fd):
    return f'''<div class="feature-grid"><article class="feature"><div class="feature-icon" aria-hidden="true">◉</div><h2>{tr(lang,"Podcast","Podcast")}</h2><p>{tr(lang,"Conversaciones con desarrolladores, historias de la escena y actualidad de todos los sistemas.","Conversations with developers, stories from the scene and news across every system.")}</p><a class="button-secondary" href="{lr(lang,fd,"podcast/")}">{tr(lang,"Explorar podcast","Explore podcast")} →</a></article><article class="feature"><div class="feature-icon" aria-hidden="true">▶</div><h2>Retro TV</h2><p>{tr(lang,"Gameplays, comparativas, reportajes y vídeos de la comunidad retro.","Gameplay, comparisons, features and videos from the retro community.")}</p><a class="button-secondary" href="{lr(lang,fd,"tv/")}">{tr(lang,"Explorar vídeos","Explore videos")} →</a></article><article class="feature"><div class="feature-icon" aria-hidden="true">▦</div><h2>{tr(lang,"Comunidad y foro","Community & forum")}</h2><p>{tr(lang,"Comparte tus proyectos, haz preguntas y descubre lo que están creando otros aficionados.","Share your projects, ask questions and discover what other enthusiasts are making.")}</p><a class="button-secondary" href="{lr(lang,fd,"community/")}">{tr(lang,"Entrar al foro","Open the forum")} →</a></article></div>'''
def studio(lang,fd):
    return f'''<section class="section studio"><div><div class="studio-tag">{tr(lang,"Desarrollo propio · Slider & Wolfman","In-house development · Slider & Wolfman")}</div><h2>Caviar Series</h2><p>{tr(lang,"Nuestro estudio de conversiones y experimentación retro. Un espacio propio dentro de una revista que también celebra el trabajo de todos los demás creadores.","Our own retro porting and experimentation studio. A dedicated space within a magazine that also celebrates the work of every other creator.")}</p></div><a class="button" href="{lr(lang,fd,"studio/")}">{tr(lang,"Visitar el estudio","Visit the studio")} →</a></section>'''
def intro(lang,title,desc,eyebrow=None):
    return f'<div class="page-head">{f"<div class=eyebrow>{eyebrow}</div>" if eyebrow else ""}<h1>{title}</h1><p>{desc}</p></div>'
for lang in ('es','en'):
    fd=route(lang).rstrip('/')
    brief=''.join(f'<article class="brief-item"><span class="brief-num">0{i+1}</span><div><div class="meta category">{cat(lang,a["category"])} · {esc(a["platform"])}</div><h3><a href="{lr(lang,fd,"news/"+a["slug"]+"/")}">{esc(a[lang]["title"])}</a></h3><time datetime="{a["date"]}">{date_fmt(lang,a["date"])}</time></div></article>' for i,a in enumerate(items[:3]))
    hero=f'''<section class="hero-grid"><div class="hero"><div class="hero-copy"><div class="eyebrow">{tr(lang,"Revista retro independiente","Independent retro magazine")}</div><h1>{tr(lang,"El retro no <span>se detiene.</span>","Retro never <span>stands still.</span>")}</h1><p>{tr(lang,"Nuevos juegos. Grandes conversiones. Máquinas inolvidables. Toda la escena, de los 8 bits a las recreativas.","New games. Bold ports. Unforgettable machines. The whole scene, from 8-bit computers to the arcade.")}</p><a class="button" href="{lr(lang,fd,"news/")}">{tr(lang,"Últimas noticias","Latest news")} →</a></div></div><aside class="brief"><header class="brief-head"><h2>{tr(lang,"En portada","Top stories")}</h2><span>{date_fmt(lang,items[0]["date"])}</span></header>{brief}</aside></section>'''
    homepage=hero+'<section id="latest" class="section">'+sectionhead(lang,tr(lang,'Lo último de la escena','Latest from the scene'),fd,'news/')+filters(lang)+newsgrid(lang,fd,items[:6])+'</section><section class="section">'+sectionhead(lang,tr(lang,'Explora por plataforma','Explore by platform'),fd,'platforms/')+platforms(lang,fd)+'</section><section class="section">'+sectionhead(lang,tr(lang,'Más allá de las noticias','Beyond the news'),fd)+feature(lang,fd)+'</section>'+studio(lang,fd)
    page(lang,'',tr(lang,'Noticias, homebrew y cultura retro','News, homebrew and retro culture'),tr(lang,'Noticias sobre videojuegos retro, consolas, microordenadores, arcade y homebrew.','Retro gaming news, consoles, home computers, arcade and homebrew.'),homepage)
    r='news/';fd=route(lang,r).rstrip('/')
    body=intro(lang,tr(lang,'Todas las noticias','All news'),tr(lang,'La actualidad de los juegos, las conversiones, las máquinas y la comunidad retro.','The latest in games, ports, machines and the retro community.'))+f'<div class="archive-search"><input type="search" id="news-search" placeholder="{tr(lang,"Buscar por título, juego o plataforma…","Search title, game or platform…")}" aria-label="{tr(lang,"Buscar noticias","Search news")}"></div>'+filters(lang)+f'<p class="meta" style="margin-bottom:12px"><span id="result-count">{len(items)}</span> {tr(lang,"resultados","results")}</p>'+newsgrid(lang,fd,items)
    page(lang,r,tr(lang,'Noticias','News'),tr(lang,'Archivo de actualidad retro','Retro news archive'),body)
    r='platforms/';fd=route(lang,r).rstrip('/')
    body=intro(lang,tr(lang,'Todas las plataformas','All platforms'),tr(lang,'De los microordenadores de 8 y 16 bits a las consolas clásicas y las máquinas arcade.','From 8- and 16-bit home computers to classic consoles and arcade cabinets.'))+platforms(lang,fd)+f'<section class="section prose"><h2>{tr(lang,"Cobertura en expansión","Growing coverage")}</h2><p>{tr(lang,"ZX Spectrum, Spectrum Next, Amiga, Amstrad, Commodore 64, MSX, Atari, BBC Micro, PC DOS, Nintendo, Sega, Sony, Neo Geo y recreativas. Envíanos noticias de cualquier sistema en el foro.","ZX Spectrum, Spectrum Next, Amiga, Amstrad, Commodore 64, MSX, Atari, BBC Micro, DOS PC, Nintendo, Sega, Sony, Neo Geo and arcade. Submit news about any system in the forum.")}</p><p><a href="{FORUM}">{tr(lang,"Proponer una noticia","Submit a story")} ↗</a></p></section>'
    page(lang,r,tr(lang,'Plataformas','Platforms'),tr(lang,'Explora la escena por sistema','Explore the scene by system'),body)
    r='blog/';fd=route(lang,r).rstrip('/')
    body=intro(lang,tr(lang,'Blog editorial','Editorial blog'),tr(lang,'Opinión, reportajes, entrevistas y cultura retro.','Opinion, features, interviews and retro culture.'))+f'<article class="article-body"><div class="eyebrow">{tr(lang,"Editorial fundacional","Founding editorial")}</div><h2 style="margin:15px 0">{tr(lang,"Una casa para toda la escena retro","A home for the entire retro scene")}</h2><p>{tr(lang,"ZX Port Factory nace con una idea: dar visibilidad a las personas que siguen desarrollando, preservando y disfrutando de los sistemas clásicos. Caviar Series, con Slider y Wolfman, forma parte de nuestro ADN, pero la revista mira mucho más allá de nuestros proyectos.","ZX Port Factory has a simple purpose: to spotlight the people who keep developing, preserving and enjoying classic systems. Caviar Series, with Slider and Wolfman, is part of our identity, but the magazine looks far beyond our own projects.")}</p><p>{tr(lang,"Queremos reunir el homebrew de microordenador, los ports de consola, la preservación de recreativas, el hardware y las historias de sus creadores. Las fuentes y sus autores siempre tendrán el protagonismo que merecen.","We want to bring together home-computer homebrew, console ports, arcade preservation, hardware and the stories of their creators. Sources and creators will always receive the recognition they deserve.")}</p><p><a href="{lr(lang,fd,"about/")}">{tr(lang,"Conoce nuestra política editorial","Read our editorial policy")} →</a></p></article>'
    page(lang,r,tr(lang,'Blog editorial','Editorial blog'),tr(lang,'Artículos y opinión sobre la escena retro','Features and opinion from the retro scene'),body)
    r='podcast/';fd=route(lang,r).rstrip('/')
    body=intro(lang,'ZX Port Factory Podcast',tr(lang,'Conversaciones sobre desarrollo, hardware, historia y actualidad retro.','Conversations about development, hardware, history and retro news.'))+f'<div class="notice">{tr(lang,"Nuestro primer episodio está en preparación. Aún no hay episodios propios publicados.","Our first episode is in preparation. No original episodes have been published yet.")}</div><section class="prose"><h2>{tr(lang,"Podcast de la comunidad","Community podcasts")}</h2><p><a href="https://www.elmundodelspectrum.com/">{tr(lang,"El Mundo del Spectrum","El Mundo del Spectrum")} ↗</a> — {tr(lang,"actualidad y cultura del Spectrum.","Spectrum news and culture.")}</p><h2>{tr(lang,"Propón un invitado o un tema","Suggest a guest or topic")}</h2><p><a href="{FORUM}">{tr(lang,"Comparte tu idea en el foro","Share your idea in the forum")} ↗</a></p></section>'
    page(lang,r,'Podcast',tr(lang,'Podcast y conversaciones retro','Retro conversations and podcasts'),body)
    r='tv/';fd=route(lang,r).rstrip('/')
    body=intro(lang,'Retro TV',tr(lang,'Vídeos, lanzamientos, gameplays y documentales de la escena.','Videos, releases, gameplay and documentaries from the scene.'))+f'<div class="notice">{tr(lang,"Los canales oficiales de ZX Port Factory están en preparación. Aquí iremos reuniendo nuestros vídeos y selecciones de la comunidad.","Official ZX Port Factory channels are in preparation. This is where our videos and community picks will appear.")}</div><section class="prose"><h2>{tr(lang,"Selección de la comunidad","Community pick")}</h2><p><a href="https://www.youtube.com/watch?v=zGwI1e2INY8" rel="noopener noreferrer">Super NES – Nintendo Classics – December 2026 Game Updates ↗</a></p><p>{tr(lang,"Vídeo publicado por Nintendo. Enlace externo; no es una producción de ZX Port Factory.","Video published by Nintendo. External link; not a ZX Port Factory production.")}</p></section>'
    page(lang,r,'Retro TV',tr(lang,'Vídeos de la escena retro','Videos from the retro scene'),body)
    r='community/';fd=route(lang,r).rstrip('/')
    body=intro(lang,tr(lang,'La comunidad retro tiene voz','The retro community has a voice'),tr(lang,'Un lugar para tus proyectos, dudas, ideas y descubrimientos.','A place for your projects, questions, ideas and discoveries.'))+f'<div class="studio"><div><h2>{tr(lang,"Foro de ZX Port Factory","ZX Port Factory Forum")}</h2><p>{tr(lang,"El foro inicial utiliza GitHub Discussions. Puedes leerlo públicamente; para participar necesitarás una cuenta gratuita de GitHub.","The initial forum uses GitHub Discussions. Anyone can read it; a free GitHub account is required to participate.")}</p></div><a class="button" href="{FORUM}">{tr(lang,"Abrir el foro","Open the forum")} ↗</a></div><section class="section prose"><h2>{tr(lang,"Participa","Get involved")}</h2><ul><li>{tr(lang,"Envía nuevos juegos y conversiones.","Submit new games and ports.")}</li><li>{tr(lang,"Comparte proyectos de hardware y preservación.","Share hardware and preservation projects.")}</li><li>{tr(lang,"Sugiere entrevistas y temas para el podcast.","Suggest interviews and podcast topics.")}</li><li>{tr(lang,"Comunica correcciones con enlaces a las fuentes.","Report corrections with source links.")}</li></ul></section>'
    page(lang,r,tr(lang,'Comunidad y foro','Community & forum'),tr(lang,'Participa en la comunidad retro','Join the retro community'),body)
    r='studio/';fd=route(lang,r).rstrip('/')
    body=intro(lang,'Caviar Series',tr(lang,'Slider & Wolfman · El estudio de desarrollo propio de ZX Port Factory.','Slider & Wolfman · ZX Port Factory’s own development studio.'))+f'<div class="studio"><div><div class="studio-tag">ZX Spectrum · Commodore Amiga</div><h2>{tr(lang,"Conversiones y experimentación retro","Retro ports and experimentation")}</h2><p>{tr(lang,"Aquí compartiremos los avances del estudio, las pruebas técnicas y los enlaces a sus publicaciones. También damos espacio a otros desarrolladores en la sección de noticias.","Here we will share the studio's developments, technical tests and publication links. We also showcase other developers in the news section.")}</p></div><a class="button" href="{ITCH}">itch.io ↗</a></div>'
    page(lang,r,'Caviar Series',tr(lang,'Estudio de conversiones ZX Port Factory','ZX Port Factory porting studio'),body)
    r='about/';fd=route(lang,r).rstrip('/')
    sr=''.join(f'<li><a href="{esc(x["homepage"])}">{esc(x["name"])} ↗</a></li>' for x in sources)
    credits=''.join(f'<li><a href="{esc(v["page"])}">{esc(v["alt"])}</a> — {esc(v["credit"])}</li>' for v in images.values())
    body=intro(lang,tr(lang,'Acerca de ZX Port Factory','About ZX Port Factory'),tr(lang,'Revista independiente, bilingüe y abierta a todos los entusiastas del retro.','An independent, bilingual magazine open to all retro enthusiasts.'))+f'<div class="prose"><h2>{tr(lang,"Política editorial","Editorial policy")}</h2><p>{tr(lang,"Publicamos textos breves y originales con enlaces identificados a las fuentes. Distinguimos hechos confirmados, información atribuida y opinión. No reproducimos artículos completos ni imágenes de terceros sin permiso o licencia. Las fotografías de archivo no son capturas de los juegos.","We publish short original texts with clearly identified source links. We distinguish confirmed facts, attributed information and opinion. We do not reproduce full articles or third-party images without permission or a suitable licence. Archive photographs are not game screenshots.")}</p><p>{tr(lang,"El proyecto incorpora asistencia de IA para descubrir noticias, preparar borradores y traducir. La política inicial exige revisión humana antes de publicar nuevas entradas automáticas; esta edición inicial es una selección de fuentes. Corrige o aporta información en el foro.","The project uses AI assistance to discover news, prepare drafts and translate them. The initial policy requires human review before publishing new automated entries; this first edition is a source-based selection. Report corrections or contribute information in the forum.")}</p><h2>{tr(lang,"Fuentes iniciales","Initial sources")}</h2><ul>{sr}</ul><h2>{tr(lang,"Créditos de imágenes","Image credits")}</h2><ul>{credits}</ul><p>{tr(lang,"La imagen de portada es una ilustración editorial generada con IA. Las imágenes de Wikimedia se cargan desde sus servidores y pueden registrar datos técnicos de la conexión; la web no contiene seguimiento publicitario ni formularios de registro. GitHub gestiona el foro y su autenticación.","The cover is an AI-generated editorial illustration. Wikimedia images load from its servers and may record technical connection data; the site contains no advertising trackers or registration forms. GitHub manages the forum and authentication.")}</p><h2>{tr(lang,"Correcciones y contacto","Corrections & contact")}</h2><p><a href="{FORUM}">{tr(lang,"Contacta mediante el foro","Contact us through the forum")} ↗</a></p></div>'
    page(lang,r,tr(lang,'Acerca de y política editorial','About & editorial policy'),tr(lang,'Política, fuentes, licencias y comunidad','Policy, sources, licences and community'),body)
    for a in items:
        r='news/'+a['slug']+'/';fd=route(lang,r).rstrip('/')
        im=images[a['image']]
        paras=''.join(f'<p>{esc(x)}</p>' for x in a[lang]['body'])
        body=f'''<article class="article"><div class="meta"><a href="{lr(lang,fd,"news/")}">{tr(lang,"Noticias","News")}</a> / <span class="category">{cat(lang,a["category"])}</span> / {esc(a["platform"])}</div><h1>{esc(a[lang]["title"])}</h1><p class="lead">{esc(a[lang]["summary"])}</p><div class="meta">{date_fmt(lang,a["date"])} · {tr(lang,"Selección editorial · Fuente:","Editorial selection · Source:")} {esc(a["source"])}</div><figure class="article-photo"><img src="{esc(im["url"])}" alt="{esc(im["alt"])}" referrerpolicy="no-referrer"><figcaption>{tr(lang,"Foto de archivo, no captura del juego.","Archive photo, not a game screenshot.")} <a href="{esc(im["page"])}">{esc(im["credit"])}</a></figcaption></figure><div class="article-body">{paras}</div><div class="source-box"><strong>{tr(lang,"Fuente original","Original source")}</strong><p><a href="{esc(a["url"])}" rel="noopener noreferrer">{esc(a["source"])} — {tr(lang,"Leer noticia original","Read original story")} ↗</a></p></div><a class="button-secondary" href="{FORUM}">{tr(lang,"Comentar en el foro","Discuss in the forum")} ↗</a></article>'''
        page(lang,r,a[lang]['title'],a[lang]['summary'],body)
    rss=ET.Element('rss',{'version':'2.0'});chan=ET.SubElement(rss,'channel')
    for k,v in [('title','ZX Port Factory'),('link',BASE+route(lang)),('description',tr(lang,'Noticias retro','Retro news')),('language',lang)]:ET.SubElement(chan,k).text=v
    for a in items:
        i=ET.SubElement(chan,'item')
        u=BASE+route(lang,'news/'+a['slug']+'/')
        for k,v in [('title',a[lang]['title']),('link',u),('guid',u),('description',a[lang]['summary']),('pubDate',date.fromisoformat(a['date']).strftime('%a, %d %b %Y 00:00:00 GMT'))]:ET.SubElement(i,k).text=v
    write(route(lang,'feed.xml'),'<?xml version="1.0" encoding="UTF-8"?>\n'+ET.tostring(rss,encoding='unicode'))
(OUT/'assets').mkdir(parents=True,exist_ok=True)
for f in ('style.css','app.js'):shutil.copyfile(ROOT/'src'/f,OUT/'assets'/f)
write('.nojekyll','')
pages=sorted(OUT.rglob('index.html'))
write('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+BASE+str(p.parent.relative_to(OUT)).replace('.','')+('/' if p.parent!=OUT else '')+'</loc></url>' for p in pages)+'</urlset>')
write('robots.txt','User-agent: *\nAllow: /\nSitemap: '+BASE+'sitemap.xml\n')
print(f'Built {len(pages)} bilingual pages, {len(items)} published stories.')
