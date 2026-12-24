#!/usr/bin/env python3
"""Collect RSS/Atom candidates for human review; never edits the public website."""
from pathlib import Path
import argparse, json, re, hashlib, sys, urllib.request, urllib.parse, urllib.error
from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime
from concurrent.futures import ThreadPoolExecutor
from xml.etree import ElementTree as ET
from html.parser import HTMLParser
ROOT=Path(__file__).resolve().parents[1]
class FeedLinks(HTMLParser):
    def __init__(self):super().__init__();self.urls=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='link' and a.get('rel')=='alternate' and a.get('type') in ('application/rss+xml','application/atom+xml') and a.get('href'): self.urls.append(a['href'])
def fetch(url):
    if urllib.parse.urlparse(url).scheme!='https':raise ValueError('HTTPS only')
    rq=urllib.request.Request(url,headers={'User-Agent':'ZXPortFactoryEditorial/0.1 (RSS discovery; review only)','Accept':'application/rss+xml, application/atom+xml, application/xml, text/xml, text/html'})
    with urllib.request.urlopen(rq,timeout=22) as r:
        if urllib.parse.urlparse(r.url).scheme!='https':raise ValueError('Insecure redirect')
        b=r.read(2_000_001)
        if len(b)>2_000_000:raise ValueError('Response too large')
        return b
def parse(xml):
    # Reject DTD/entity declarations before standard-library XML parsing.
    if re.search(br'<!DOCTYPE|<!ENTITY',xml,flags=re.I):raise ValueError('DTD prohibited')
    root=ET.fromstring(xml)
    rows=root.findall('.//item')
    if not rows:rows=root.findall('.//{http://www.w3.org/2005/Atom}entry')
    if not rows and root.tag.split('}')[-1] not in ('rss','feed','RDF'):raise ValueError('Not a feed')
    def child(node,name):
        return next((x for x in node if x.tag.split('}')[-1]==name),None)
    def val(node,*names):
        for name in names:
            ch=child(node,name)
            if ch is not None and ch.text:return ch.text.strip()
        return ''
    for x in rows[:30]:
        title=val(x,'title')
        link=val(x,'link')
        if not link:
            links=[a for a in x if a.tag.split('}')[-1]=='link' and a.get('href') and a.get('rel','alternate')=='alternate']
            if links:link=links[0].get('href')
        if title and link and urllib.parse.urlparse(link).scheme=='https':
            media=[]
            for element in x.iter():
                name=element.tag.split('}')[-1]
                typ=element.get('type','')
                uri=element.get('url') or element.get('href')
                if name in ('thumbnail','content','enclosure') and uri and urllib.parse.urlparse(uri).scheme=='https' and (name=='thumbnail' or typ.startswith('image/') or element.get('medium')=='image'):
                    if uri not in media:media.append(uri)
            yield {'title':title[:250],'url':link,'source_date':val(x,'pubDate','published','updated','date') or None,
                   'image_hints':media[:6],'image_search_query':title[:250]+' official screenshots press kit',
                   'image_review_status':'needs_review'}
def canonical(url):
    u=urllib.parse.urlsplit(url)
    q=urllib.parse.parse_qsl(u.query,keep_blank_values=True)
    q=[(k,v) for k,v in q if not k.lower().startswith(('utm_','fbclid','gclid'))]
    return urllib.parse.urlunsplit((u.scheme.lower(),u.netloc.lower(),u.path.rstrip('/'),urllib.parse.urlencode(q),''))
def source_time(value):
    """Parse feed timestamps without treating unknown dates as fresh verified dates."""
    if not value:return None
    try:
        try:d=parsedate_to_datetime(value)
        except (ValueError,TypeError):d=datetime.fromisoformat(value.replace('Z','+00:00'))
        return d.astimezone(timezone.utc) if d.tzinfo else d.replace(tzinfo=timezone.utc)
    except (ValueError,TypeError,OverflowError):return None
