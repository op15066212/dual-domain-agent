// Render the same pure graph script the browser loads. Run only on a trusted checkout.
import assert from 'node:assert/strict';
import {readFileSync, lstatSync, writeFileSync} from 'node:fs';
import {runInNewContext, Script} from 'node:vm';

const root = new URL('../atlas/', import.meta.url);
const text = name => readFileSync(new URL(name, root), 'utf8').replaceAll('\r\n', '\n');
const scripts = [...text('v2-0.html').matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]);
assert.equal(scripts.length, 2, 'The shared HTML must contain both complete scripts');
for (const code of scripts) new Script(code);
const [source] = scripts;
const {workflow, review, assessIdea, replay, relay} = runInNewContext(source + '\nglobalThis.dualAtlas', {}, {timeout: 2000});

// Only the user can remove an obligation. Neither scope nor authority changes facts.
for (const [index, fact] of ['本版旧窗口未验', '本版旧窗口失败', '本版两个窗口均通过', '本版按钮可点，返回位置未验'].entries()) {
  for (const revision of [0, 1, 2]) {
    const [noted, note] = relay(false, index, revision);
    const [observed, step] = relay(true, index, revision);
    assert.equal(noted, fact);
    assert.equal(observed, fact);
    for (const text of [note, step]) {
      assert.ok(text.includes(['原要求仍有效', '建议不等于决定', '本次只交新窗口'][revision]));
    }
    assert.match(note, /仅交接，不执行。/);
    assert.doesNotMatch(step, /仅交接/);
    assert.ok(note.includes(['旧版和复现入口','错行反例','两份本版结果','只验了按钮'][index]));
    assert.equal(step.includes('不把它列作本次欠项'), revision === 2);
    assert.equal(step.includes(['先不改代码','定位并修复','停止改这个问题','两句相邻'][index]), revision !== 2);
  }
}
console.log('PASS handoff: 2 commissions × 4 evidence states × 3 revisions');

// Independent expectations: never follow, follow by position, respect refusal.
const matrix = [[true,false,true], [true,true,false], [true,true,true]];
for (const [rule, expected] of matrix.entries()) {
  for (const scope of [0,1,2,3]) {
    const [rows, title] = replay(rule, scope);
    const seen = [1,2,3,2][scope];
    const verdicts = expected.map((ok, i) => i < seen ? ok : null);
    assert.deepEqual(Array.from(rows, row => row.ok), verdicts);
    assert.equal(title.includes('撤回这条'), verdicts.includes(false));
    assert.equal(title.includes('三例符合'), rule === 2 && scope === 2);
    if (scope === 3 && rule !== 0) assert.equal(title, '前两例仍成立');
  }
}
console.log('PASS RSI: 3 rules × 4 evidence states');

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
assert.match(assessIdea(' ', 'cost', 1, 2)[0], /先写下/);
assert.match(assessIdea('proposal', ' ', 1, 2)[0], /反例/);
for (const choice of [0, 1, 2]) {
  for (const witness of [0, 1, 2, 3]) {
    const [decision, fact] = assessIdea('触觉提示', '设备不支持', choice, witness);
    assert.ok(decision.includes(['尚未选择', '接受', '拒绝'][choice]));
    assert.ok(fact.includes(['尚未实测', '同源', '符合预期', '复测失败'][witness]));
    assert.equal(fact.includes('可按这次取舍交付'), choice === 1 && witness === 2);
  }
}
console.log('PASS proposal: 12 combinations, blank proposal and missing trade-off');
const labels = svg => Array.from(svg.matchAll(/data-node="([^"]+)"/g), m => m[1]);
const prior = labels(text('v1-8.svg'));
const svg = workflow(9) + '\n';
const names = labels(svg);
assert.equal(prior.length, 19);
assert.deepEqual(names.filter(name => prior.includes(name)), prior);
assert.deepEqual(names.filter(name => !prior.includes(name)),
                 ['照做反例', '愿望发现', '代决反例', '同题检验']);
assert.equal(new Set(names).size, 23);
assert.equal(text('v1-9.svg'), svg, '1.9 仍应渲染原有节点图');
const awm = workflow(10) + '\n';
assert.deepEqual(labels(awm), ['委托与验收','观察','建模','区分试验','经验复验','模型内证明','定位偏差','原题交付','修正','迁移复验','边界记录']);
assert.match(workflow(10, '修正'), /data-node="修正"[^<]*<rect[^>]+fill="#d1eee5"/);
if(process.argv[2]==='--print-awm') process.stdout.write(awm);
else {
  assert.equal(process.argv.length, 2);
  assert.equal(text('v2-0.svg'), awm);
  console.log('PASS atlas 1.8 → 1.9 → 2.0: 19, 23 and 11 graph nodes');
}
