import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { parseArgs } from 'node:util';
import { runInNewContext } from 'node:vm';

const root = fileURLToPath(new URL('../', import.meta.url));
const oldHome = 'https://wui.me/';
const newHome = 'https://yifanliu-ai.github.io/';
const example = oldHome + '?from=paper&tag=robotics#news';

function read(path) {
  return readFileSync(join(root, path), 'utf8').replaceAll('\r\n', '\n');
}

function one(matches, label) {
  const items = Array.from(matches);
  assert.equal(items.length, 1, 'Expected exactly one ' + label);
  return items[0];
}

// The layout is a small, static HTML document with quoted attributes.
// Check that document directly without loading it in a browser.
function attr(tag, name) {
  return new RegExp(String.raw`\s` + name + String.raw`\s*=\s*(["'])(.*?)\1`, 'i')
    .exec(tag)?.[2];
}

export function inspectLayout(html) {
  const page = html.replace(/<!--[\s\S]*?-->/g, '');
  const head = one(page.matchAll(/<head\b[^>]*>([\s\S]*?)<\/head>/gi), 'head')[1];
  const body = one(page.matchAll(/<body\b[^>]*>([\s\S]*?)<\/body>/gi), 'body')[1];
  const find = (pattern, key, value) => one(
    (head.match(pattern) ?? []).filter(tag => attr(tag, key)?.toLowerCase() === value),
    value + ' tag'
  );

  const canonical = find(/<link\b[^>]*>/gi, 'rel', 'canonical');
  const refresh = find(/<meta\b[^>]*>/gi, 'http-equiv', 'refresh');
  assert.equal(attr(canonical, 'href'), newHome, 'Unexpected canonical URL');
  assert.equal(attr(refresh, 'content'), '0;url=' + newHome, 'Unexpected refresh target');

  const link = one(body.matchAll(/(<a\s[^>]*>)\s*([^<]*)<\/a>/gi), 'manual link');
  assert.equal(attr(link[1], 'href'), newHome, 'Unexpected manual target');
  assert.ok(link[2].trim(), 'The manual link needs a label');
  assert.doesNotMatch(link[1], /\s(?:hidden\b|aria-hidden\s*=|style\s*=)/i);

  one(page.matchAll(/<script\b/gi), 'script');
  const script = one(head.matchAll(/<script>([\s\S]*?)<\/script>/gi), 'inline script')[1];
  // Only evaluate this narrow form of a literal replace call. No external
  // resources, page handlers or other JavaScript are run by the preview.
  const statement = /^\s*window\.location\.replace\(\s*(["'])https:\/\/yifanliu-ai\.github\.io\/\1(?:\s*\+\s*window\.location\.(?:search|hash))*\s*\);?\s*$/;
  assert.match(script, statement, 'Expected a direct replace call to the current homepage');

  return function preview(bookmark) {
    const url = new URL(bookmark);
    assert.ok(url.origin === new URL(oldHome).origin && url.pathname === '/' &&
      !url.username && !url.password, 'Use an https://wui.me/ homepage bookmark');
    const calls = [];
    const location = { search: url.search, hash: url.hash, replace: to => calls.push(to) };
    runInNewContext(script, { window: { location } }, { timeout: 1000 });
    assert.deepEqual(calls, [newHome + url.search + url.hash], 'Lost a query or fragment');
    return calls[0];
  };
}

export function inspectSource() {
  assert.equal(read('CNAME').trim(), 'wui.me', 'Check the legacy CNAME');
  const frontMatter = /^---\n([\s\S]*?)\n---(?:\n|$)/.exec(read('index.md'));
  assert.equal(frontMatter?.[1].trim(), 'layout: redirect-home', 'Check the root page layout');
  const excludes = /^exclude:\n((?:[ \t]+- .*(?:\n|$))+)/m.exec(read('_config.yml'));
  assert.match(excludes?.[1] ?? '', /^\s+- agent-harness\/\s*$/m, 'Exclude the offline tools');
  assert.match(read('docs/PRD.md'), /^---\npublished: false\n---\n/, 'Keep the brief unpublished');
  return inspectLayout(read('_layouts/redirect-home.html'));
}

export function inspectBuild(directory, files = { existsSync, readFileSync }) {
  for (const path of ['agent-harness', '.github', 'docs/PRD', 'docs/PRD.html', 'docs/PRD.md']) {
    assert.ok(!files.existsSync(join(directory, path)), 'Unexpected published path: ' + path);
  }
  const file = join(directory, 'index.html');
  assert.ok(files.existsSync(file), 'Build the site first. Missing ' + file);
  return inspectLayout(files.readFileSync(file, 'utf8'));
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const { values, positionals } = parseArgs({
    options: { built: { type: 'boolean' } },
    allowPositionals: true,
  });
  assert.ok(positionals.length <= 1, 'Provide one homepage URL');
  const preview = inspectSource();
  const built = values.built && inspectBuild(join(root, '_site'));
  const bookmark = positionals[0] ?? example;
  for (const sample of [oldHome, example, bookmark]) {
    const destination = preview(sample);
    if (built) assert.equal(built(sample), destination);
  }
  console.log('Bookmark   ' + bookmark);
  console.log('JavaScript ' + preview(bookmark));
  console.log('Fallback   ' + newHome);
  console.log(built ? 'OK · source + _site/index.html' : 'OK · source');
}
