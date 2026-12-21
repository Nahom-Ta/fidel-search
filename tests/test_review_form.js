const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const { test } = require('node:test');

test('review form saves, switches reviewers, and exports only completed grades', async () => {
  const template = fs.readFileSync(path.join(__dirname, '../bench/review_form.html'), 'utf8');
  const script = template.split('<script>').at(-1).split('</script>')[0].replace('__BATCH_ID__', 'test-batch');
  function element() {
    const handlers = {};
    return { value: '', textContent: '', dataset: {}, addEventListener: (name, fn) => { handlers[name] = fn; },
      setAttribute: () => {}, click: () => handlers.click?.(), fire: name => handlers[name]?.(), remove: () => {} };
  }
  const ids = new Map();
  const lookup = id => {
    if (!ids.has(id)) ids.set(id, element());
    return ids.get(id);
  };
  const grades = [0, 1, 2].map(grade => ({ ...element(), dataset: { grade: String(grade) } }));
  lookup('candidates').textContent = JSON.stringify([
    { candidate_id: 'one', query: 'first', document_text: 'article one' },
    { candidate_id: 'two', query: 'second', document_text: 'article two' },
  ]);
  const drafts = new Map();
  let exported;
  const context = {
    document: { getElementById: lookup, querySelectorAll: () => grades, createElement: element, body: { appendChild: () => {} } },
    localStorage: { getItem: key => drafts.get(key), setItem: (key, value) => drafts.set(key, value) },
    Blob, URL: { createObjectURL: blob => { exported = blob; return 'blob:test'; }, revokeObjectURL: () => {} },
    setTimeout: fn => fn(),
  };
  vm.runInNewContext(script, context);
  assert.equal(lookup('count').textContent, '0 / 2 graded');
  lookup('reviewer').value = 'reviewer-01'; lookup('reviewer').fire('input');
  grades[2].click();
  assert.equal(lookup('count').textContent, '1 / 2 graded');
  lookup('next').click();
  assert.equal(lookup('query').textContent, 'second');
  lookup('export').click();
  assert.deepEqual(JSON.parse((await exported.text()).trim()), { candidate_id: 'one', reviewer_id: 'reviewer-01', grade: 2 });
  lookup('reviewer').value = 'reviewer-02'; lookup('reviewer').fire('input');
  assert.equal(lookup('count').textContent, '0 / 2 graded');
  lookup('reviewer').value = 'reviewer-01'; lookup('reviewer').fire('input');
  assert.equal(lookup('count').textContent, '1 / 2 graded');
});
