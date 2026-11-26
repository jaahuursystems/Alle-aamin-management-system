// Release check: index.html, sw.js and app.js must all carry the same version, or phones keep the old files.
const fs = require('fs'), path = require('path'), R = f => fs.readFileSync(path.join(__dirname, '..', f), 'utf8');
const v = R('app.js').match(/APP_VERSION = '([\d.]+)'/)[1];
const bad = [];
(R('index.html').match(/\?v=[\d.]+/g) || []).forEach(x => { if (x !== '?v=' + v) bad.push('index.html ' + x); });
(R('sw.js').match(/\?v=[\d.]+/g) || []).forEach(x => { if (x !== '?v=' + v) bad.push('sw.js ' + x); });
if (!R('sw.js').includes("VERSION = 'aam-v" + v + "'")) bad.push('sw.js VERSION');
if (bad.length) { console.error('Version mismatch with', v, bad); process.exit(1); }
console.log('versions all', v, '- 1 passed');
