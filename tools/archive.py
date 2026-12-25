"""Shared archive routing and page size for build and validation."""
from math import ceil
PAGE_SIZE=10
def archive_route(n):
    return 'news/' if n==1 else f'news/page/{n}/'
def archive_count(stories):
    return max(1,ceil(len(stories)/PAGE_SIZE))
def archive_slice(stories,n):
    return stories[(n-1)*PAGE_SIZE:n*PAGE_SIZE]
