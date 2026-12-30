// Public, local fixture: one process writes a checkpoint and other processes consume it.
import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import {mkdtempSync, readFileSync, rmSync, writeFileSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';

const directory = mkdtempSync(join(tmpdir(), 'awm-handoff-'));
const file = join(directory, 'checkpoint.json');
const cwd = new URL('../formal/', import.meta.url);
const lean = process.env.AWM_LEAN || 'lake';
const prefix = process.env.AWM_LEAN ? [] : ['env', 'lean'];
const invoke = (command, args = [], input) => execFileSync(lean,
  [...prefix, '--run', 'ExportAWM.lean', command, ...args],
  {cwd, input, encoding: 'utf8', timeout: 30000});
const load = () => readFileSync(file, 'utf8');

try {
  writeFileSync(file, invoke('handoff-save'), {flag: 'wx'});
  const saved = load();
  const ledger = join(directory, 'resume-receipt.json');
  const attempt = (mode, checkpoint = JSON.parse(saved), usedTickets = []) =>
    JSON.parse(invoke('handoff-import', [mode], JSON.stringify({checkpoint, usedTickets}) + '\n'));
  const receipt = attempt('current');
  assert.deepEqual(receipt, {accepted: true, focus: 'observe', remaining: 5, usedTickets: [17]});
  writeFileSync(ledger, JSON.stringify(receipt), {flag: 'wx'});
  for (const [key, bad] of [['commission', 8], ['authority', 5], ['revision', 3], ['remaining', 6]]) {
    const checkpoint = JSON.parse(saved);
    checkpoint.view[key] = bad;
    assert.deepEqual(attempt('current', checkpoint), {accepted: false}, key);
  }
  assert.deepEqual(attempt('withdrawn'), {accepted: false}, 'withdrawal after saving');
  const usedTickets = JSON.parse(readFileSync(ledger, 'utf8')).usedTickets;
  assert.deepEqual(attempt('current', JSON.parse(saved), usedTickets), {accepted: false}, 'same ticket from prior resume receipt');
  assert.deepEqual(attempt('current', {}), {accepted: false}, 'invalid checkpoint shape');
  assert.equal(load(), saved, 'verification must not mutate the source checkpoint');
  console.log('PASS persisted handoff: resumed once in the model; wrong subject/scope/revision/budget, withdrawal, replay and malformed input refused');
} finally {
  // Only the fixture directory created above is removed. Never open real user sessions.
  rmSync(directory, {recursive: true, force: true});
}
