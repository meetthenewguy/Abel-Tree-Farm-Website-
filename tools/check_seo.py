"""Check safe default build, canonical targets, metadata, graph and intent hooks."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlparse
import json, os, xml.etree.ElementTree as ET
release=os.environ.get("ABEL_PRODUCTION")=="1"
configured=bool(json.loads(Path("tools/seo.json").read_text()).get("cloudflare_web_analytics_token"))

class Page(HTMLParser):
    def __init__(self,text):
        super().__init__()
        self.tags=[]; self.graphs=[]; self.inschema=False
        self.feed(text)
    def handle_starttag(self,tag,attrs):
        a=dict(attrs); self.tags.append((tag,a))
        if tag=='script' and a.get('type')=='application/ld+json': self.inschema=True
    def handle_endtag(self,tag):
        if tag=='script': self.inschema=False
    def handle_data(self,data):
        if self.inschema: self.graphs.append(json.loads(data))
    def find(self,tag,key,value):
        return [a for t,a in self.tags if t==tag and a.get(key)==value]

origin='https://www.abeltreefarm.com/'
files=[Path('index.html'),Path('404.html'),Path('privacy.html'),Path('accessibility.html'),Path('wholesale.html'),*Path('inventory').glob('*.html')]
canonical=set()
for f in files:
    text=f.read_text(); page=Page(text)
    assert len(page.find('meta','name','robots'))==1
    assert page.find('meta','name','robots')[0]['content']==('index,follow,max-image-preview:large' if release and f.name!='404.html' else 'noindex,follow'),f
    url=page.find('link','rel','canonical')[0]['href']
    assert url==origin+('' if f.name=='index.html' else str(f)),f
    assert url not in canonical; canonical.add(url)
    for key in ['description','twitter:card','twitter:title','twitter:description','twitter:image']:
        assert len(page.find('meta','name',key))==1,(f,key)
    for key in ['og:title','og:description','og:image','og:url','og:type','og:site_name']:
        assert len(page.find('meta','property',key))==1,(f,key)
    img=page.find('meta','property','og:image')[0]['content']
    assert Path(urlparse(img).path.lstrip('/')).is_file(),img
    assert ('js/analytics.js' in text)==(release and configured),f
    assert 'static.cloudflareinsights.com' not in text
    if release:
        assert 'private preview' not in text.lower() and 'Preview ·' not in text and 'Draft buyer guide' not in text,f
    assert len(page.graphs)==1
    graph=page.graphs[0]['@graph']
    assert sum(n['@type']=='LocalBusiness' for n in graph)==1
    assert sum(n['@type']=='WebPage' for n in graph)==1
    if f.parent.name=='inventory':
        assert any(n['@type']=='Thing' for n in graph)
        assert len(page.find('section','class','related'))==1
    assert len(page.find('meta','name','google-site-verification'))==int(f.name=='index.html')
sitemap=ET.parse('sitemap.xml')
urls={n.text for n in sitemap.findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc')}
assert urls==canonical-{origin+'404.html'}
print(f'SEO checks passed: {len(files)} pages, {len(urls)} sitemap entries.')
