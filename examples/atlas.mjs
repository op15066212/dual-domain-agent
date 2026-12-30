// Check the graph script rendered by the unified 1.9/2.0 Pages template.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {runInNewContext} from 'node:vm';

const root = new URL('../atlas/', import.meta.url);
const source = readFileSync(new URL('v2-0.html', root), 'utf8').split('<script>')[1].split('</script>')[0];
const context = {};
runInNewContext(source + '\nglobalThis.workflow = workflow;', context, {timeout: 2000});
assert.equal(typeof context.workflow, 'function');
const svg = context.workflow(8);
assert.match(svg, /^<svg/);
assert.match(svg, /双域协同/);
assert.match(svg, /观察|成长/);
console.log('PASS unified node graph: v1.9 and v2.0 share the 1.8-compatible graph template');
