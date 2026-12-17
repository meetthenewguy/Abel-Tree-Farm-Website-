"""Browser regression for the sourcing list and current-photo contact links."""
import json,re,os
from pathlib import Path
from playwright.sync_api import sync_playwright
rows=json.loads(Path('tools/inquiries.json').read_text())
assert len(rows)==828 and sum(r[3]=="Foliage" for r in rows)==30 and all(r[2] for r in rows) and len({r[0] for r in rows})==len(rows)
assert all(not re.search(r'\$|(?:https?://)|@',r[1]+r[2]) for r in rows)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'))
 for width in [390,1440]:
  p=b.new_page(viewport={'width':width,'height':900})
  errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  p.goto(Path('index.html').resolve().as_uri())
  assert p.locator('#inquiry-results li').count()==24
  assert f'of {len(rows):,} plants' in p.locator('#inquiry-count').inner_text()
  p.locator('#inquiry-more').click()
  assert p.locator('#inquiry-results li').count()==48
  p.fill('#inquiry-search','Mule Palm')
  assert p.locator('#inquiry-results li').count()>=1
  assert 'Mule Palm' in p.locator('#inquiry-results').inner_text()
  p.locator('#inquiry-results button').first.click()
  assert 'Mule Palm' in p.locator('#panel input[name=name]').first.input_value()
  p.keyboard.press('Escape')
  p.fill('#inquiry-search','zzxnonsense')
  assert p.locator('#inquiry-empty').is_visible()
  p.fill('#inquiry-search','')
  p.select_option('#inquiry-type','Foliage')
  assert '24 of 30 plants' == p.locator('#inquiry-count').inner_text()
  p.locator('#inquiry-more').click()
  assert p.locator('#inquiry-results li').count()==30
  assert all(el.locator('i').count()==1 for el in p.locator('#inquiry-results li').all())
  p.select_option('#inquiry-type','Palms')
  assert all('Palms' in el.get_attribute('data-cats') for el in p.locator('#inquiry-results li').all())
  p.select_option('#inquiry-type','')
  p.fill('.search input[aria-label="Search plants"]','Mule Palm')
  assert p.locator('#inquiry-results li').count()>=1
  p.fill('.search input[aria-label="Search plants"]','')
  assert p.locator('.photo-contact a').first.get_attribute('href')=='sms:+15617982087'
  assert p.locator('.photo-contact a').nth(1).get_attribute('href')=='mailto:abeltreefarm@aol.com'
  assert not errors,errors
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
  p.locator('#inquiry-plants').scroll_into_view_if_needed();p.screenshot(path=f'/tmp/abel-v29-{width}.png')
  p.close()
 b.close()
print(f'{len(rows)} sourcing products; search, category, pagination, quote, contacts, desktop/mobile passed.')
