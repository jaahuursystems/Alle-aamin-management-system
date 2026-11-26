/** Pharmacy: medicine details, batches with expiry dates, earliest-expiry-first, write-off of expired stock.  Run: node tests/backend-pharma.test.js */
const assert = require('assert');
const { makeEnv } = require('./gas-mock');
let passed = 0;
function t(name, f) { try { f(); passed++; console.log('  ok  ' + name); } catch (e) { console.log('  FAIL ' + name + '\n       ' + (e.stack || e).toString().split('\n').slice(0, 4).join('\n       ')); process.exitCode = 1; } }
const env = makeEnv({ now: '2026-11-26T08:00:00Z' });
const pins = {}; env.ctx.setup().split('\n').forEach(l => { const m = l.match(/^(\w+): (\d{4})$/); if (m) pins[m[1]] = m[2]; });
const ids = {}; env.call('names').users.forEach(u => ids[u.name] = u.id);
const H = env.call('login', { userId: ids.Hussein, pin: pins.Hussein }), R = env.call('login', { userId: ids.Raxma, pin: pins.Raxma });
const boot = () => env.call('boot', {}, H.token);
const prod = id => boot().products.find(p => p.id === id);
const sell = (items) => { const x = env.call('sync', { ops: [{ qid: 'q' + Math.random(), action: 'sale.create', data: { id: 'S' + Math.random().toString(36).slice(2), business: 'shop', method: 'cash', items } }] }, R.token).results[0]; if (!x.ok) console.log('     sale error:', x.error); return x; };
let amox, para;
env.call('shift.open', { business: 'shop', openCash: 0 }, R.token);