def read_source(src):
    if src.get('mode')=='manual' or not src.get('feed'):
        return (src,None,None)
    try:
        try:rows=list(parse(fetch(src['feed'])))
        except Exception as exc:
            if isinstance(exc,urllib.error.HTTPError) and exc.code in (403,429):raise
            if 'forumids=' in src['feed']:raise
            parser=FeedLinks();parser.feed(fetch(src['homepage']).decode('utf-8','replace'))
            urls=[urllib.parse.urljoin(src['homepage'],x) for x in parser.urls]
            if not urls:raise
            rows=list(parse(fetch(urls[0])))
        return (src,rows,None)
    except Exception as e:return (src,[],str(e)[:250])
def collect(sources,published,now=None):
    seen={canonical(a['url']) for a in published}
    seen.update(canonical(q['url']) for a in published for q in a.get('related_sources',[]))
    now=now or datetime.now(timezone.utc);result=[];errors=[];manual=[];byurl={};stale=0
    # Prefer primary/project feeds, use bounded concurrency so slow sources cannot block the whole radar.
    ordered=sorted(sources,key=lambda src:src.get('priority',1))
    # Sequential within an origin, concurrent across origins. Stop an origin's
    # run on rate limiting, rather than trying alternate URLs or bypassing it.
    origins={}
    for i,src in enumerate(ordered):
        origin=urllib.parse.urlsplit(src.get('feed') or src['homepage']).netloc
        origins.setdefault(origin,[]).append((i,src))
    def read_origin(group):
        out=[];limited=False
        for i,src in group:
            if limited and src.get('mode')=='rss':
                out.append((i,(src,[],'Origin rate limited earlier in this run; deferred')))
                continue
            batch=read_source(src)
            limited=limited or bool(batch[2] and '429' in batch[2])
            out.append((i,batch))
        return out
    with ThreadPoolExecutor(max_workers=5) as pool:
        batches=[b for _,b in sorted([row for group in pool.map(read_origin,origins.values()) for row in group],key=lambda x:x[0])]
    for src,rows,error in batches:
        if rows is None:
            manual.append({'source':src['name'],'url':src['homepage'],'status':'manual_review'})
            continue
        if error:errors.append({'source':src['name'],'error':error});continue
        for item in rows:
            url=canonical(item['url'])
            if url in seen:continue
            dt=source_time(item.get('source_date'))
            if dt and dt < now-timedelta(days=60):
                stale+=1;continue
            if url in byurl:
                prior=byurl[url]
                if src['name'] not in prior['other_discovery_sources']:prior['other_discovery_sources'].append(src['name'])
                continue
            candidate={**item,'id':hashlib.sha256(url.encode()).hexdigest()[:16],
                'source':src['name'],'source_kind':src.get('source_kind','editorial'),
                'language':src['lang'],'discovered_at':now.isoformat(),'status':'needs_review',
                'other_discovery_sources':[],'date_review_required':dt is None or dt>now+timedelta(days=1)}
            byurl[url]=candidate;result.append(candidate)
    # Freshest reliably dated candidates first; unknown/future dates remain for review.
    def sort_key(c):
        dt=source_time(c.get('source_date'))
        return (not c['date_review_required'],dt.timestamp() if dt and not c['date_review_required'] else 0)
    result.sort(key=sort_key,reverse=True)
    return {'generated_at':now.isoformat(),'mode':'review_only','candidates':result,'errors':errors,'manual_sources':manual,'stale_entries_skipped':stale}
def main():
    p=argparse.ArgumentParser();p.add_argument('--output',default='editorial/inbox.json');args=p.parse_args()
    s=json.loads((ROOT/'content/sources.json').read_text());a=json.loads((ROOT/'content/news.json').read_text())
    out=collect(s,a);path=Path(args.output);path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(out,ensure_ascii=False,indent=2))
    print(f"{len(out['candidates'])} candidates; {len(out['errors'])} source errors; {len(out['manual_sources'])} manual sources; {out['stale_entries_skipped']} old entries skipped. Nothing published.")
    for err in out['errors']:print(err['source']+': '+err['error'],file=sys.stderr)
if __name__=='__main__':main()
