# 双域协同 2.0 · 复验与发布

- **官网**：1.0—2.0 共用同一张可切换图谱，旧链接只决定初始版本。1.9 保留原节点与实验，2.0 增加 AWM 节点；纯文本提示词仍各自独立。网页版验收需实际渲染、切换和操作，不能只看 HTTP 状态。
- **源码**：运行 `python -B -m unittest discover -s tests`、`node examples/atlas.mjs` 和 `python -B examples/audit.py`；`cd formal && lake build` 检查形式化。
- **正反例**：局部规则拒绝不相容观察；证据失效后仍允许独立结论；数量相同不能推出可达。
- **跨域试验**：先在目标领域独立验证观测和关系，再比较相同预算下的泛化与代价；不把网页示例或 Lean 通过当成现实推广证据。

[冻结的 1.9 历史](https://github.com/op15066212/dual-domain-agent/tree/8f16637e3d76770d25e23f96531ee2cf024492e3)。
