const assert = require('assert').strict;
const fs = require('fs');
const vm = require('vm');
const source = fs.readFileSync(require.resolve('./public/js/quest.js'), 'utf8');

function run(storage) {
  const visible = new Set();
  const context = vm.createContext({
    localStorage: storage,
    document: {
      getElementById: id => ({
        style: {},
        classList: { remove: name => { if (name === 'hidden') visible.add(id); } },
        scrollIntoView() {},
      }),
    },
  });
  vm.runInContext(source, context);
  vm.runInContext('revealRiddle(1); revealRiddle(2)', context);
  assert(visible.has('riddle-section') && visible.has('collect-section'));
  assert(vm.runInContext('Quest.isComplete(1) && Quest.isComplete(2)', context));
}

const blocked = () => { throw new Error('storage unavailable'); };
run({ getItem: blocked, setItem: blocked });
run({ getItem: () => '{}', setItem: blocked });
for (let saved of ['null', '42', '[]', '{', '{"stop3_complete":true}']) {
  const previous = saved;
  run({
    getItem: () => saved,
    setItem(key, value) {
      assert.equal(key, 'nms_easter_progress');
      saved = value;
    },
  });
  const data = JSON.parse(saved);
  assert.equal(data.lastStop, 2);
  assert.equal(data.stop1_complete, true);
  if (previous.includes('stop3')) assert.equal(data.stop3_complete, true);
}
