"""This shop as it really is (Maamulaha / Farmashiiste, no Fast Food): login page, no Fast Food anywhere, Share the app (QR).
Run: POS_CLIENT=own node tests/server.js 8788 &  then  python3 tests/own.py"""
import json, time, urllib.request
from playwright.sync_api import sync_playwright
BASE = 'http://localhost:8788'
pins = json.load(urllib.request.urlopen(BASE + '/__pins'))
urllib.request.urlopen(BASE + '/__time?t=' + time.strftime('%Y-%m-%d', time.gmtime(time.time() + 3 * 3600)) + 'T09:00:00Z')
n = [0]; errors = []
def ok(m): n[0] += 1; print('  ok ', m, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    page = b.new_context(viewport={'width': 393, 'height': 851}, is_mobile=True, has_touch=True).new_page()
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.clock.install(time=time.strftime('%Y-%m-%d', time.gmtime(time.time() + 3 * 3600)) + 'T09:00:00Z')
    page.goto(BASE + '/'); page.wait_for_function("document.getElementById('bname') && document.getElementById('bname').textContent.includes('Alla Aamin')")
    page.click('#dd'); names = page.inner_text('.ddlist'); assert 'Maamulaha' in names and 'Farmashiiste' in names and 'Hussein' not in names, names
    page.screenshot(path='/tmp/shots/own-01-login.png'); ok('login page: Alla Aamin Pharmacy, Maamulaha and Farmashiiste')
    page.goto(BASE + '/'); page.wait_for_selector('#jcredit')
    page.click('#jcredit'); page.wait_for_selector('.jov .jwa')
    href = page.get_attribute('.jov .jwa', 'href'); assert href.startswith('https://wa.me/252633051018'), href
    assert page.get_attribute('.jov .jcall', 'href') == 'tel:+252633051018'
    assert 'Zakariye Xariir Jaahuur' in page.inner_text('.jov') and 'FOUNDER' in page.inner_text('.jov') and 'Omar Abdirahman Omar' in page.inner_text('.jov') and 'LEAD PROGRAMMER' in page.inner_text('.jov') and page.locator('.jov .jsup .jwa').count() == 1
    page.wait_for_function("document.querySelector('.jov .jmk').naturalWidth > 50")
    page.screenshot(path='/tmp/shots/own-05-maker-login.png'); page.click('.jov .jx'); assert page.locator('.jov').count() == 0
    page.screenshot(path='/tmp/shots/own-06-login-credit.png'); ok('login: Jaahuur credit opens the Built-by page, WhatsApp and call links right')
    page.click('#dd'); page.click('.ddlist button:has-text("Maamulaha")')
    for d in pins['Maamulaha']: page.click(f'.pad button[data-k="{d}"]')
    page.click('.pad button.go'); page.wait_for_selector('#nav:not(.hidden)')
    page.wait_for_selector('.hero'); page.wait_for_timeout(500)
    txt = page.inner_text('#main') + page.inner_text('#top')
    assert 'Fast Food' not in txt and 'Cunto' not in txt, txt[:400]
    assert page.locator('.bizswitch').count() == 0 or page.locator('.bizswitch button').count() <= 1
    page.screenshot(path='/tmp/shots/own-02-home.png'); ok('home: no Fast Food, no business switch')
    page.goto(BASE + '/#settings'); page.wait_for_selector('#brandC'); page.wait_for_timeout(300)
    st = page.inner_text('#main')
    assert 'Fast Food' not in st and page.locator('[name=food_zaad]').count() == 0 and page.locator('[name=food_enabled]').count() == 0, st[:500]
    page.screenshot(path='/tmp/shots/own-03-settings.png', full_page=True); ok('settings: no Fast Food parts')
    page.goto(BASE + '/#users'); page.wait_for_selector('.fab'); page.click('.fab'); page.wait_for_selector('.sheet [name=name]')
    assert page.locator('.sheet [data-name=business]').count() == 0 and 'Agab' not in page.inner_text('.sheet') and 'ingredient' not in page.inner_text('.sheet').lower()
    page.fill('.sheet [name=name]', 'Amina'); page.click('.ov .ft .btn.gold'); page.wait_for_selector('.sheet:has-text("PIN")', timeout=8000); ok('new user form: no "Works at", no ingredients; user saved')
    page.goto(BASE + '/#more'); page.wait_for_selector('[data-r="share"]'); page.click('[data-r="share"]'); page.wait_for_selector('.qrimg')
    page.wait_for_function("document.querySelector('.qrimg').naturalWidth > 100")
    assert page.locator('a[href="icons/qr-poster.png"]').count() == 1
    page.screenshot(path='/tmp/shots/own-04-share.png', full_page=True); ok('Share the app: QR code and poster download')
    page.goto(BASE + '/#more'); page.wait_for_selector('.jli'); page.screenshot(path='/tmp/shots/own-07-more.png', full_page=True)
    page.click('.jli'); page.wait_for_selector('#main .jwa'); assert page.url.endswith('#maker')
    assert 'Waxaa sameeyey' in page.inner_text('#top') or 'Built by' in page.inner_text('#top')
    page.wait_for_function("document.querySelector('#main .jmk').naturalWidth > 50 && [...document.querySelectorAll('#main .jav img')].every(i => i.naturalWidth > 100)"); page.wait_for_timeout(400)
    page.screenshot(path='/tmp/shots/own-08-maker.png', full_page=True); ok('More: Jaahuur card opens the Built-by page')
    b.close()
print('console errors:', errors or 'none'); print(n[0], 'steps passed')
if errors: raise SystemExit(1)
