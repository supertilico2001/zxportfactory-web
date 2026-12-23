#!/usr/bin/env python3
"""Audit published external HTTP(S) links. Distinguish broken from inconclusive."""
import argparse
import concurrent.futures
import json
import re
import subprocess
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urldefrag, urlsplit

ROOT = Path(__file__).resolve().parents[1] / "docs"
SITE = "https://supertilico2001.github.io/zxportfactory-web/"
class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = set()
    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key not in ("href", "src", "action") or not value:
                continue
            url = urldefrag(value)[0]
            parsed = urlsplit(url)
            if parsed.scheme in ("https", "http") and parsed.hostname and not parsed.username and not parsed.password:
                self.links.add(url)

def check(url):
    cmd = ["curl", "--silent", "--show-error", "--location", "--max-redirs", "5",
           "--proto", "=https,http", "--proto-redir", "=https,http", "--max-time", "22",
           "--connect-timeout", "10", "--max-filesize", "8000000", "--user-agent",
           "ZXPortFactoryLinkCheck/1.0", "--output", "/dev/null", "--write-out",
           "%{http_code}\t%{url_effective}", url]
    def request():
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        status, _, dest = r.stdout.partition("\t")
        return int(status or "0"), dest, r.returncode, r.stderr.strip()[:300]
    try:
        code, dest, rc, err = request()
        if code in (404, 410):
            # A second request avoids failing on a one-off origin/CDN response.
            code, dest, rc, err = request()
    except (subprocess.TimeoutExpired, ValueError, OSError) as exc:
        code, dest, rc, err = 0, url, 1, str(exc)
    if rc == 0 and 200 <= code < 400:
        result = "ok"
    elif rc == 0 and code in (404, 410):
        result = "broken"
    else:
        result = "unverified"
    return dict(url=url, status=code, destination=dest, result=result, detail=err)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--include-site", action="store_true", help="Also test live canonical site URLs after deployment.")
    parser.add_argument("--output", default="link-report.json")
    args = parser.parse_args()
    urls = set()
    for path in ROOT.rglob("*.html"):
        p = Links()
        p.feed(path.read_text())
        urls.update(p.links)
    if not args.include_site:
        urls = {u for u in urls if not u.startswith(SITE)}
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        report = list(pool.map(check, sorted(urls)))
    counts = Counter(row["result"] for row in report)
    Path(args.output).write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    for row in report:
        print(f'{row["result"].upper():10} {row["status"]:3} {row["url"]}')
    print(f'Checked {len(report)} unique URLs: {counts["ok"]} reachable, {counts["broken"]} broken, {counts["unverified"]} inconclusive.')
    print("A successful HTTP response alone does not guarantee semantic correctness or playback.")
    return 1 if counts["broken"] else 0

if __name__ == "__main__":
    raise SystemExit(main())
