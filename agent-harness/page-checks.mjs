import assert from 'node:assert/strict';
import { readFileSync, statSync } from 'node:fs';
import test from 'node:test';
import { runInNewContext } from 'node:vm';

const read = path => readFileSync(new URL('../' + path, import.meta.url), 'utf8');

// Exercise only the checked-in study HTML. No browser, personal progress or network.
function studyPage(path, initial = {}) {
  const local = new Map(Object.entries(initial));
  const handlers = {};
  const list = new Set();
  const elements = new Map();
  const element = id => {
    if (!elements.has(id)) elements.set(id, {
      id, value: '', dataset: {}, hidden: false, style: { setProperty() {} },
      focus() { document.activeElement = this; },
      setAttribute(key, value) { this[key] = value; },
      scrollIntoView() {},
    });
    return elements.get(id);
  };
  const document = {
    body: element('body'), activeElement: element('body'), documentElement: element('html'),
    getElementById: element, querySelector: name => name === 'header' ? element(name) : null, querySelectorAll: () => [],
    addEventListener(event, handler) { handlers[event] = handler; },
  };
  document.body.classList = {
    contains: name => list.has(name),
    toggle(name, enabled) { if (enabled) list.add(name); else list.delete(name); },
  };
  const sandbox = {
    document,
    window: { addEventListener() {}, scrollTo() {}, matchMedia: () => ({ addEventListener() {} }) },
    localStorage: {
      getItem: key => local.get(key) ?? null,
      setItem(key, value) { local.set(key, value); },
    },
  };
  const inline = read('sse/' + path).match(/<script>([\s\S]+?)<\/script>/)[1];
  const api = path === 'index.html' ? '({ order, cards, entry, visual, atlas, special, longAnswer, exam, paper, directory, originals, pagePath, change, menu })' : 'null';
  const page = runInNewContext(inline + '\n;' + api, sandbox, { filename: path, timeout: 4000 });
  return { page, element, document, local, handlers };
}

test('all study questions, answers, scans, individual routes and exam scores remain available', () => {
  const { page, element } = studyPage('index.html');
  assert.equal(page.cards.length, 87);
  assert.equal(new Set(page.order).size, 87);
  assert.equal(Object.keys(page.originals).length, 10);
  assert.equal(page.exam.length, 7);
  assert.equal(page.paper().match(/data-score=/g).length, 7);
  assert.match(page.directory(), /分块目录/);
  for (const [i, id] of page.order.entries()) {
    const key = 'q' + String(i + 1).padStart(2, '0');
    assert.equal(page.pagePath(key), '?part=' + key);
    page.change(key);
    const card = page.cards[id - 1];
    assert.ok(element('main').innerHTML.includes('id="q' + id + '"'));
    assert.ok(page.longAnswer(card).length > 0);
    for (const view of [page.entry(id), page.visual(id), page.special(card)]) {
      assert.doesNotMatch(view, /<svg\b|<button\b[^>]*>\s*<\/button>/i);
    }
  }
  assert.match(page.atlas(page.cards[32]), /风险矩阵/);
  assert.match(page.special(page.cards[26]), /未展开事件/);
});

test('a mobile reader can close the study directory and return to the same control', () => {
  const { page, element, document, handlers } = studyPage('index.html');
  page.menu(true);
  assert.equal(document.activeElement, element('find'));
  assert.equal(element('main').inert, true);
  assert.equal(element('menu')['aria-expanded'], 'true');
  handlers.keydown({ key: 'Escape' });
  assert.equal(document.activeElement, element('menu'));
  assert.equal(element('main').inert, false);
  assert.equal(element('menu')['aria-expanded'], 'false');
});

test('reset and undo use only question marks and restore focus', () => {
  const marks = 'scut-sse-2026-v2', paused = 'sse-paused-v1', prefs = 'sse-desk-3';
  const fake = { [marks]: '{"1":2,"2":1}', [paused]: '{"ids":[3]}', [prefs]: '{"notes":{"1":"example"}}' };
  const { local, element, document } = studyPage('reset.html', fake);
  element('reset').onclick();
  assert.equal(local.get(marks), '{}');
  assert.equal(local.get(paused), '{"ids":[]}');
  assert.equal(document.activeElement, element('undo'));
  element('undo').onclick();
  for (const [key, original] of Object.entries(fake)) assert.equal(local.get(key), original);
  assert.equal(document.activeElement, element('reset'));
});

test('the standalone academic example has no missing local links or auto-loaded remote assets', () => {
  const template = read('html_source_file/index.html');
  assert.doesNotMatch(template, /<svg\b|<a[^>]*href=""|<(?:script|link[^>]+stylesheet)[^>]*(?:src|href)="?https?:/i);
  for (const [, path] of template.matchAll(/(?:src|href)="((?:\.\/)?assets\/[^"]+)"/g)) {
    const asset = statSync(new URL('../html_source_file/' + path, import.meta.url));
    assert.ok(asset.isFile() && asset.size > 0, path);
  }
});
