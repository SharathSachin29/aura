const assert = require('node:assert/strict');
const test = require('node:test');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');

// Execute the production functions with a minimal DOM that rejects HTML sinks.
class Element {
  constructor(tag) { this.tagName = tag; this.children = []; this.style = {}; }
  set innerHTML(value) { assert.equal(value, '', 'dynamic data reached an HTML sink'); this.children = []; }
  append(...children) { this.children.push(...children); }
  appendChild(child) { this.children.push(child); }
  replaceChildren(...children) { this.children = children; }
  addEventListener() {}
}
function load() {
  const nodes = new Map();
  const document = {
    createElement: tag => new Element(tag),
    getElementById: id => { if (!nodes.has(id)) nodes.set(id, new Element('div')); return nodes.get(id); }
  };
  const source = fs.readFileSync(path.join(__dirname, '../../aura/apps/web/js/neuroview.js'), 'utf8')
    .replace('return { load };', 'return { load, clearNeuroInsight, buildLayerControls };');
  const context = { window: {}, document };
  vm.runInNewContext(source, context);
  return { ui: context.window.NEUROVIEW, nodes };
}
test('server error markup remains literal text', () => {
  const { ui, nodes } = load();
  const payload = '<img src=x onerror="globalThis.compromised=true">';
  ui.clearNeuroInsight(payload);
  const list = nodes.get('nv-insight-lesions-list');
  assert.equal(list.children.length, 1);
  assert.equal(list.children[0].textContent, payload);
});
test('layer labels and counts cannot construct markup', () => {
  const { ui, nodes } = load();
  const payload = '<svg onload=alert(1)>';
  ui.buildLayerControls([{ label: payload, voxel_count: payload, available: true, color: 'red', key: 'x' }]);
  const children = nodes.get('nv-layers').children[0].children;
  assert.equal(children[0].checked, true);
  assert.equal(children[2].textContent, payload);
  assert.equal(children[3].textContent, payload + ' voxels');
});

test('fx.toast writes literal text and rejects HTML sinks', () => {
  const nodes = new Map();
  const makeEl = (tag) => {
    const el = new Element(tag);
    el.classList = { add() {}, remove() {}, toggle() {}, contains() { return false; } };
    return el;
  };
  const toastNode = makeEl('div');
  nodes.set('toast', toastNode);
  const fxSource = fs.readFileSync(path.join(__dirname, '../../aura/apps/web/js/fx.js'), 'utf8');
  const match = fxSource.match(/function toast\(msg\)\s*\{[\s\S]*?\n  \}/);
  assert.ok(match, 'toast function present in fx.js');
  const fnBody = `
    let toastT = null;
    ${match[0]}
    return toast;
  `;
  const context = {
    document: { getElementById: id => nodes.get(id) || null },
    requestAnimationFrame: () => {},
    setTimeout: () => 0,
    clearTimeout: () => {},
  };
  const toast = vm.runInNewContext(`(function(){ ${fnBody} })()`, context);
  const payload = '<img src=x onerror=alert(1)>';
  toast(payload);
  assert.equal(toastNode.hidden, false);
  assert.equal(toastNode.textContent, payload);
});

test('console.js defines esc() and uses textContent/esc on dynamic UI sinks', () => {
  const src = fs.readFileSync(path.join(__dirname, '../../aura/apps/web/js/console.js'), 'utf8');
  assert.match(src, /const esc = \(v\) =>/);
  assert.doesNotMatch(src, /parseMarkdown\(/);
  assert.match(src, /span\.textContent = String\(text \?\? ""\)/);
  assert.doesNotMatch(src, /txt\.innerHTML \+=.*\$\{why\}/);
  assert.doesNotMatch(src, /\$\{file\.name\}/);
  assert.doesNotMatch(src, /\$\{log\.actor\}/);
  assert.doesNotMatch(src, /\$\{text\}/);
});
