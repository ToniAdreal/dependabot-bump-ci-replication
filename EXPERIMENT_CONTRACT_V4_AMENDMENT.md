# ASE 线实验合同 v4 修正案（截断 contexts 的标签补全规则）

- 修正时间：2026-12-18（主分析未运行；未计算跃升分层失败率）
- 前置：v1 合同、v2 通道修正、v3 主分析窗修正。本修正案只改 contexts 截断（>100）PR 的 CI 标签补全方式。

## 背景与实测

- 主分析窗 822 条 PR 中 78 条 contexts 截断（GraphQL 单次返回上限 100；截断者 contexts 总数最高 1,410，多为 actions/setup-python、setup-node 的大矩阵 CI）。
- v3 §5 原定逐条 REST 全量补查。实测 REST 补查受网络速率限制极慢（15/78 耗时约 15 分钟），且已完成 15 条补查全部与 rollup 状态一致（rollup FAILURE → REST 失败 15/15）。
- 关键事实：`statusCheckRollup.state` 由平台对全部 contexts 聚合（非仅前 100 条）。截断者中 rollup FAILURE 53 条、SUCCESS 25 条、无 PENDING；前 100 条推导标签与 rollup 状态不一致者仅 2 条（均为 rollup FAILURE、前 100 条未见失败，即失败位于 100 条之后），REST 补查确认该 2 条确为失败。

## 补全规则（冻结）

- CI 失败判定（全样本统一）：`rollup_state == FAILURE` 或任一已完成 context 属于失败集（CheckRun conclusion ∈ {FAILURE, TIMED_OUT, ACTION_REQUIRED, STARTUP_FAILURE}，或 StatusContext state ∈ {FAILURE, ERROR}）。
- CI 可观测：至少一条已完成 context（截断者恒满足：截断意味着 contexts ≥100 且 rollup 为 SUCCESS/FAILURE）。
- REST 补查标签（`data/contexts_rest_full.jsonl`，含已完成 15 条 FAILURE 截断者 + 5 条 SUCCESS 截断者抽查）优先于上述规则；抽查须与 rollup 规则一致，否则停用本规则、恢复逐条补查。
- PENDING rollup（主分析窗 14 条，均非截断）：按已完成 contexts 判定，rollup 状态不作失败依据（PENDING 仅表示尚有检查未完成；采集时距创建至少 18 天，未完成者多为已取消/陈旧检查，效度威胁中记录）。

## 等价性验证关系

- v2 等价性验证（20 条随机样本，GraphQL 标签 vs REST 标签 ≥19/20）照常执行，样本取自主分析窗；本规则下 GraphQL 标签即上述统一规则标签。
