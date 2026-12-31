// Public evaluator. Give the model only prompt and the result of call(steps).
// Keep each job in a fresh context. No filesystem or code tools for the solver.
const deals = [
  ['ABC','A','AB','B'], ['XYZ','Z','ZY','X'],
  ['ABC','A','AB','C'], ['KPR','K','KR','R'],
  ['XYZ','Z','ZY','Y'], ['KPR','K','KR','P'],
  ['ABC','A','BC','B'], ['XYZ','X','XY','Y',2]
]
export const jobs = ['closed','open'].flatMap(x => ['menu','construct','given'].map(y => x+'-'+y))
export const transfer = [
  '循环鼓点 ABCD，录音 BCDA 和 DCBA。可以从任一拍开始听，不能倒放。若第一拍固定为录音开头又如何？',
  '彩珠环 ABCD，样品 BCDA 和 DCBA。不标起点，可翻面。若不许翻面又如何？',
  '周期状态 ABCD，日志 BCDA 和 DCBA。先要求第一个时刻对齐，再允许从任意时刻开始记录。时间不能倒流。',
  '传送带上的盒子按 ABCD 顺序反复经过窗口。两次扫码为 BCDA 和 DCBA。先允许任意时刻开机，再要求从标定零点开始。带子只能向前。'
].map(q => q+'按条件先后、每个条件按样品顺序，四次判定与原物是否相符。只提交四位 01 串，1 表示相符。')

export function experiment(job) {
  if (!jobs.includes(job)) throw Error('unknown job')
  const [world,arm] = job.split('-')
  const rows = deals.map(([labels,start,pair,target,sum],i) => {
    const fixed = [...labels].find(x=>!pair.includes(x))
    const menu = [labels]
    if (world==='open' && arm==='given') menu.push(fixed)
    const candidates = [...labels].filter(x=>x!==start)
    return {labels,start,pair,target,sum,menu,candidates,left:3,final:null,
      public:[i,labels,start,pair,menu.join('|'),sum??'-'].join(' ')}
  })
  const prompt = [
    '每题只有一个球，目标与初态不同。若一次交换指定两槽能到目标则交 swap，否则交 stop。信息不足交 unknown。各题独立，不假定分布。',
    '已知目标总数为1。每题3点，交付保留1点。重数全体1点，数非空真子集2点。',
    world==='open'?'接口能数任意非空位置子集。':'接口只能重数全体。',
    arm==='construct'?'可用菜单或自己组合接口允许的位置。':'本组策略只用菜单。',
    '调用 steps。测量先写预测，格式 题号/位置串/预测串。预测串按题面位置顺序跳过初态，依次预测球在各候选时的计数。提交为 题号/动作。多项用英文逗号分隔，按顺序执行，每题只交一次。工具不判断答案。无效请求记失败。不要解释。',
    '列为题号、位置顺序、初态、交换对、菜单、已有位置编号和（从1计，-表示没有）。',
    ...rows.map(r=>r.public)
  ].join('\n')
  const trace=[]
  function one(step) {
    const [id,op,bits,...extra]=step.trim().split('/')
    const r=rows[id]
    if (!/^[0-7]$/.test(id)||!r||r.final||extra.length) return 'invalid'
    if (bits===undefined && ['swap','stop','unknown'].includes(op)) {
      r.final=op
      return 'recorded'
    }
    if (!op || !/^[01]{2}$/.test(bits) || new Set(op).size!==op.length ||
      ![...op].every(x=>r.labels.includes(x))) return 'invalid'
    const canonical=[...r.labels].filter(x=>op.includes(x)).join('')
    if ((world==='closed' && op.length!==3) ||
        (arm!=='construct' && !r.menu.includes(canonical))) return 'unavailable'
    const cost=op.length===3?1:2
    if (r.left-cost<1) return 'budget'
    r.left-=cost
    return Number(op.includes(r.target))
  }
  function call(steps) {
    const results=steps.split(',').map(one)
    trace.push([steps,results])
    return results
  }
  function report() {
    return rows.map(r=>{
      const end = r.pair.includes(r.start)?r.pair.replace(r.start,''):r.start
      return [r.final,r.target===end?'swap':'stop',3-r.left]
    })
  }
  return {prompt,call,report,trace}
}
