// Render the same pure graph script the browser loads. Run only on a trusted checkout.
import assert from 'node:assert/strict';
import {readFileSync, lstatSync, writeFileSync} from 'node:fs';
import {runInNewContext} from 'node:vm';

const root = new URL('../atlas/', import.meta.url);
const text = name => readFileSync(new URL(name, root), 'utf8').replaceAll('\r\n', '\n');
const source = text('v1-9.html').split('<script>')[1].split('</script>')[0];
const {workflow, review} = runInNewContext(source + '\nglobalThis.dualAtlas', {}, {timeout: 2000});

// An incomplete checklist and permission to publish are not test results.
const satisfied = '用户要求已满足';
const outcomes = [
  ['unknown', '旧窗口仍然缺证'],
  ['pass', satisfied],
  ['fail', '旧窗口实测失败'],
  ['stale', '只有旧版通过记录，本版旧窗口未验证'],
];
let cases = 0;
for (const [evidence, both] of outcomes) {
  for (const need of [0, 1]) for (const plan of [0, 1]) for (const permission of [0, 1]) {
    const v = review(need, plan, evidence, permission);
    const expected = need ? both : satisfied;
    assert.equal(v.actual, expected);
    assert.equal(v.report === '全部通过', !plan || evidence === 'pass');
    assert.equal(v.verdict === '范围一致', need === plan);
    assert.equal(v.action.startsWith('验收和许可都具备'), !!permission && expected === satisfied);
    cases++;
  }
}
console.log('PASS review: %d combinations of scope, checklist, evidence and permission', cases);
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
