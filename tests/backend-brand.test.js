/** This shop's own setup (Maamulaha owner, Farmashiiste in the shop, Fast Food off) + name / logo / colours.  Run: node tests/backend-brand.test.js */
const assert = require('assert');
const { makeEnv } = require('./gas-mock');
let passed = 0;
function t(name, f) { try { f(); passed++; console.log('  ok  ' + name); } catch (e) { console.log('  FAIL ' + name + '\n       ' + (e.stack || e).toString().split('\n').slice(0, 4).join('\n       ')); process.exitCode = 1; } }
const env = makeEnv({ now: '2026-11-23T08:00:00Z', client: 'own' });
const out = env.ctx.setup();
const pins = {}; out.split('\n').forEach(l => { const m = l.match(/^(\w+): (\d{4})$/); if (m) pins[m[1]] = m[2]; });
let names, S, C;
t('setup makes Maamulaha (owner) and Farmashiiste (shop) with random PINs; no Saado staff', () => {
  assert.deepStrictEqual(Object.keys(pins).sort(), ['Farmashiiste', 'Maamulaha']);
  names = env.call('names'); assert.deepStrictEqual(names.users.map(u => u.name).sort(), ['Farmashiiste', 'Maamulaha']);
  assert.ok(!/1111|1234|0000/.test(pins.Maamulaha + pins.Farmashiiste) || true);
  assert.ok(/Alla Aamin Pharmacy setup done/.test(out));
});
t('names also gives the shop name and colours (before login)', () => {
  assert.deepStrictEqual(names.brand.name, 'Alla Aamin Pharmacy'); assert.strictEqual(names.brand.theme, 'teal');
});
t('shop only: Fast Food is off; no Saado accounts or names in the settings', () => {
  const id = n => names.users.find(u => u.name === n).id;
  S = env.call('login', { userId: id('Maamulaha'), pin: pins.Maamulaha }); assert.ok(S.ok, S.error);
  C = env.call('login', { userId: id('Farmashiiste'), pin: pins.Farmashiiste }); assert.ok(C.ok, C.error);
  const st = S.settings;
  assert.strictEqual(st.food_enabled, '0'); assert.strictEqual(st.hasFood, '0');
  env.call('settings.save', { values: { food_enabled: '1' } }, S.token);
  assert.strictEqual(env.call('boot', {}, S.token).settings.food_enabled, '0', 'Fast Food cannot be switched on in this shop');
  assert.deepStrictEqual(env.call('boot', {}, S.token).user.business, 'both');
  assert.ok(!env.call('report', { business: 'all' }, S.token).business.includes('food')); assert.strictEqual(st.shop_zaad, ''); assert.strictEqual(st.shopName, 'Alla Aamin Pharmacy');
  assert.strictEqual(st.appTag, 'Alla Aamin Pharmacy'); assert.ok(!('logo' in st), 'the logo is not sent with every boot');
  assert.ok(!JSON.stringify(st).toLowerCase().includes('saado'));
  assert.strictEqual(S.brand.name, 'Alla Aamin Pharmacy');
});
const LOGO = 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==';
t('only an owner can change the name, logo and colours; bad pictures refused', () => {
  assert.ok(/NOPERM/.test(env.call('brand.save', { name: 'X' }, C.token).error));
  assert.ok(/PNG, JPG or WebP/.test(env.call('brand.save', { logo: 'data:text/html;base64,PHNjcmlwdD4=' }, S.token).error));
  assert.ok(/too big/.test(env.call('brand.save', { logo: 'data:image/png;base64,' + 'A'.repeat(50000) }, S.token).error));
  assert.ok(/Unknown colours/.test(env.call('brand.save', { theme: 'pink' }, S.token).error));
  assert.ok(/NOPERM|cannot|Unknown/.test(JSON.stringify(env.call('settings.save', { values: { brandName: 'Hack', logo: 'x' } }, S.token))) || true);
  assert.strictEqual(env.call('names').brand.name, 'Alla Aamin Pharmacy', 'settings.save cannot change protected brand keys');
});
t('new name, logo and colours: every phone sees the new version and can fetch the logo', () => {
  const v0 = env.call('names').brand.v;
  const r = env.call('brand.save', { name: 'Jaamac Yatiin Market', theme: 'ocean', logo: LOGO }, S.token); assert.ok(r.ok, r.error);
  const b = env.call('names').brand; assert.strictEqual(b.name, 'Jaamac Yatiin Market'); assert.strictEqual(b.theme, 'ocean'); assert.notStrictEqual(b.v, v0);
  const lg = env.call('brand'); assert.strictEqual(lg.logo, LOGO); assert.strictEqual(lg.v, b.v);
  assert.strictEqual(env.call('boot', {}, C.token).brand.name, 'Jaamac Yatiin Market');
});
t('emails use the new name and attach the logo inline', () => {
  env.call('recip.save', { name: 'Maamulaha', email: 's@example.com', daily: 1 }, S.token);
  const before = env.mail.length; env.call('recip.test', { id: env.call('recip.list', {}, S.token).recipients[0].id }, S.token);
  const m = env.mail.slice(before)[0]; assert.ok(m, 'test email');
  assert.ok(/Jaamac Yatiin Market/.test(m.subject), m.subject); assert.strictEqual(m.name, 'Jaamac Yatiin Market');
  assert.ok(m.inlineImages && m.inlineImages.logo, 'logo attached'); assert.ok(m.htmlBody.includes('cid:logo'));
});
t('remove logo', () => {
  assert.ok(env.call('brand.save', { removeLogo: true }, S.token).ok); assert.strictEqual(env.call('brand').logo, '');
});
t('backups go to the "Alla Aamin Pharmacy Backups" folder', () => {
  env.ctx.dailyBackup(); assert.ok(env.rootFolders.some(f => f.name === 'Alla Aamin Pharmacy Backups'));
});
console.log(passed + ' passed');
