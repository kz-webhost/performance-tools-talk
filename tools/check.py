#!/usr/bin/env python3
"""Check the generated deck, schedule, resources and publishing policy."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import json

ROOT=Path(__file__).resolve().parents[1]
class Page(HTMLParser):
    def __init__(self, text):
        super().__init__(); self.ids=[]; self.links=[]; self.robots=''; self.slides=0; self.slots=0; self.feed(text)
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if a.get('id'): self.ids.append(a['id'])
        if tag=='meta' and a.get('name')=='robots': self.robots=a.get('content','')
        if tag in ('a','link') and a.get('href'): self.links.append(a['href'])
        if tag in ('script','img') and a.get('src'): self.links.append(a['src'])
        if tag=='section' and 'slide' in a.get('class','').split(): self.slides+=1
        if 'draft-slot' in a.get('class','').split(): self.slots+=1

pages = {path: Page(path.read_text()) for path in ROOT.glob('*.html')}
for path, page in pages.items():
    assert {'noindex','nofollow'} <= set(page.robots.split(',')), f'Missing policy: {path}'
    assert len(page.ids)==len(set(page.ids)), f'Duplicate ids: {path}'
    for link in page.links:
        u=urlsplit(link)
        if u.scheme or u.netloc: continue
        target = (path.parent / unquote(u.path)).resolve() if u.path else path
        assert target.exists(), f'Missing resource: {link}'
        if u.fragment and target in pages:
            assert unquote(u.fragment) in pages[target].ids, f'Missing anchor: {link}'
deck=pages[ROOT/'index.html']
slides=json.loads((ROOT/'slides.json').read_text())
main=[s for s in slides if s['start'] is not None]
assert deck.slides == len(slides) == 20 and deck.slots == 3, (deck.slides, deck.slots)
assert len(main) == 18
assert main[0]['start']==0 and main[-1]['end']==1800
assert all(a['end']==b['start'] for a,b in zip(main,main[1:])), 'Schedule gap or overlap'
assert [s['title'] for s in slides if s['kind']=='demo'] == ['시연']
assert len([s for s in slides if s['kind']=='placeholder'])==1
robots=(ROOT/'robots.txt').read_text()
assert 'Allow: /' in robots and '\nDisallow: /\n' not in robots
assert 'noindex,nofollow,noimageindex' in (ROOT/'tools/build.py').read_text()
print('PASS: 20 slides, 30-minute schedule, one demo slide, three first-use slots, links and noindex.')
