#!/usr/bin/env python3
"""Editorial image gate: a verified, story-specific visual per published story.

Validation is offline and deterministic. It cannot certify legal rights or semantic
relevance; those require the editorial review recorded in the manifest.
"""
import hashlib,json,re
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

ROOT=Path(__file__).resolve().parents[1]
def url_key(value):
    u=urlsplit(value)
    return urlunsplit((u.scheme.lower(),u.netloc.lower(),u.path.rstrip('/'),'',''))
def https(value):
    try:
        u=urlsplit(value)
        return u.scheme=='https' and bool(u.hostname) and not u.username and not u.password
    except (TypeError,ValueError):return False
def validate_images(stories,images,root=ROOT):
    errors=[]; seen={'record':{},'url':{},'file':{},'digest':{}}
    def unique(kind,value,slug):
        if not value:return
        prior=seen[kind].get(value)
        if prior and prior!=slug:errors.append(f'{slug}: duplicate {kind} already used by {prior}')
        else:seen[kind][value]=slug
    for a in stories:
        if a.get('status')!='published':continue
        slug=a.get('slug','<missing slug>'); key=a.get('image')
        if not key or key not in images:
            errors.append(f'{slug}: no reviewed image record');continue
        im=images[key]
        unique('record',key,slug)
        if im.get('subject_slug')!=slug or key!=slug:errors.append(f'{slug}: use a dedicated story-specific image record keyed by slug')
        for field in ('credit','alt_es','alt_en','evidence','reviewed_at','rights_basis'):
            if not isinstance(im.get(field),str) or not im[field].strip(): errors.append(f'{slug}: missing {field}')
        if im.get('review_status')!='approved':errors.append(f'{slug}: visual review not approved')
        if im.get('relation') not in ('exact','related'):errors.append(f'{slug}: describe whether exact or directly related')
        if not https(im.get('page','')):errors.append(f'{slug}: missing HTTPS origin page')
        digest=im.get('sha256','')
        if not re.fullmatch(r'[0-9a-f]{64}',digest):errors.append(f'{slug}: missing SHA-256 from the reviewed image bytes')
        unique('digest',digest,slug)
        if not all(isinstance(im.get(x),int) and im[x]>0 for x in ('width','height')):errors.append(f'{slug}: record measured image dimensions')
        kind=im.get('kind')
        if kind=='source_preview':
            if im.get('rights_basis')!='source_declared_og_image_link_preview_only' or im.get('origin') not in ('official','release','report'):
                errors.append(f'{slug}: a linked preview must be declared by the actual source, not a scraped gallery or search result')
            if not https(im.get('url','')) or im.get('local'):
                errors.append(f'{slug}: source preview must link to the public original image without rehosting')
            else:unique('url',url_key(im['url']),slug)
        elif kind in ('licensed_photo','editorial_illustration'):
            local=im.get('local','')
            asset=(root/'docs'/local).resolve()
            if not local.startswith('assets/') or not asset.is_relative_to((root/'docs/assets').resolve()) or not asset.is_file():
                errors.append(f'{slug}: missing reviewed local asset')
            else:
                unique('file',str(asset),slug)
                if hashlib.sha256(asset.read_bytes()).hexdigest()!=digest:errors.append(f'{slug}: local image digest differs from review')
            if kind=='licensed_photo' and (not im.get('license') or not https(im.get('license_url',''))):
                errors.append(f'{slug}: licensed image requires the licence name and link')
            if kind=='editorial_illustration' and im.get('relation')!='related':
                errors.append(f'{slug}: illustrations may not be represented as exact screenshots')
            if im.get('url') and https(im['url']):unique('url',url_key(im['url']),slug)
        else:errors.append(f'{slug}: unknown/unapproved visual type')
    if errors:raise ValueError('Editorial image validation failed:\n- '+'\n- '.join(errors))

def main():
    stories=json.loads((ROOT/'content/news.json').read_text())
    images=json.loads((ROOT/'content/images.json').read_text())
    validate_images(stories,images)
    count=sum(a.get('status')=='published' for a in stories)
    print(f'Validated {count} unique, reviewed story images (both editions).')
if __name__=='__main__':main()
