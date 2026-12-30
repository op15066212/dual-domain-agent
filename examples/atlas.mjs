// Re-render the actual site SVG and check linkable case steps.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {execFileSync} from 'node:child_process';
import {Script, runInNewContext} from 'node:vm';
import {graph, nodes, walkthrough, transitions, inheritance} from '../atlas/graph.mjs';

const source = path => readFileSync(new URL(path, import.meta.url), 'utf8').replaceAll('\r\n', '\n');
const certificate = JSON.parse(source('../atlas/awm-certificate.json'));
const protocol = JSON.parse(source('../atlas/awm-protocol.json'));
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
  assert.deepEqual(JSON.parse(rows[0]), {case:certificate, protocol}, '网页数据必须与 Lean 的实际计算一致');
}
const labels = nodes.map(([name]) => name);
assert.equal(new Set(labels).size, labels.length);
assert.ok(labels.includes('当前理解') && labels.includes('显形观察'));
assert.deepEqual([...graph().matchAll(/data-node="([^"]+)"/g)].map(m => m[1]), labels);
const svgEdges = Array.from(graph().matchAll(/data-edge="([^"]+)" data-from="([^"]+)" data-to="([^"]+)"/g),
  ([, id, from, to]) => ({id, from, to}));
assert.deepEqual(svgEdges, transitions.map(({id, from, to}) => ({id, from, to})));
assert.deepEqual(inheritance.map(row => row.version), Array.from({length:10}, (_, i) => '1.' + i));
assert.ok(inheritance.every(row => protocol.nodes.some(n => n.id === row.node)));
assert.match(transitions.find(edge => edge.id === 'finishViaComparison')?.requires ?? '', /另有原题验收回执/);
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
