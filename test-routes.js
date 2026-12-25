const assert = require('assert').strict;
const fs = require('fs');
const path = require('path');
const { publicFile } = require('./server');

const routes = ['/', '/start', '/starting-clue.html', '/certificate', '/js/quest.js', '/css/quest.css'];
for (let i = 1; i <= 10; i++) routes.push('/stop/' + i);
for (const route of routes) {
  const file = publicFile(route + '?print=1');
  assert.ok(file.startsWith(path.join(__dirname, 'public') + path.sep));
  assert.ok(fs.statSync(file).isFile(), route);
}
for (const invalid of ['', 'relative', '/.hidden', '/css/./quest.css', '/bad:name']) {
  assert.strictEqual(publicFile(invalid), null);
}
console.log('All ' + routes.length + ' public routes and invalid-name checks passed.');
