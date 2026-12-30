// Re-render the actual site SVG and check linkable case steps.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {Script} from 'node:vm';
import {graph, nodes, walkthrough} from '../atlas/graph.mjs';

const source = path => readFileSync(new URL(path, import.meta.url), 'utf8').replaceAll('\r\n', '\n');
const labels = nodes.map(([name]) => name);
assert.equal(new Set(labels).size, labels.length);
assert.ok(labels.includes('当前理解') && labels.includes('显形观察'));
assert.deepEqual([...graph().matchAll(/data-node="([^"]+)"/g)].map(m => m[1]), labels);
for (const [name, title, story] of walkthrough) {
  assert.ok(labels.includes(name) && title && story);
  assert.ok(graph(name).includes('data-node="' + name + '"'));
  assert.equal([...graph(name).matchAll(/fill="#cce9df"/g)].length, 1);
}
assert.equal(new Set(walkthrough.map(([name]) => name)).size, walkthrough.length);
const page = source('../atlas/v2-0.html');
const script = page.match(/<script type="module">([\s\S]+?)<\/script>/);
assert.ok(script, 'Browser module missing or incomplete');
new Script(script[1].replace(/\bimport\s+\{graph, walkthrough\}\s+from\s+'\.\/graph\.mjs';/, ''));
if (process.argv[2] === '--print') process.stdout.write(graph());
else {
  assert.equal(source('../atlas/v2-0.svg'), graph(), 'The browser and download diagrams disagree');
  assert.equal(source('../creator.svg'), graph(), 'Current public diagram has drifted');
  console.log('PASS AWM: two domains, ' + labels.length + ' nodes, ' + walkthrough.length + ' cases');
}
