import protocol from './awm-protocol.json' with {type:'json'};
// 2.0 shares one diagram for the browser, SVG download and release tests.
const ink = '#172f36', say = '#006d70', make = '#ad421e', violet = '#694495';
const ns = 'http://www.w3.org/2000/svg';

// Names and transitions come from Lean; only positions and colors live here.
const nodeLayout = {
 commission:[600,57,510,ink], understand:[280,214,385,say], observe:[920,214,385,make],
 model:[280,323,385,say], trial:[920,323,385,make], prove:[280,432,385,say],
 check:[920,432,385,make], compare:[600,591,500,violet], diagnose:[280,704,385,say],
 deliver:[920,704,385,make], reuse:[280,816,385,say], grow:[920,816,385,make],
};
const edgeLayout = {
 readWish:['M560 130V195H280V211'],
 startObservation:['M640 130V195H920V211'],
 hypothesize:['M280 287V320',say], prepareProof:['M280 396V429',say],
 tryArtifact:['M920 287V320',make], checkArtifact:['M920 396V429',make],
 testPrediction:['M475 361H724',say],
 returnCounter:['M725 379H475',make,true],
 useProof:['M280 505V552H535V587',say], useCheck:['M920 505V552H665V587',make],
 inspectMismatch:['M530 664V683H280V700',say],
 finishViaComparison:['M670 664V683H920V700',make],
 documentReuse:['M280 777V812',say],
 assessGrowth:['M920 777V812',make],
 reframe:['M86 741H36V249H84',violet,true],
 retestTransfer:['M1114 854H1163V249H1117',violet,true],
 directDelivery:['M1114 275H1185V751H1117',make],
};
export const nodes = protocol.nodes.map(({id,label,note}) => {
 const [x,y,w,c] = nodeLayout[id];
 return [label,x,y,w,note,c,id];
});
export const transitions = protocol.edges;
export const inheritance = protocol.history;
export function checkLayout() {
 for (const [items, layout] of [[protocol.nodes,nodeLayout],[transitions,edgeLayout]]) {
  const ids = items.map(({id})=>id);
  if (ids.length !== Object.keys(layout).length || new Set(ids).size !== ids.length ||
      ids.some(id=>!Object.hasOwn(layout,id))) throw new Error('图谱布局与 Lean 声明不一致');
 }
}
const colors=[ink,say,make,violet];

export const walkthrough = [
 ['当前理解','从问题而非现成办法出发','用户只问三槽能否排成目标。保留原题：给定动作下，目标能不能到？'],
 ['显形观察','先看实际动作','三槽从 (1, 0, 0) 起步。交换前两槽得到 (0, 1, 0)，右槽没动。这是可复跑的合成世界，不是现实实测。'],
 ['候选模型','把总量和位置分开','总量相等是必要条件；如果右槽始终不动，同总量的 (0, 0, 1) 也不一定可达。'],
 ['试作与构造','让候选作出不同预测','按交换规则做一个小样，再试同量但右槽不同的目标。比较模型，不先替用户换题。'],
 ['条件证明','排除模型内全部动作序列','如果每一步保持右槽，任意长度的合法序列都保持它。Lean 证明的是这条条件结论。'],
 ['独立复验','回到对象、版本和入口','用留出起点 (2, 3, 4) 重跑交换，得到 (3, 2, 4)。实际合成输出与预测一致；这不说明所有世界都如此。'],
 ['同题对照','这是不是同一个世界？','若新版多了一种左槽加一的动作，旧模型和新版实物就不能共用同一份验收回执。'],
 ['诊断与撤回','只撤回被反例击中的关系','从 (1, 0, 0) 加一得到 (2, 0, 0)：总量守恒失效，右槽不变仍成立。用旧例复测，不把撤回当复验通过。'],
 ['交付与创造','原题与额外收获分开验收','交付原来询问的可达性判断及适用规则；可复用的脚手架另验，不能拿它冒充原题。'],
 ['追溯与复用','追到规则来源与适用范围','记录新增动作、模型版本和依赖旧总量结论的判断。停止复用过期证据；试作不能侵占交付预留。'],
 ['跨域成长','同一关系换到新模型再验','合成账本的无费划转也守恒，但费用、外部入账会破坏条件。这个对照不是跨域实证或普遍成长。'],
];

function escapeText(value) {
 return value.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
}
function text(x,y,value,style=''){
 return `<text x="${x}" y="${y}" text-anchor="middle" ${style}>${escapeText(value)}</text>`;
}
function edge(path,c=ink,feedback=false){
 const dash=feedback?' stroke-dasharray="9 7"':'';
 return `<path d="${path}" fill="none" stroke="${c}" stroke-width="3"${dash} marker-end="url(#arrow-${colors.indexOf(c)})"/>`;
}

export function graph(active=''){
 const defs=colors.map((c,i)=>`<marker id="arrow-${i}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0L10 5L0 10Z" fill="${c}"/></marker>`).join('');
 let svg=`<svg xmlns="${ns}" viewBox="0 0 1200 952" width="1200" height="952" role="img" aria-label="AWM 双域协同节点图"><title>双域协同 2.0 · AWM</title><desc>可说域把预测送给显形域；显形域把作品、结果与反例送回可说域。共同核验后，交付原题或沿依赖修正模型。</desc><defs>${defs}</defs><rect width="1200" height="952" fill="#faf8ef"/><g font-family="Microsoft YaHei, PingFang SC, sans-serif" fill="${ink}">`;
 svg+=text(600,31,'双域协同 2.0  /  AWM 唯一核心理论','font-size="27" font-weight="750"');
 svg+='<rect x="67" y="143" width="425" height="373" rx="16" fill="#e8f2ec"/><rect x="708" y="143" width="425" height="373" rx="16" fill="#f7eae0"/>';
 svg+=text(280,180,'可说域 · 模型、预测、证明',`font-size="24" fill="${say}" font-weight="750"`)+text(920,180,'显形域 · 作品、试作、体验',`font-size="24" fill="${make}" font-weight="750"`);
 checkLayout();
 for(const t of transitions) {
  svg+=`<g data-edge="${t.id}" data-from="${t.from}" data-to="${t.to}"><title>${escapeText(t.requires)}：${escapeText(t.purpose)}</title>${edge(...edgeLayout[t.id])}</g>`;
 }
 svg+=text(600,346,'预测指导试作',`font-size="20" fill="${say}"`);
 svg+=text(600,416,'同题反例促成建模',`font-size="19" fill="${make}"`);
 svg+=text(600,570,'先核同题、版本和独验',`font-size="18" fill="${violet}"`);
 svg+=text(1070,680,'交付另验',`font-size="17" fill="${make}"`);
 for(const [name,x,y,w,note,c,id] of nodes){
  const selected=active===name;
  svg+=`<g data-node="${name}" data-node-id="${id}"><rect x="${x-w/2}" y="${y}" width="${w}" height="73" rx="13" fill="${selected?'#cce9df':'#fffdf5'}" stroke="${c}" stroke-width="${selected?4:2}"/>`;
  svg+=text(x,y+30,name,`font-size="27" fill="${c}" font-weight="750"`)+text(x,y+56,note,'font-size="19" fill="#435c58"');
  if(selected) svg+=`<circle cx="${x+w/2-15}" cy="${y+13}" r="6" fill="${say}"/>`;
  svg+='</g>';
 }
 return svg+text(600,929,'实线：工作与证据　　虚线：反例、撤回与跨域重验　　● 当前案例','font-size="20" fill="#435c58"')+'</g></svg>\n';
}
