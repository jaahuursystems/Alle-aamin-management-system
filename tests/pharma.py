"""Pharmacy screens: medicine details, batches & expiry, write-off, new delivery, prescription check at the sale, expiry on purchase orders.
Run: POS_CLIENT=own node tests/server.js 8788 &  then  python3 tests/pharma.py"""
import json, time, datetime, urllib.request
from playwright.sync_api import sync_playwright
BASE = 'http://localhost:8788'
pins = json.load(urllib.request.urlopen(BASE + '/__pins'))
TODAY = time.strftime('%Y-%m-%d', time.gmtime(time.time() + 3 * 3600))
NOW = TODAY + 'T09:00:00Z'
urllib.request.urlopen(BASE + '/__time?t=' + NOW)
D = lambda n: (datetime.date.fromisoformat(TODAY) + datetime.timedelta(days=n)).isoformat()
def sheet(name):
    d = json.load(urllib.request.urlopen(BASE + '/__sheet?name=' + name)) or [[]]
    return [dict(zip(d[0], r)) for r in d[1:]]
n = [0]; errors = []
def ok(m): n[0] += 1; print('  ok ', m, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    page = b.new_context(viewport={'width': 393, 'height': 851}, is_mobile=True, has_touch=True).new_page()
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
    page.clock.install(time=NOW)
    page.goto(BASE + '/'); page.wait_for_selector('#dd')
    page.click('#dd'); page.click('.ddlist button:has-text("Maamulaha")')
    for d in pins['Maamulaha']: page.click(f'.pad button[data-k="{d}"]')
    page.click('.pad button.go'); page.wait_for_selector('#nav:not(.hidden)')
    page.evaluate("""async (D) => {
      const A = App;
      await A.api('prod.save', { business: 'shop', name: 'Amoxil 500mg', generic: 'Amoxicillin', strength: '500 mg', form: 'Capsule', shelf: 'B2', rx: 1, category: 'Antibiotics', price: 30000, cost: 22000, stock: 10, lowStock: 2, expiry: D.far, batch: 'AMX88' });
      const pa = (await A.api('prod.save', { business: 'shop', name: 'Panadol', generic: 'Paracetamol', strength: '500 mg', form: 'Tablet', shelf: 'A1', category: 'Pain & fever', price: 4000, cost: 2500, stock: 0, lowStock: 1, loose: 1, perPack: 10, looseTable: [[1, 500], [10, 4000]] })).product;
      await A.api('batch.add', { productId: pa.id, qty: 1, batch: 'PN-OLD', expiry: D.past });
      await A.api('batch.add', { productId: pa.id, qty: 3, batch: 'PN-NEW', expiry: D.far });
      await A.api('prod.save', { business: 'shop', name: 'Vitamin C 1000', generic: 'Ascorbic acid', form: 'Tablet', category: 'Vitamins', shelf: 'C1', price: 8000, cost: 5000, stock: 6, expiry: D.soon, batch: 'VC1' });
      await A.api('sup.save', { business: 'shop', name: 'Medi Supplies', phone: '063' });
      await A.api('shift.open', { id: A.uid('SH'), business: 'shop', openCash: 0 });
      await A.refresh(true);
    }""", {'far': D(500), 'past': D(-5), 'soon': D(30)})
    ok('test medicines added (Amoxil Rx, Panadol by the tablet with an expired and a good batch, Vitamin C expiring soon)')

    page.goto(BASE + '/#products'); page.wait_for_selector('#pl .li')
    t = page.inner_text('#pl'); assert 'Amoxicillin · 500 mg · Capsule · Khaanad B2' in t or 'Amoxicillin · 500 mg · Kaabsal · Khaanad B2' in t, t
    page.click('#fl .chip[data-v="exp"]'); page.wait_for_timeout(200)
    t = page.inner_text('#pl'); assert 'Panadol' in t and 'Vitamin C' in t and 'Amoxil' not in t, t
    assert 'DHACAY' in t or 'EXPIRED' in t, t
    page.screenshot(path='/tmp/shots/ph-01-expiring.png'); ok('Medicines → Expiring: Panadol (expired batch) and Vitamin C (soon), earliest first')
    page.fill('#q', 'paracetamol'); page.wait_for_timeout(150); assert 'Panadol' in page.inner_text('#pl'); page.fill('#q', ''); ok('search by generic name')

    page.click('#fl .chip[data-v="all"]'); page.click('#pl .li:has-text("Panadol")'); page.wait_for_selector('.sheet .brow')
    assert page.locator('.sheet .brow').count() == 2 and page.locator('.sheet .brow.bx').count() == 1
    assert 'PN-OLD' in page.inner_text('.sheet .brow.bx') and '1 sanduuq' not in page.inner_text('.sheet .brow.bx')
    page.wait_for_timeout(500); page.locator('.sheet .batches').scroll_into_view_if_needed(); page.wait_for_timeout(200); page.screenshot(path='/tmp/shots/ph-02-batches.png'); ok('medicine form shows batches: expired one in red')
    page.click('.sheet .brow.bx [data-off]'); page.wait_for_selector('.ov:last-child .sheet:has-text("PN-OLD")'); page.click('.ov:last-child .ft .btn.red')
    page.wait_for_selector('.toast.ok'); page.wait_for_function("App.S.data.products.find(p => p.name === 'Panadol').stock == 30")
    ok('write-off of the expired batch: 10 tablets off, stock 30')
    page.wait_for_function("document.querySelectorAll('.ov:not(.closing) .sheet .brow').length === 1 && !document.querySelector('.ov:not(.closing) .sheet .brow.bx')")
    page.screenshot(path='/tmp/shots/ph-02b-after-writeoff.png', full_page=True)
    page.click('.ov:not(.closing) .ft .btn.gold'); page.wait_for_selector('.ov', state='detached')

    page.goto(BASE + '/#products'); page.wait_for_selector('#pl .li'); page.click('#pl .li:has-text("Vitamin C")'); page.wait_for_selector('#nb')
    page.click('#nb'); page.wait_for_selector('#bf')
    page.fill('#bf [name=qty]', '12'); page.fill('#bf [name=expiry]', D(700)); page.fill('#bf [name=batch]', 'VC2')
    page.wait_for_timeout(500); page.screenshot(path='/tmp/shots/ph-03-delivery.png'); page.click('.ov:last-child .ft .btn.gold')
    page.wait_for_function("App.S.data.products.find(p => p.name === 'Vitamin C 1000').stock == 18")
    page.wait_for_function("document.querySelectorAll('.ov:not(.closing) .sheet .brow').length === 2"); page.screenshot(path='/tmp/shots/ph-03b-vitc.png', full_page=True)
    page.click('.ov:not(.closing) .ft .btn.gold'); page.wait_for_selector('.ov', state='detached')
    assert any(r.get('batch') == 'VC2' for r in sheet('Batches')); ok('new delivery: +12 with batch VC2 and its expiry')

    page.goto(BASE + '/#sell'); page.wait_for_selector('.tile')
    assert page.locator('.tile:has-text("Amoxil") .rx').count() == 1; ok('sell screen: Amoxil tile shows Rx')
    page.click('.tile:has-text("Amoxil")'); page.click('.tile:has-text("Vitamin C")'); page.click('#payBtn'); page.wait_for_selector('.rxcard')
    page.wait_for_timeout(500); page.screenshot(path='/tmp/shots/ph-04-rx-pay.png')
    page.click('.ov .ft .btn.gold'); page.wait_for_selector('.toast.err'); assert page.locator('.rxcard').count() == 1; ok('prescription item: cannot complete without ticking "seen"')
    page.fill('#rxn', 'Axmed Cali / Dr. Hodan'); page.check('#rxok'); page.click('.ov .ft .btn.gold'); page.wait_for_selector('.toast.ok')
    page.wait_for_function("!JSON.parse(localStorage.getItem('aam_queue')||'[]').length", timeout=8000)
    s = sheet('Sales')[-1]; assert s['note'] == 'Rx: Axmed Cali / Dr. Hodan', s; ok('sale saved with the prescription note')

    page.goto(BASE + '/#purchasing'); page.wait_for_selector('.fab'); page.click('.fab'); page.wait_for_selector('#iq')
    page.fill('#iq', 'Amox'); page.click('#ir .li'); page.wait_for_selector('#il [data-k=expiry]')
    page.fill('#il [data-k=qty]', '5'); page.fill('#il [data-k=cost]', '21000'); page.fill('#il [data-k=expiry]', D(600)); page.fill('#il [data-k=batch]', 'AMX99')
    page.check('#rcv'); page.screenshot(path='/tmp/shots/ph-05-po.png', full_page=True)
    page.click('.ov .ft .btn.ghost:has-text("Draft"), .ov .ft .btn.ghost:has-text("Kaydi")') if False else page.click('.ov .ft .btn.ghost')
    page.wait_for_function("App.S.data.products.find(p => p.name === 'Amoxil 500mg').stock == 14", timeout=8000)
    assert any(r.get('batch') == 'AMX99' for r in sheet('Batches')); ok('purchase order received at once: batch AMX99 with expiry recorded')

    page.goto(BASE + '/'); page.wait_for_selector('.hero'); page.wait_for_selector('#dash .li', timeout=8000)
    page.screenshot(path='/tmp/shots/ph-06-home.png', full_page=True)
    assert 'dhacaya' in page.inner_text('#dash').lower() or 'expir' in page.inner_text('#dash').lower(); ok('home: expiring alert')
    b.close()
bad = [e for e in errors if 'vibrate' not in e and 'ERR_TUNNEL' not in e and 'Failed to load resource' not in e]
print('console errors:', bad or 'none'); assert not bad
print(n[0], 'steps passed')
