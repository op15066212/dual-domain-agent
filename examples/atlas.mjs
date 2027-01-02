// Re-render the actual site SVG and check linkable case steps.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {execFileSync} from 'node:child_process';
import {Script, runInNewContext} from 'node:vm';
import {graph, nodes, walkthrough, transitions, inheritance} from '../atlas/graph.mjs';

const source = path => readFileSync(new URL(path, import.meta.url), 'utf8').replaceAll('\r\n', '\n');
// The graph imports this module before binding controls. A pending request
// must not block module evaluation. Node exits with code 13 on unsettled await.
execFileSync(process.execPath, ['--input-type=module', '--eval', `
  import assert from 'node:assert/strict';
  globalThis.document = {querySelector: () => ({})};
  let requested = false;
  globalThis.fetch = () => {
    requested = true;
    return new Promise(() => {});
  };
  await import(${JSON.stringify(new URL('../atlas/proof-demo.mjs', import.meta.url).href)});
  assert.ok(requested);
`]);
const certificate = JSON.parse(source('../atlas/awm-certificate.json'));
const protocol = JSON.parse(source('../atlas/awm-protocol.json'));
const lifecycle = JSON.parse(source('../atlas/awm-lifecycle.json'));
const lifecycleText = lifecycle.transitions.map(row =>
  '- **' + row.from + ' → ' + row.to + '**：' + row.requires + '。' + row.update
    + '。核验：' + String.fromCharCode(96) + row.verification + String.fromCharCode(96) + '。'
).join('\n');
for (const file of ['../FLOW.md', '../PROMPT.md']) {
  const block = source(file).match(/^### 暂停、续跑与分账\n\n((?:- [^\n]+\n)+)/m);
  assert.equal(block?.[1].trimEnd(), lifecycleText, file + ' 的生命周期条款须与 Lean 导出一致');
}
assert.deepEqual(lifecycle.cases.map(row => row.accepted),
  [true, false, false, false, false, false, false, true, false, false, false, false]);
assert.deepEqual(certificate, {
  budget: 1, case: 'synthetic-budget-shortcut', old: '该次否定', replayHeldOut: false, revision: 2,
  unchecked: '未检验', updated: '该次符合',
});
if (process.argv.includes('--lean')) {
  const trace = execFileSync('lake', ['env', 'lean', '--run', 'ExportAWM.lean'], {
    cwd: new URL('../formal/', import.meta.url), encoding: 'utf8', timeout: 30000,
  });
  const rows = trace.split(/\r?\n/).filter(line => line.startsWith('{'));
  assert.equal(rows.length, 1);
  assert.deepEqual(JSON.parse(rows[0]), {case:certificate, protocol, lifecycle}, '网页数据必须与 Lean 的实际计算一致');
}
const diagram = graph();
assert.ok(!diagram.includes('● 当前案例') && graph('当前理解').includes('● 当前案例'));
for (const label of ['已有独立整体验收','反例或证据不足','符合且原题已验收','另做迁移对照'])
  assert.ok(diagram.includes(label), label);
const labels = nodes.map(([name]) => name);
assert.equal(new Set(labels).size, labels.length);
assert.ok(labels.includes('当前理解') && labels.includes('显形观察'));
assert.deepEqual([...graph().matchAll(/data-node="([^"]+)"/g)].map(m => m[1]), labels);
const svgEdges = Array.from(graph().matchAll(/data-edge="([^"]+)" data-from="([^"]+)" data-to="([^"]+)"/g),
  ([, id, from, to]) => ({id, from, to}));
assert.deepEqual(svgEdges, transitions.map(({id, from, to}) => ({id, from, to})));
// The right dashed return wraps both horizontal legs of the solid delivery shortcut.
function rightRoute(id) {
  const m = graph().match(new RegExp('data-edge="' + id + '"[^>]*><title>[^<]*</title><path d="M(\\d+) (\\d+)H(\\d+)V(\\d+)H(\\d+)"'));
  assert.ok(m, 'Right-hand route missing: ' + id);
  const [, startY, outerX, endY] = m.slice(1).map(Number);
  return {outerX, top: Math.min(startY, endY), bottom: Math.max(startY, endY)};
}
const dashed = rightRoute('retestTransfer'), solid = rightRoute('directDelivery');
assert.ok(dashed.outerX > solid.outerX && dashed.top < solid.top && dashed.bottom > solid.bottom,
  'Dashed return must run outside the solid delivery route without crossing it');
assert.deepEqual(inheritance.map(row => row.version), Array.from({length:10}, (_, i) => '1.' + i));
assert.ok(inheritance.every(row => protocol.nodes.some(n => n.id === row.node)));
assert.match(transitions.find(edge => edge.id === 'finishViaComparison')?.requires ?? '', /另有原题验收回执/);
assert.deepEqual(protocol.evidenceDemo.map(row => row.usable), [true, true, false, false, false, true]);
assert.deepEqual(transitions.filter(edge => edge.to === 'reuse').map(edge => edge.from), ['diagnose', 'deliver']);
assert.ok(transitions.filter(edge => edge.to === 'reuse').every(edge => edge.requires.includes('证据账支持')));
assert.match(transitions.find(edge => edge.id === 'directDelivery')?.requires ?? '', /独立整体验收/);
for (const [name, title, story] of walkthrough) {
  assert.ok(labels.includes(name) && title && story);
  assert.ok(graph(name).includes('data-node="' + name + '"'));
  assert.equal([...graph(name).matchAll(/fill="#cce9df"/g)].length, 1);
}
assert.equal(new Set(walkthrough.map(([name]) => name)).size, walkthrough.length);
const page = source('../atlas/v2-0.html');
const script = page.match(/<script type="module">([\s\S]+?)<\/script>/);
assert.ok(script, 'Browser module missing or incomplete');
new Script(script[1].replace(/^\s*import[^;]+;/gm, ''));
const archive = source('../atlas/evolution.html');
const archiveScripts = [...archive.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]);
assert.equal(archiveScripts.length, 2, 'Historical controls must not be truncated');
for (const code of archiveScripts) new Script(code);
const {workflow} = runInNewContext(archiveScripts[0] + '\nglobalThis.dualAtlas');
const count = s => [...s.matchAll(/data-node="/g)].length;
assert.deepEqual(Array.from({length: 10}, (_, index) => count(workflow(index))),
                 [6, 7, 9, 12, 13, 14, 16, 18, 19, 23]);
if (process.argv[2] === '--print') process.stdout.write(graph());
else {
  assert.equal(source('../atlas/v2-0.svg'), graph(), 'The browser and download diagrams disagree');
  assert.equal(source('../creator.svg'), graph(), 'Current public diagram has drifted');
  console.log('PASS AWM: two domains, ' + labels.length + ' nodes, ' + walkthrough.length + ' cases');
}
