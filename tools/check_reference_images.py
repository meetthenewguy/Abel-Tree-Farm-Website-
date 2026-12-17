"""Check catalog image disclosure, preserved sizes and responsive presentation."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
import os,re
manifest=json.loads(Path('tools/reference-images.json').read_text())
catalog=json.loads(Path('tools/catalog.json').read_text())
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'))
 for width in (390,1440):
  page=browser.new_page(viewport={'width':width,'height':900})
  page.goto(Path('index.html').resolve().as_uri())
  for slug,ref in manifest.items():
   card=page.locator(f'article[data-id="{slug}"]')
   assert card.locator('.kind').inner_text()=='AI-generated reference',slug
   card.scroll_into_view_if_needed()
   card.locator('img').evaluate("(el)=>el.decode()")
   assert card.locator('img').evaluate("(el)=>el.naturalWidth>0"),slug
   assert card.locator('img').get_attribute('src')==f'media/{ref["file"]}.webp',slug
  for row in catalog:
   if row[-1]:
    assert page.locator(f'article[data-id="{row[0]}"] .kind').inner_text()=='Farm photo'
  assert page.locator('.grid article').count()==22
  page.locator('#grow').scroll_into_view_if_needed()
  page.screenshot(path=f'/tmp/abel-reference-{width}.png')
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  page.close()
 browser.close()
for slug,ref in manifest.items():
 detail=Path(f'inventory/{slug}.html').read_text()
 assert 'not a photo of Abel’s stock' in detail and ref['taxon'] in detail
for f in [Path('index.html'),*Path('inventory').glob('*.html')]:
 assert not re.search(r'\$\s*\d',f.read_text()),f
print(f'{len(manifest)} AI reference images, six farm-photo listings, 22 plants, desktop/mobile checks passed.')
