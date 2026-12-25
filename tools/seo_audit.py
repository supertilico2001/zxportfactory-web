#!/usr/bin/env python3
"""Free, deterministic SEO checks for the generated bilingual static website.
Separate from OpenSEO: no remote APIs, credentials, usage credits or rank estimates.
"""
import argparse
import json
import re
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
from xml.etree import ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]/"docs"
BASE="https://supertilico2001.github.io/zxportfactory-web/"
SM="http://www.sitemaps.org/schemas/sitemap/0.9"
XH="http://www.w3.org/1999/xhtml"

class Document(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lang="";self.titles=[];self._title=None;self.h1=0
        self.meta={};self.canonicals=[];self.alternates={};self.schemas=[];self._schema=None
        self.images=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=="html":self.lang=a.get("lang","")
        elif tag=="title":self._title=""
        elif tag=="h1":self.h1+=1
        elif tag=="meta":
            key=a.get("name") or a.get("property")
            if key:self.meta.setdefault(key,[]).append(a.get("content",""))
        elif tag=="link":
            if a.get("rel")=="canonical":self.canonicals.append(a.get("href",""))
            if a.get("rel")=="alternate" and a.get("hreflang"):
                self.alternates.setdefault(a["hreflang"],[]).append(a.get("href",""))
        elif tag=="script" and a.get("type")=="application/ld+json":self._schema=""
        elif tag=="img":self.images.append(a)
    def handle_data(self,data):
        if self._title is not None:self._title+=data
        if self._schema is not None:self._schema+=data
    def handle_endtag(self,tag):
        if tag=="title" and self._title is not None:
            self.titles.append(self._title.strip());self._title=None
        elif tag=="script" and self._schema is not None:
            self.schemas.append(self._schema);self._schema=None

def relative_route(path):
    rel=path.parent.relative_to(ROOT).as_posix()
    return "" if rel=="." else rel+"/"

def expected_alternates(rel):
    article_route=rel[3:] if rel.startswith("en/") else rel
    return {"es":BASE+article_route,"en":BASE+"en/"+article_route,"x-default":BASE+article_route}

def audit():
    pages=sorted(ROOT.rglob("index.html"))
    findings=[];title_pages={};descriptions={};news_count=0
    def issue(severity,rule,page,detail):
        findings.append(dict(severity=severity,rule=rule,page=page,detail=detail))
    def require(ok,rule,page,detail):
        if not ok:issue("error",rule,page,detail)
    for path in pages:
        rel=relative_route(path);url=BASE+rel;label=rel or "/"
        d=Document();d.feed(path.read_text())
        language="en" if rel.startswith("en/") else "es"
        require(d.lang==language,"language",label,f"Expected {language}, got {d.lang}")
        require(len(d.titles)==1 and bool(d.titles[0]),"title",label,"Exactly one non-empty title")
        if d.titles:
            title_pages.setdefault(d.titles[0],[]).append(label)
            if len(d.titles[0])>60:issue("advisory","long-title",label,"Review possible search-result truncation (OpenSEO heuristic); title lengths are not ranking rules.")
        require(d.h1==1,"h1",label,f"Expected one H1, found {d.h1}")
        require(d.canonicals==[url],"canonical",label,f"Expected self canonical: {url}")
        if rel=="":require(len(d.meta.get("google-site-verification",[]))==1 and bool(d.meta["google-site-verification"][0]),"search-console-verification",label,"Preserve the public Search Console ownership tag")
        expected=expected_alternates(rel)
        require(d.alternates=={k:[v] for k,v in expected.items()},"hreflang",label,"Missing, incorrect or duplicate language alternatives")
        for target in expected.values():
            require((ROOT/target.removeprefix(BASE)/"index.html").is_file(),"hreflang-target",label,target)
        for key in ("description","og:title","og:description","og:type","og:site_name","og:url","og:image","og:image:alt","twitter:card","twitter:title","twitter:description","twitter:image","twitter:image:alt"):
            require(len(d.meta.get(key,[]))==1 and bool(d.meta[key][0].strip()),"metadata",label,key)
        for key in ("og:image","twitter:image"):
            urls=d.meta.get(key,[])
            if urls:
                image=urls[0]
                require(urlsplit(image).scheme=="https","social-image",label,image)
                if image.startswith(BASE):
                    require((ROOT/unquote(image.removeprefix(BASE))).is_file(),"social-image-file",label,image)
        if d.meta.get("description"):
            desc=d.meta["description"][0]
            descriptions.setdefault(desc,[]).append(label)
            if not 70<=len(desc)<=160:issue("advisory","description-length",label,"Review snippet usefulness (OpenSEO heuristic: 70–160 characters); length is not a ranking rule.")
        require(d.meta.get("og:url")==[url],"og-url",label,url)
        require(not any("noindex" in v.lower() for v in d.meta.get("robots",[])),"indexability",label,"Page unexpectedly marked noindex")
        require(all("alt" in i for i in d.images),"image-alt",label,"Image without alt attribute")
        graph=[]
        try:
            for data in d.schemas:
                parsed=json.loads(data)
                if parsed.get("@context")=="https://schema.org":graph.extend(parsed.get("@graph",[]))
        except (ValueError,TypeError,AttributeError) as exc:issue("error","json-ld",label,str(exc))
        require(any(node.get("@type")=="WebPage" and node.get("url")==url for node in graph),"webpage-schema",label,url)
        article_route=rel[3:] if rel.startswith("en/") else rel
        is_news=article_route.startswith("news/") and article_route!="news/" and not re.fullmatch(r"news/page/[0-9]+/",article_route)
        if is_news:
            news_count+=1
            require(d.meta.get("og:type")==["article"],"article-og",label,"Article open graph type")
            article=[node for node in graph if node.get("@type")=="NewsArticle"]
            citations=article[0].get("citation",[]) if len(article)==1 else []
            if isinstance(citations,str):citations=[citations]
            require(len(article)==1 and bool(citations) and all(isinstance(c,str) and c.startswith("https://") for c in citations),"news-schema",label,"NewsArticle with credited source URLs")
    for title,paths in title_pages.items():
        if len(paths)>1:issue("error","duplicate-title",", ".join(paths),title)
    for desc,paths in descriptions.items():
        if len(paths)>1:issue("advisory","duplicate-description",", ".join(paths),desc)
    expected_pages={BASE+relative_route(p) for p in pages}
    sitemap=ET.parse(ROOT/"sitemap.xml").getroot()
    entries=sitemap.findall(f"{{{SM}}}url")
    seen=set()
    for entry in entries:
        loc=entry.findtext(f"{{{SM}}}loc") or ""
        rel=loc.removeprefix(BASE)
        require(loc not in seen,"sitemap-duplicate",loc,"Duplicate location")
        seen.add(loc)
        links={e.get("hreflang"):e.get("href") for e in entry.findall(f"{{{XH}}}link")}
        require(links==expected_alternates(rel),"sitemap-hreflang",loc,"Incorrect language alternates")
    require(seen==expected_pages,"sitemap-coverage","sitemap.xml",f"Missing: {sorted(expected_pages-seen)}; extra: {sorted(seen-expected_pages)}")
    for lang in ("es","en"):
        feed=ROOT/("en/feed.xml" if lang=="en" else "feed.xml")
        root=ET.parse(feed).getroot()
        for item in root.findall("./channel/item"):
            require(item.findtext("link") in expected_pages,"rss-link",str(feed.relative_to(ROOT)),item.findtext("link"))
    return {"pages":len(pages),"news_article_pages":news_count,"sitemap_urls":len(seen),"findings":findings}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",default="seo-report.json")
    args=parser.parse_args()
    report=audit()
    Path(args.output).write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n")
    counts=Counter(f["severity"] for f in report["findings"])
    print(f'Checked {report["pages"]} pages, {report["news_article_pages"]} article versions and {report["sitemap_urls"]} sitemap URLs.')
    print(f'{counts["error"]} technical errors, {counts["advisory"]} advisory findings.')
    for f in report["findings"]:print(f'{f["severity"].upper()} {f["rule"]}: {f["page"]} — {f["detail"]}')
    print("Local HTML/XML checks only: no rankings, traffic, index status or paid OpenSEO data measured.")
    return 1 if counts["error"] else 0

if __name__=="__main__":raise SystemExit(main())
