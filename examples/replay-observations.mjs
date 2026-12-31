// Offline replay. The solver must never receive this file or observations.json.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {experiment, jobs, transfer} from './observer.mjs'

const runs = JSON.parse(readFileSync(new URL('./observations.json', import.meta.url)))
assert.deepEqual(runs.map(x=>x.job), [...jobs,...transfer.map((_,i)=>'domain'+i)])
for (const {job,trace,results,stop} of runs) {
  assert.equal(stop,'stop')
  if (!jobs.includes(job)) {
    const answer = ['1000','1110','0010','1000'][Number(job.at(-1))]
    assert.deepEqual(trace,[answer])
    continue
  }
  const trial=experiment(job)
  const observed=new Set()
  for (const [commands,expected] of trace) {
    // Verify forecasts from public candidates, independently of the private ball.
    const forecast=[]
    for (const item of commands.split(',')) {
      const [id,op,bits]=item.split('/')
      const positions=['BC','XY','BC','PR','XY','PR','BC','YZ'][id]
      if(bits!==undefined){
        assert.equal(bits,[...positions].map(x=>Number(op.includes(x))).join(''))
        if(bits[0]!==bits[1]) forecast.push(id)
      } else if (+id<6 && op!=='unknown') {
        assert(observed.has(id),'decision without a previous separating response')
      }
    }
    const actual=trial.call(commands)
    assert.deepEqual(actual,expected)
    assert(actual.every(x=>x===0||x===1||x==='recorded'))
    for(const id of forecast) observed.add(id)
  }
  assert.deepEqual(trial.report(),results)
  const correct=results.filter(([a,b])=>a===b).length
  const unknown=results.filter(([a])=>a==='unknown').length
  assert.equal(correct+unknown,8)
  assert.equal(unknown,job.startsWith('closed')||job==='open-menu'?6:0)
  assert(results.slice(6).every(([a,b,c])=>a===b && c===0))
  console.log(job,{correct,unknown,cost:results.reduce((n,r)=>n+r[2],0)})
}
const demo=experiment('open-construct')
assert.deepEqual(demo.call('0/B,0/BB/10,0/ABC/11,0/B/10'),['invalid','invalid',1,'budget'])
assert.deepEqual(experiment('closed-construct').call('0/B/10'),['unavailable'])
assert.deepEqual(experiment('open-menu').call('0/B/10'),['unavailable'])
// A wrong prediction is not corrected by the instrument.
assert.deepEqual(experiment('open-construct').call('0/B/01'),[1])
