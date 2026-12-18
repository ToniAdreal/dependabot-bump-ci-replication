# ASE 线实验合同 v2 修正案（测量通道变更，结局查看前）

- 修正时间：2026-12-18（UTC 约 17:35 后，采集启动前；主分析未运行，未按跃升类型查看任何 CI 失败率）
- 原合同：`EXPERIMENT_CONTRACT.md`（冻结 2026-12-18T17:12:16Z，md5 f32e1d844619c95759651c03895feffa），保留不动。
- 变更范围：仅 §5 第 1 步采集通道与 §4 CI 失败的取数方式；假设、门槛、仓表、窗口、纳入排除、判定规则、留出划分全部不变。

## 变更理由（实测）

- 原方案：REST 逐 PR 拉详情 + check-runs + status，约 6,900 次调用。本机网络实测单次调用 19–48 秒（curl 19.5s、gh search 48.4s，2026-12-18 实测），6 线程并行仍需约 12 小时且超每小时 5,000 次核心限额，不可行。
- 新方案：GraphQL `search` 单次返回 100 条 PR 及其 head commit 的 `statusCheckRollup`（含全部 check 上下文结论），全框约 30 次调用。冻结框内最大仓 webpack 676 条 < GraphQL search 1000 条上限，单检索分页可全量枚举。

## 新测量定义（与 v1 等价映射，冻结）

- CI 可观测：`statusCheckRollup` 非空且 contexts 总数 ≥1（对应 v1「至少一条已完成 check-run 或 status context」；rollup 上下文均为已报告的检查结论，未完成检查以 PENDING 状态出现时按不可观测处理并记录）。
- CI 失败：任一 context 为 CheckRun 且 conclusion ∈ {FAILURE, TIMED_OUT, ACTION_REQUIRED, STARTUP_FAILURE}，或 StatusContext state ∈ {FAILURE, ERROR}。对应 v1 失败集 {failure, timed_out, action_required, startup_failure} ∪ status failure。rollup 已按上下文取最新结论，对应 v1「按 name 取最新已完成运行」规则。
- contexts 截断：单 PR contexts 超 100 时记录 `contexts_truncated=true` 与总数；主分析前对截断 PR 逐条补查 REST check-runs 全量（预期极少数），补查记录落盘。
- 其余变量（跃升解析、结局、耗时、协变量）定义与 v1 完全一致，字段名在冻结 CSV 中保持不变。

## 等价性验证（主分析前必过）

- 样本：种子 20261218 从已采集 GraphQL 数据中随机抽 20 条 CI 可观测 PR（跨仓），逐条用 REST check-runs + status 按 v1 定义复算失败标签。
- 通过标准：20 条中 GraphQL 标签与 REST 标签一致 ≥19 条（≥95%），且不一致条目有可解释原因（如重跑时序、rollup 更新延迟）。未通过则停用 GraphQL 标签、改回 REST 全量采集（接受时长成本），并在本文件续记。
- 验证脚本：`scripts/validate_equivalence.py`，结果落盘 `data/equivalence_check.json`。

## 数据文件变更

- 主采集：`scripts/collect_graphql.py` → `data/prs_graphql.jsonl` + `data/collect_graphql_log.json`。v1 的 `prs_raw.jsonl`（1 条试采）与 `checks_raw.jsonl`（0 条）作废保留、不入分析。
- 分析脚本 `scripts/analyze.py` 改读 `prs_graphql.jsonl`（contexts 映射为 v1 同名字段后走同一判定逻辑），其余统计与门槛代码不变。
- 冻结 CSV 仍为 `data/frozen_prs.csv` + SHA-256，华硕机离线复跑流程不变。
