"""Run from the repository root with Playwright Python and Chromium installed."""
from pathlib import Path
import os
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'))
    for width in [320,390,768,1440]:
        page=browser.new_page(viewport={'width':width,'height':844})
        page.set_default_timeout(4000)
        page.goto(Path('index.html').resolve().as_uri())
        page.evaluate("localStorage.setItem('abel.quote.v2','[]')")
        page.reload()
        page.press('.hero [data-import]','Enter')
        page.fill('#paste','Areca Palm,12,25G,,important')
        page.click('#parse')
        assert 'extra data' in page.inner_text('#error')
        page.fill('#paste','Areca Palm\t12\t25G\t\t\nPodocarpus,30,15G,,')
        page.press('#parse','Enter')
        assert page.locator('.line').count()==2
        page.fill('[name=reply]','qa@example.com')
        assert 'qa@example.com' not in page.evaluate('JSON.stringify(sessionStorage)+JSON.stringify(localStorage)')
        page.click('#clear')
        page.click('#keep')
        assert page.input_value('[name=reply]')=='qa@example.com'
        page.click('#clear')
        page.press('#confirmClear','Enter')
        assert page.evaluate("!sessionStorage.getItem('abel.quote.v23')&&!localStorage.getItem('abel.quote.v2')")
        page.press('#import','Enter')
        page.fill('#paste','\n'.join('Plant '+str(i)+',1,25G' for i in range(140)))
        page.click('#parse')
        page.click('#builder .btn')
        assert 'attach' in page.inner_text('#long')
        assert 'body=' not in page.get_attribute('#email','href')
        page.keyboard.press('Escape')
        assert page.evaluate('document.activeElement.matches(".hero [data-import]")')
        page.close()
        print(width,'passed')
    browser.close()
