"""可选依赖 Python Playwright 与已安装的 Chrome。无头核对两页入口、机位与实渲图。"""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
cache=root/'过程'
cache.mkdir(exist_ok=True)
for name in ('TEMP','TMP','HOME','LOCALAPPDATA','APPDATA'):
    os.environ[name]=str(cache)

def ready(page):
    page.wait_for_function("""() => document.querySelector('#state').hidden ||
      /失败|无法|异常|error/i.test(document.querySelector('#message').innerText)""")
    assert page.locator('#state').is_hidden(),page.locator('#message').text_content()

def frame(page):
    error=page.evaluate("""() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(()=>{
        const gl=document.querySelector('#scene').getContext('webgl2');
        resolve(gl.isContextLost()?-1:gl.getError());
    })))""")
    assert error==0,error

def check(page):
    errors=[]
    page.on('pageerror',lambda error:errors.append(str(error)))
    page.on('console',lambda msg:errors.append(msg.text[:256]) if msg.type=='error' else None)
    page.set_default_timeout(120000)
    page.goto((root/'街区漫游.html').as_uri()+'?view=3')
    ready(page)
    frame(page)
    assert page.evaluate('VIEWS.length')==160
    page.locator('#core').click()
    page.wait_for_url('**?view=03')
    ready(page)
    shots=page.evaluate('Object.keys(STILLS).map(Number)')
    views=page.evaluate("Array.from(document.querySelectorAll('.entry'),e=>+e.dataset.view)")
    assert len(set(views))==len(views)==page.evaluate('VIEWS.length')
    assert {3,6,52,53,56,57,58,59}<=set(views)
    for n in views:
        page.locator('#all').click()
        page.locator(f'.entry[data-view="{n}"]').click()
        frame(page)
        assert int(page.locator('#number').text_content())==n
        if n in (3,6,53,56,57,58,59):
            page.screenshot(path=cache/f'网页实测_{n:02}.png')
        if n in shots:
            page.keyboard.press('v')
            page.locator('#image').evaluate('(image)=>image.decode()')
            assert page.locator('#image').is_visible()
            page.keyboard.press('v')
            assert page.locator('#image').is_hidden()
    page.keyboard.press('6')
    page.locator('#orbit').click()
    page.mouse.move(320,210)
    page.mouse.down()
    page.mouse.move(386,275)
    page.mouse.up()
    frame(page)
    page.keyboard.press('r')
    page.locator('#fly').click()
    page.set_viewport_size({'width':390,'height':820})
    page.keyboard.press('3')
    frame(page)
    assert page.evaluate('document.documentElement.scrollWidth')<=390
    page.locator('a[href="街区漫游.html"]:visible').first.click()
    page.wait_for_function('typeof VIEWS!=="undefined" && VIEWS.length===160')
    ready(page)
    frame(page)
    assert not errors,errors[:3]
    print('通过',len(views),'个实时机位，',len(shots),'张实渲图，全城双向跳转、环绕及窄屏检查。')

if __name__=='__main__':
    with sync_playwright() as p:
        browser=p.chromium.launch(channel='chrome',headless=True,args=[
            '--disable-background-networking','--disable-sync','--disable-extensions',
            '--no-first-run','--disable-component-update'])
        try:
            check(browser.new_page(viewport={'width':1032,'height':688}))
        finally:
            browser.close()
