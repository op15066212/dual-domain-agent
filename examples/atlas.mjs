// Render the same pure graph script the browser loads. Run only on a trusted checkout.
import assert from 'node:assert/strict';
import {readFileSync, lstatSync, writeFileSync} from 'node:fs';
import {runInNewContext} from 'node:vm';

const root = new URL('../atlas/', import.meta.url);
const text = name => readFileSync(new URL(name, root), 'utf8').replaceAll('\r\n', '\n');
const source = text('v1-9.html').split('<script>')[1].split('</script>')[0];
const {workflow} = runInNewContext(source + '\nglobalThis.dualAtlas', {}, {timeout: 2000});
const labels = svg => Array.from(svg.matchAll(/data-node="([^"]+)"/g), m => m[1]);
const prior = labels(text('v1-8.svg'));
const svg = workflow(9) + '\n';
const names = labels(svg);
assert.equal(prior.length, 19);
assert.deepEqual(names.filter(name => prior.includes(name)), prior);
assert.deepEqual(names.filter(name => !prior.includes(name)),
                 ['照做反例', '愿望发现', '代决反例', '同题检验']);
assert.equal(new Set(names).size, 23);
const target = new URL('v1-9.svg', root);
if (process.argv[2] === '--write') {
  const stat = lstatSync(target);
  assert.ok(stat.isFile() && stat.nlink === 1, 'Not an independent SVG file');
  writeFileSync(target, svg);
} else {
  assert.equal(process.argv.length, 2);
  assert.ok(text('v1-9.svg') === svg, 'Run node examples/atlas.mjs --write');
}
console.log('PASS atlas 1.8 → 1.9: 19 retained + 4 new nodes');
