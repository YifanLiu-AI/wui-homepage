import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import './page-checks.mjs';
import { inspectBuild, inspectLayout, inspectSource } from './check-redirect.mjs';

const source = readFileSync(new URL('../_layouts/redirect-home.html', import.meta.url), 'utf8');
const from = 'https://wui.me/';
const to = 'https://yifanliu-ai.github.io/';
const redirect = inspectSource();

for (const [scenario, suffix] of [
  ['plain bookmark', ''],
  ['query only', '?from=paper'],
  ['fragment only', '#publications'],
  ['query before fragment', '?from=paper#news'],
  ['repeated and empty values', '?tag=a&tag=b&empty=&q=a+b'],
  ['escaped characters', '?q=%E6%9C%BA%E5%99%A8%E4%BA%BA%20%26%20AI#news%2F2025'],
  ['a URL inside the query stays data', '?next=https%3A%2F%2Fexample.org%2F#links'],
]) {
  test(scenario, () => assert.equal(redirect(from + suffix), to + suffix));
}

test('the preview only covers the legacy homepage', () => {
  for (const url of [from + 'papers/', 'https://example.org/', to]) {
    assert.throws(() => redirect(url), /homepage bookmark/);
  }
});

test('the script must preserve both parts in order', () => {
  const terms = ' + window.location.search + window.location.hash';
  for (const replacement of [
    ' + window.location.hash',
    ' + window.location.search',
    ' + window.location.hash + window.location.search',
  ]) {
    const changed = inspectLayout(source.replace(terms, replacement));
    assert.throws(() => changed(from + '?test=1#news'), /query or fragment/);
  }
});

test('a wrong canonical, delayed refresh or broken manual link fails', () => {
  for (const [old, replacement] of [
    ['rel="canonical" href="' + to, 'rel="canonical" href="' + from],
    ['0;url=', '5;url='],
    ['0;url=' + to, '0;url=' + from],
    ['<a href="' + to, '<a href="' + from],
    ['>yifanliu-ai.github.io</a>', '></a>'],
    ['<a href=', '<a hidden href='],
    ['<meta http-equiv="refresh"', '<!-- <meta http-equiv="refresh" --> <meta'],
  ]) {
    assert.throws(() => inspectLayout(source.replace(old, replacement)), assert.AssertionError);
  }
});

test('only the one expected inline replace call is evaluated', () => {
  for (const changed of [
    source.replace('location.replace', 'location.assign'),
    source.replace('replace("' + to, 'replace("' + from),
    source.replace('</script>', 'other();</script>'),
    source.replace('</head>', '<script src="extra.js"></script></head>'),
  ]) {
    assert.throws(() => inspectLayout(changed), assert.AssertionError);
  }
});

test('a generated site must contain the redirect and leave maintenance files out', () => {
  const entries = new Map();
  const inspect = () => inspectBuild('.', {
    existsSync: path => entries.has(path),
    readFileSync: path => entries.get(path),
  });
  assert.throws(inspect, /Build the site first/);
  entries.set('index.html', source.replace('0;url=' + to, '0;url=' + from));
  assert.throws(inspect, /refresh target/);
  entries.set('index.html', source);
  assert.equal(inspect()(from + '?a#b'), to + '?a#b');
  for (const path of ['agent-harness', 'docs/PRD.html', 'docs/PRD.md', '.github']) {
    entries.set(path, '');
    assert.throws(inspect, /Unexpected published path/);
    entries.delete(path);
  }
});
