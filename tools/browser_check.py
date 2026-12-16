#!/usr/bin/env python3
"""Optional browser QA. Requires playwright and local Chrome; produces /tmp artifacts."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json, re

OUT=Path('/tmp/performance-tools-talk-qa'); OUT.mkdir(exist_ok=True)
URL='http://127.0.0.1:8766/'
errors=[]
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless=True)
    context=browser.new_context(viewport={'width':1600,'height':1000},device_scale_factor=1)
    page=context.new_page()
    page.on('pageerror',lambda error: errors.append(str(error)))
    page.goto(URL)
    page.wait_for_selector('.slide.active')
    assert page.locator('.slide.active').get_attribute('id')=='slide-1'
    slide_count = page.locator('.slide').count()
    overflow=[]
    for i in range(1, slide_count + 1):
        page.goto(URL+f'#slide-{i}')
        page.wait_for_function('(id)=>document.querySelector(".slide.active").id===id',arg=f'slide-{i}')
        measurements=page.locator('.slide.active').evaluate('''s=>{
          if (s.classList.contains('demo')) return [];
          const footer=s.querySelector('.slide-footer').getBoundingClientRect();
          const body=s.querySelector('.slide-body').getBoundingClientRect();
          const source=s.querySelector('.slide-source');
          const limit=source?source.getBoundingClientRect().top:footer.top;
          const nodes=[...s.querySelectorAll('.slide-body *')].filter(e=>!e.children.length&&getComputedStyle(e).display!=='none');
          return nodes.filter(e=>{const r=e.getBoundingClientRect();return r.width&&r.height&&(r.bottom>limit+1||r.right>body.right+2||r.left<body.left-2)}).map(e=>({text:e.textContent.slice(0,90),tag:e.tagName,rect:e.getBoundingClientRect().toJSON(),limit}));
        }''')
        if measurements: overflow.append({'slide':i,'items':measurements})
        page.screenshot(path=str(OUT/f'slide-{i:02d}.png'))
    (OUT/'overflow.json').write_text(json.dumps(overflow,ensure_ascii=False,indent=2))
    page.keyboard.press('Home'); assert page.locator('.slide.active').get_attribute('id')=='slide-1'
    page.keyboard.press('ArrowRight'); assert page.locator('.slide.active').get_attribute('id')=='slide-2'
    page.keyboard.press('Space'); assert page.locator('.slide.active').get_attribute('id')=='slide-3'
    page.keyboard.press('n'); assert page.locator('#notes-panel').is_visible()
    assert '첫 측정을 어떻게 시작할지 정리하겠습니다.' in page.locator('#notes-copy').inner_text()
    page.screenshot(path=str(OUT/'notes.png'))
    page.keyboard.press('n'); assert not page.locator('#notes-panel').is_visible()
    page.goto(URL+'#slide-6')
    page.keyboard.press('ArrowRight')
    assert page.locator('.slide.active .slide-title').inner_text() == 'simpleperf: CPU 샘플링과 이벤트 추적'
    assert '-c 1 -e sched:sched_switch' in page.locator('.slide.active pre').inner_text()
    assert page.locator('#study-link').get_attribute('href') == 'presenter-guide.html#slide-7'
    page.keyboard.press('o'); assert page.locator('#overview').is_visible()
    page.locator('#overview-list button').nth(15).click()
    assert page.locator('.slide.active').get_attribute('id')=='slide-16'
    assert not page.locator('#overview').is_visible()
    assert page.locator('.slide.active').inner_text() == '시연'
    assert page.locator('#study-link').get_attribute('href') == 'presenter-guide.html#slide-16'
    page.keyboard.press('ArrowRight')
    assert page.locator('.slide.active').get_attribute('id') == 'slide-17'
    assert page.locator('.slide.active .slide-header').inner_text() == '정리'
    assert page.locator('#study-link').get_attribute('href') == 'presenter-guide.html#slide-17'
    page.keyboard.press('ArrowRight')
    assert page.locator('.slide.active .slide-title').inner_text() == '부록: 실행 전에 확인할 것'
    with page.expect_download() as d:
        page.locator('#export-button').click()
    download=d.value
    download.save_as(str(OUT/'exported.html'))
    exported=context.new_page(); exported.on('pageerror',lambda e: errors.append(str(e)))
    exported.goto((OUT/'exported.html').as_uri()+'#slide-17')
    assert exported.locator('.slide.active .slide-header').inner_text() == '정리'
    assert exported.locator('#overview-list button').count() == slide_count
    assert 'noindex' in exported.locator('meta[name="robots"]').get_attribute('content')
    exported.close()
    page.locator('#timer').click()
    page.wait_for_function('document.getElementById("timer").textContent!=="Ⅱ 00:00"',timeout=4000)
    page.locator('#timer').click(); assert page.locator('#timer').inner_text().startswith('▶')
    page.locator('#timer-reset').click(); assert page.locator('#timer').inner_text()=='▶ 00:00'
    page.locator('#fullscreen-button').click()
    assert page.evaluate('!!document.fullscreenElement')
    page.keyboard.press('Escape')
    page.emulate_media(media='print')
    page.pdf(path=str(OUT/'print.pdf'),prefer_css_page_size=True,print_background=True)
    pdf=(OUT/'print.pdf').read_bytes()
    count=len(re.findall(rb'/Type\s*/Page\b',pdf))
    assert count == slide_count, count
    page.emulate_media(media='screen')
    mobile=browser.new_context(viewport={'width':390,'height':844},device_scale_factor=1,is_mobile=True,has_touch=True)
    m=mobile.new_page(); m.on('pageerror',lambda e: errors.append(str(e)))
    m.goto(URL+'#slide-7'); m.screenshot(path=str(OUT/'mobile.png'))
    assert m.evaluate('document.documentElement.scrollWidth<=window.innerWidth')
    m.locator('#notes-button').click(); assert m.locator('#notes-panel').is_visible()
    m.screenshot(path=str(OUT/'mobile-notes.png'))
    m.locator('#close-notes').click()
    m.locator('#overview-button').click(); assert m.locator('#overview').is_visible()
    m.locator('#overview-list button').nth(15).click()
    assert m.locator('.slide.active').get_attribute('id')=='slide-16'
    assert m.locator('.slide.active').inner_text() == '시연'
    assert not errors,errors
    browser.close()
print(json.dumps({'slides':slide_count,'pdf_pages':count,'overflow':overflow,'browser_errors':errors,'checks':'keyboard, notes, overview, demo, HTML export, timer, fullscreen, print, mobile'},ensure_ascii=False,indent=2))
if overflow: raise SystemExit(1)
