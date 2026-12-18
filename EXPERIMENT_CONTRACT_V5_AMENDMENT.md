# ASE 线实验合同 v5 修正案（标题解析器系统性修正，合同审计条款触发）

- 修正时间：2026-12-18（首轮分析运行后、审计环节触发；修正依据为标题句法审计，不依据结局）
- 触发条款：v1 合同 §5 第 5 项「解析错误若系统性（如某生态标题模式漏检）须修正解析器并全量重跑、记录变更」。
- 透明度声明：修正前已运行一次分析并看到汇总结果（primary 集 major 33 条、RR 1.62、判定 INCONCLUSIVE）。该结果建立在漏检 43% 标题的解析器上，不具效度，仅作审计触发证据保留于 `PHASE1_REPORT.md` 对照表，不作结论。修正后全量重跑，判定门槛、窗口、框、变量定义不变；修正规则仅由标题句法决定（见下），对全部 PR 统一适用。

## 审计发现（主分析窗 822 条）

- v1 解析器（标题须以 `Bump` 开头）：unparsed 357 条（43.4%）。漏检模式：
  1. Conventional-commit 前缀：`build(deps): bump ...`、`chore(deps-dev): bump ...`、`ci: bump ...`（vscode 226 条、pytest 52 条、webpack 43 条、eslint 20 条为主因）。
  2. 无版本多依赖标题：`Bump jest and @types/jest`、`Bump protobufjs, @opentelemetry/...`（标题无 from/to，维持 unparsed，理由：标题不含版本信息，按冻结口径不解析正文）。
  3. Git SHA 版本：`from \`e974f93\` to \`c84c53e\``（维持 unparsed）。
- 附带 bug：`closed_unmerged_rate` 以小写 `closed` 匹配 GraphQL 大写状态 `CLOSED`，恒为 0。一并修正为大写匹配。

## 解析器 v2 规则（冻结）

1. 若标题匹配 `^[a-z]+(\([^)]*\))?:\s*` 且去前缀后以 `bump`（大小写不敏感）开头，则去前缀后解析；否则按原标题解析。
2. 分组判定不变（标题含 group 更新模式 → grouped，优先于版本解析）。
3. 版本提取不变：`Bump <dep> from <A> to <B>`（大小写不敏感），核心三段数值比较；整数版补零；仅预发布号变化计 patch；0.x 调整敏感性不变。
4. 无 from/to 或版本不可解析 → unparsed（计数并抽样展示）。

## 重跑与审计

- 全量重跑 `scripts/analyze.py`（主机 + 华硕机），冻结 CSV 哈希更新，旧哈希与旧结果保留于报告对照。
- 修正后审计：种子 20261218 抽 30 条已解析 PR 人工核对 dep/from/to/跃升判定；剩余 unparsed 全量模式普查（按模式计数并各举一例）。
- 若修正后 major n 仍 <40，判定维持 INCONCLUSIVE，不再扩样。
