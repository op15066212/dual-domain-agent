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
 retestTransfer:['M1114 854H1190V249H1117',violet,true],
 directDelivery:['M1114 275H1173V751H1117',make],
 reuseDelivered:['M727 750H600V852H475',say],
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

export {walkthrough} from './case-walkthrough.mjs';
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
 let svg=`<svg xmlns="${ns}" viewBox="0 0 1200 952" width="1200" height="952" role="img" aria-label="AWM 双域协同节点图"><title>双域协同 2.0 · AWM</title><desc>可说域把预测送给显形域；显形域把作品、结果与反例送回可说域。按授权选择路径。独立验收后可交付。出现反例，沿依赖修正。成长另验。</desc><defs>${defs}</defs><rect width="1200" height="952" fill="#faf8ef"/><g font-family="Microsoft YaHei, PingFang SC, sans-serif" fill="${ink}">`;
 svg+=text(600,31,'双域协同 2.0 · 从委托到核验','font-size="27" font-weight="750"');
 svg+='<rect x="67" y="143" width="425" height="373" rx="16" fill="#e8f2ec"/><rect x="708" y="143" width="425" height="373" rx="16" fill="#f7eae0"/>';
 svg+=text(280,180,'可说域 · 模型、预测、证明',`font-size="24" fill="${say}" font-weight="750"`)+text(920,180,'显形域 · 作品、试作、体验',`font-size="24" fill="${make}" font-weight="750"`);
 checkLayout();
 for(const t of transitions) {
  svg+=`<g data-edge="${t.id}" data-from="${t.from}" data-to="${t.to}"><title>${escapeText(t.requires)}：${escapeText(t.purpose)}</title>${edge(...edgeLayout[t.id])}</g>`;
 }
 svg+=text(600,346,'预测指导试作',`font-size="20" fill="${say}"`);
 svg+=text(600,416,'同题反例促成建模',`font-size="19" fill="${make}"`);
 svg+=text(600,544,'核对对象、版本与独立证据',`font-size="18" fill="${violet}"`);
 svg+=text(1017,610,'已有独立整体验收',`font-size="17" fill="${make}"`);
 svg+=text(249,660,'反例或证据不足',`font-size="18" fill="${say}"`);
 svg+=text(988,660,'符合且原题已验收',`font-size="18" fill="${make}"`);
 svg+=text(1038,801,'另做迁移对照',`font-size="17" fill="${make}"`);
 svg+=text(164,801,'核版本与依赖',`font-size="17" fill="${say}"`);
 for(const [name,x,y,w,note,c,id] of nodes){
  const selected=active===name;
  svg+=`<g data-node="${name}" data-node-id="${id}"><rect x="${x-w/2}" y="${y}" width="${w}" height="73" rx="13" fill="${selected?'#cce9df':'#fffdf5'}" stroke="${c}" stroke-width="${selected?4:2}"/>`;
  svg+=text(x,y+30,name,`font-size="27" fill="${c}" font-weight="750"`)+text(x,y+56,note,'font-size="19" fill="#435c58"');
  if(selected) svg+=`<circle cx="${x+w/2-15}" cy="${y+13}" r="6" fill="${say}"/>`;
  svg+='</g>';
 }
 const legend='实线表示工作与证据　虚线表示反例、修订或重验'+(active?'　● 当前案例':'');
 return svg+text(600,915,legend,'font-size="18" fill="#435c58"')+text(600,940,'AWM · Pan et al. (2026) · arXiv:2610.40503v2　｜　双域协同 2.0 项目流程图','font-size="16" fill="#435c58"')+'</g></svg>\n';
}