t('new medicine keeps generic name, form, strength, shelf, prescription flag; opening stock becomes a batch', () => {
  const r = env.call('prod.save', { business: 'shop', name: 'Amoxil 500', generic: 'Amoxicillin', form: 'Capsule', strength: '500 mg', shelf: 'A3', rx: 1,
    price: 12000, cost: 8000, stock: 10, lowStock: 2, expiry: '2027-03-31', batch: 'AMX-01' }, H.token);
  assert.ok(r.ok, r.error); amox = r.product;
  assert.strictEqual(amox.generic, 'Amoxicillin'); assert.strictEqual(amox.form, 'Capsule'); assert.strictEqual(amox.strength, '500 mg'); assert.strictEqual(amox.shelf, 'A3'); assert.strictEqual(+amox.rx, 1);
  const b = boot().batches.filter(x => x.productId === amox.id); assert.strictEqual(b.length, 1); assert.strictEqual(b[0].batch, 'AMX-01'); assert.strictEqual(b[0].expiry, '2027-03-31'); assert.strictEqual(+b[0].qty, 10);
});
t('a new delivery adds stock and a second batch; tablets sold by the strip count in pieces', () => {
  para = env.call('prod.save', { business: 'shop', name: 'Panadol', generic: 'Paracetamol', form: 'Tablet', price: 10000, cost: 6000, stock: 0, loose: 1, perPack: 10, looseTable: [[1, 1000]] }, H.token).product;
  let r = env.call('batch.add', { id: 'BX1', productId: para.id, qty: 2, batch: 'P-OLD', expiry: '2026-12-10' }, H.token); assert.ok(r.ok, r.error);
  assert.strictEqual(+r.product.stock, 20, '2 boxes × 10 tablets');
  r = env.call('batch.add', { id: 'BX2', productId: para.id, qty: 3, batch: 'P-NEW', expiry: '2028-01-31' }, H.token); assert.ok(r.ok, r.error);
  assert.strictEqual(+r.product.stock, 50);
  assert.ok(env.call('batch.add', { id: 'BX2', productId: para.id, qty: 3, batch: 'P-NEW', expiry: '2028-01-31' }, H.token).dup, 'sent twice is saved once');
  assert.strictEqual(+prod(para.id).stock, 50);
  assert.throws(() => { const x = env.call('batch.add', { productId: para.id, qty: 1 }, H.token); if (!x.ok) throw new Error(x.error); }, /expiry/);
});
t('expiring list: nearest expiry of what is still on the shelf (earliest sold first)', () => {
  let rep = env.call('report', { business: 'all' }, H.token);
  const e = rep.expiring.find(x => x.id === para.id); assert.ok(e, 'Panadol expiring within 90 days'); assert.strictEqual(e.expiry, '2026-12-10'); assert.ok(!e.expired);
  // sell 20 tablets: the old batch (Dec 2026) is used up first → nothing expiring soon any more
  assert.ok(sell([{ productId: para.id, qty: 20, unit: 'pc' }]).ok);
  rep = env.call('report', { business: 'all' }, H.token);
  assert.ok(!rep.expiring.find(x => x.id === para.id), 'old batch sold out');
  const live = boot().batches.filter(x => x.productId === para.id); assert.deepStrictEqual(live.map(b => b.batch), ['P-NEW']);
});
t('write-off of an expired batch takes only what is left of it off the stock', () => {
  const r0 = env.call('batch.add', { id: 'BX3', productId: amox.id, qty: 5, batch: 'AMX-EXP', expiry: '2026-11-01' }, H.token); assert.ok(r0.ok, r0.error);
  assert.strictEqual(+prod(amox.id).stock, 15);
  assert.ok(sell([{ productId: amox.id, qty: 2 }]).ok);           // 2 sold from the earliest (expired) batch → 3 left there
  const rep = env.call('report', { business: 'all' }, H.token).expiring.find(x => x.id === amox.id); assert.ok(rep.expired, 'shows as expired');
  const r = env.call('batch.writeoff', { id: 'BX3', reason: 'expired' }, H.token); assert.ok(r.ok, r.error);
  assert.strictEqual(r.removed, 3); assert.strictEqual(+r.product.stock, 10);
  assert.ok(!r.batches.find(b => b.id === 'BX3'));
  assert.ok(env.call('batch.writeoff', { id: 'BX3' }, H.token).dup, 'twice = once'); assert.strictEqual(+prod(amox.id).stock, 10);
  const log = env.sheets.StockLog.data.slice(-1)[0]; assert.ok(log.includes('expired') && log.includes(-3));
});
t('staff without "manage products" cannot add or write off batches', () => {
  const r = env.call('batch.add', { productId: amox.id, qty: 1, expiry: '2027-01-01' }, R.token); assert.ok(!r.ok && /NOPERM/.test(r.error));
  const w = env.call('batch.writeoff', { id: 'BX1' }, R.token); assert.ok(!w.ok && /NOPERM/.test(w.error));
});
t('supplier purchase with expiry and batch number records the batch', () => {
  const s = env.call('sup.save', { business: 'shop', name: 'Medi Supplies' }, H.token).supplier;
  const r = env.call('sup.purchase', { id: 'PU1', supplierId: s.id, items: [{ kind: 'p', refId: amox.id, qty: 4, cost: 7500, batch: 'AMX-02', expiry: '2027-08-31' }], paid: 0 }, H.token); assert.ok(r.ok, r.error);
  assert.strictEqual(+prod(amox.id).stock, 14);
  assert.ok(boot().batches.find(b => b.batch === 'AMX-02' && b.expiry === '2027-08-31' && +b.qty === 4));
});
t('import makes batches for rows with stock and expiry, and keeps generic/form/shelf', () => {
  const r = env.call('prod.import', { business: 'shop', rows: [{ name: 'Flagyl 400', generic: 'Metronidazole', form: 'Tablet', shelf: 'B1', rx: '1', price: '5000', stock: '30', expiry: '2027-02-28', batch: 'FG9' }] }, H.token);
  assert.ok(r.ok, r.error); const p = boot().products.find(x => x.name === 'Flagyl 400');
  assert.strictEqual(p.generic, 'Metronidazole'); assert.strictEqual(+p.rx, 1);
  assert.ok(boot().batches.find(b => b.productId === p.id && b.batch === 'FG9' && +b.qty === 30));
});
t('purchase order: expiry typed when ordering ("received now") or when the goods arrive becomes a batch', () => {
  const s = env.call('sup.save', { business: 'shop', name: 'Pharma Co' }, H.token).supplier;
  let r = env.call('po.save', { id: 'PO-A', isNew: 1, supplierId: s.id, items: [{ kind: 'p', refId: para.id, qty: 1, cost: 6000, batch: 'P-R', expiry: '2027-05-31' }], receiveNow: 1 }, H.token); assert.ok(r.ok, r.error);
  assert.ok(boot().batches.find(b => b.batch === 'P-R' && b.expiry === '2027-05-31' && +b.qty === 10), '1 box = 10 tablets');
  r = env.call('po.save', { id: 'PO-B', isNew: 1, supplierId: s.id, items: [{ kind: 'p', refId: amox.id, qty: 2, cost: 7000 }] }, H.token); assert.ok(r.ok, r.error);
  r = env.call('po.receive', { id: 'PO-B', lines: [{ qty: 2, cost: 7000, batch: 'AMX-03', expiry: '2027-09-30' }] }, H.token); assert.ok(r.ok, r.error);
  assert.ok(boot().batches.find(b => b.batch === 'AMX-03' && b.expiry === '2027-09-30' && +b.qty === 2));
});
console.log(passed + ' passed');
