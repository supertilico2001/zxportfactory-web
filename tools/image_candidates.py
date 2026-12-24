#!/usr/bin/env python3
"""Find story-specific share-image candidates on explicitly reviewed source pages.

This is a discovery helper only. It never writes to the published image manifest.
Open and visually inspect every candidate, confirm its source/rights and record a
reviewed byte digest and dimensions before publishing. Do not fetch arbitrary
URLs from untrusted feeds without editorial review.
"""
import argparse,ipaddress,json,socket
from html.parser import HTMLParser
from urllib.parse import urljoin,urlsplit
from urllib.request import build_opener, HTTPRedirectHandler, Request
from pathlib import Path
from image_policy import url_key

ROOT=Path(__file__).resolve().parents[1]
def public_https(url):
    u=urlsplit(url)
    if u.scheme!='https' or not u.hostname or u.username or u.password or u.port not in (None,443):
        raise ValueError('Public HTTPS URL required')
    addresses=socket.getaddrinfo(u.hostname,443,type=socket.SOCK_STREAM)
    if not addresses or any(not ipaddress.ip_address(row[4][0]).is_global for row in addresses):
        raise ValueError('Non-public network destination rejected')
    return url
class Redirect(HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        public_https(newurl)
        return super().redirect_request(req,fp,code,msg,headers,newurl)
class Meta(HTMLParser):
    def __init__(self):
        super().__init__();self.values={};self.title=[];self.in_title=False
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='title':self.in_title=True
        if tag=='meta':
            k=(a.get('property') or a.get('name') or '').lower()
            if k in ('og:image','og:image:secure_url','og:image:alt','og:title','twitter:image','twitter:title','twitter:image:alt') and a.get('content'):
                self.values.setdefault(k,[]).append(a['content'])
    def handle_endtag(self,tag):
        if tag=='title':self.in_title=False
    def handle_data(self,data):
        if self.in_title:self.title.append(data)
def discover(url,known):
    url=public_https(url)
    opener=build_opener(Redirect())
    req=Request(url,headers={'User-Agent':'ZXPortFactoryEditorial/1.0 (manual visual review)','Accept':'text/html'})
    with opener.open(req,timeout=15) as response:
        final=public_https(response.geturl())
        if 'html' not in response.headers.get('Content-Type','').lower():raise ValueError('Expected HTML source page')
        raw=response.read(2_000_001)
        if len(raw)>2_000_000:raise ValueError('Source exceeds size limit')
    p=Meta();p.feed(raw.decode('utf-8','replace'))
    candidates=[];seen=set()
    for tag in ('og:image','og:image:secure_url','twitter:image'):
        for value in p.values.get(tag,[]):
            image=urljoin(final,value)
            try:public_https(image)
            except (ValueError,OSError):continue
            k=url_key(image)
            if k in seen:continue
            seen.add(k)
            candidates.append({'url':image,'page':final,'metadata':tag,'source_title':(p.values.get('og:title') or p.values.get('twitter:title') or [''.join(p.title)])[0][:250],
                'source_alt':(p.values.get('og:image:alt') or p.values.get('twitter:image:alt') or [''])[0][:300],
                'already_used_by':known.get(k),'review_status':'needs_review'})
    return {'page':final,'candidates':candidates}
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--title',required=True)
    parser.add_argument('--platform',default='')
    parser.add_argument('--source',action='append',required=True,help='Reviewed original article/developer URL; repeat for further sources')
    parser.add_argument('--output',default='editorial/image-candidates.json')
    args=parser.parse_args()
    known={url_key(x['url']):k for k,x in json.loads((ROOT/'content/images.json').read_text()).items() if x.get('url')}
    results=[]
    for url in args.source:
        try:results.append(discover(url,known))
        except Exception as e:results.append({'page':url,'error':str(e)[:250]})
    query=' '.join(x for x in (args.title,args.platform,'developer official screenshot press kit') if x)
    out={'title':args.title,'platform':args.platform,'status':'needs_review','search_query_if_no_exact_visual':query,
         'instruction':'Prefer exact official visuals, then a clearly identified directly related licensed visual. Never use a generic platform image by default. Rights, relevance, content hash and dimensions require review; metadata alone is not permission to copy a file.',
         'sources':results}
    target=Path(args.output);target.parent.mkdir(parents=True,exist_ok=True);target.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
    print(f'Image candidates saved to {target}; nothing published.')
if __name__=='__main__':main()
