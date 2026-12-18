# 1.5 新增方法中文导读

> 本文按方法引入时的节点编号查阅。当前操作以[项目首页](../README.md)和[读图指南](../guide.md)为准；下文保留来源、适用条件与原编号。

[架构](../README.md) · [前十七组文献](README.zh-CN.md) · [65 个节点复核](../review.md)

下列来源提供局部方法。每项第二段说明本项目怎样使用及何时不应使用。文章可在线访问不等于授权公开转载或翻译。除 S26 与 S27 标明的范围，其余只给中文摘要。S23、S25 的 arXiv 页面标注了[非独占分发许可](https://arxiv.org/licenses/nonexclusive-distrib/1.0/)，没有据此转载全文。所有译名和译文均为机器辅助，非官方审定。

## S18

**未构想的替代方案**。P. Kyle Stanford，2006，[Exceeding Our Grasp](https://academic.oup.com/book/9366)。另见[理论的不充分决定性](https://plato.stanford.edu/entries/scientific-underdetermination/)。科学史上，后来才提出的理论，可能同样能解释先前的证据。

B11、D14 只在候选集合内比较。若声称全局最优，需另证候选覆盖范围或上界。未知替代方案的可能性本身不构成反证。

## S19

**概念空间的探索与变革**。Margaret Boden，[《创造性心智》提要](https://www.cambridge.org/core/journals/behavioral-and-brain-sciences/article/abs/precis-of-the-creative-mind-myths-and-mechanisms/561CD37A4005A4EF6BF37E662ACF1192)。组合旧材料、探索既有生成规则、改变规则本身，是不同的创造路径。

B11 先问现有表示不能生成什么。若将“自然”固定为停顿次数，改变音色与重音可以开辟新候选。换表示不改变授权。

## S20

**反驳结论与削弱推断**。John Pollock 对两类反对理由的区分，参见 Robert Koons [Defeasible Reasoning](https://plato.stanford.edu/entries/reasoning-defeasible/) 对 Pollock 的讨论。

C15、D21 保留真实观察。照明偏红会削弱由外观推断固有颜色的理由，却没有直接证明物体是白色。若还有合格仪器的独立读数，要单独复查它。

## S21

**严厉检验**。Deborah Mayo，2018，[Statistical Inference as Severe Testing](https://www.cambridge.org/tg/universitypress/subjects/statistics-probability/statistical-theory-and-methods/statistical-inference-severe-testing-how-get-beyond-statistics-wars?format=HB&isbn=9781107054134)。通过检验能提供多少支持，取决于相关错误是否有机会暴露。

B12、D05 各放一个会失败和不该失败的样本。两个样本只能检查这两个例子，不能代替统计功效估计或完整的严厉度计算。

## S22

**基于假设的真值维护**。Johan de Kleer，1986，[An Assumption-Based TMS](https://doi.org/10.1016/0004-3702(86)90080-9)。为结论记录能支持它的假设集合，排除已知不相容的组合。

C15、D21 分环境保留结论，不把互斥假设的优点拼起来。只在环境差异改变判断时拆分。Lean 文件把每组条件是否满足作为输入，没有实现环境枚举和最小化算法。

## S23

**保障论证**。Robin Bloomfield、John Rushby，[Assurance 2.0: A Manifesto](https://arxiv.org/abs/2004.10474)。论证要把局部主张与总主张之间的理由写出来，并审查可能推翻它的证据。

D20 若每段都能播放却拼接失真，分段测试不足以验收成品。已有充分组合证明时可以复用，不必一律重复测试。

## S24

**观察的理论负载**。有关 Hanson、Kuhn 等人的讨论见[Theory and Observation in Science](https://plato.stanford.edu/entries/science-theory-observation/)。概念、仪器与测量方法影响哪些现象能作为证据出现。

B12 查观察遗漏。若滑块位置相同，正文可能移动也可能静止。换观察通道前，先说明新增信号会怎样区分二者。

## S25

**元推理与计算价值**。Nicholas Hay 等，[Selecting Computations: Theory and Applications](https://arxiv.org/abs/1207.5879)。计算本身有代价。把下一次观察带来的决策改善与开销一起考虑。

C02、D14 允许难以事前估价的低成本试作。预算用尽只能说明停止的条件，无法证明问题无解。

## S26

**实际依赖与声明依赖**。Bazel 项目，[固定版本原文](https://raw.githubusercontent.com/bazelbuild/bazel/7ac4b81ec29db18d39043a4f8c76410bafae5bb5/site/en/concepts/dependencies.md)、[上游许可](https://raw.githubusercontent.com/bazelbuild/bazel/7ac4b81ec29db18d39043a4f8c76410bafae5bb5/LICENSE)、[本地英文源文件](bazel/dependencies.md.txt)、[中文译读](bazel/dependencies.zh-CN.md)、[随附许可](bazel/LICENSE.txt)。英文正文以纯文本存放，原文网页模板不在仓库里执行。

C16 既从上游追踪已知影响，又从下游追问实际读取。Lean 的覆盖定理只说明已知覆盖能推出影响范围覆盖。它不会证明记录完整。

## S27

**产品集成**。NASA Systems Engineering Handbook，[第 5.2 节](https://www.nasa.gov/reference/5-2-product-integration/)。仅选用 NASA 官方手册的 5.2.1.2.3 和 5.2.1.2.4 两小节正文，所选段落未标第三方权利。按[美国政府作品规则](https://www.law.cornell.edu/uscode/text/17/105)及 [NASA 使用指南](https://www.nasa.gov/nasa-brand-center/images-and-media/)注明来源。未收录图标、图片或第三方素材。无 NASA 背书。

[英文原段与中译](nasa.md)。D20 关注独立部件的接口和集成环境，不能凭收到部件就假定组合已通过。

## S28

**因果干预**。Judea Pearl，1995，[Causal Diagrams for Empirical Research](https://doi.org/10.1093/biomet/82.4.669)。观察到共同变化与主动改变输入再比较后果需要不同的假设。

B12、C16 在可控副本里替换公共输入，检查结论是否同步变化。仍有混杂或替换同时改变了其他条件时，只报告敏感性，不能宣称完成因果识别。

## S29

**蜕变测试**。T. Y. Chen 等，[Metamorphic Testing: A Review of Challenges and Opportunities](https://doi.org/10.1145/3143561)。完整答案未知时，检查相关输入与输出之间应当保持的关系。

B12、D05 将同一要求换序后，明确授权边界应不变。若重排改变了否定范围，测试的等价前提已失效。关系本身也要接受反例。
