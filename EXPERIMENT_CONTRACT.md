# ASE 线实验合同（跑前冻结）

- 冻结时间：2026-12-18T17:12:16Z（2026-12-19 01:12:16 CST / 2026-12-18 09:12:16 PST）
- 冻结状态：本文件落盘并回读验数后，方可启动数据采集（`scripts/collect.py`）。冻结前仅做过：ASE 刊主题编码、GitHub search `total_count` 量级探针、单一样本 check-runs 字段探针（actions/checkout 一条已合并 PR，12 条 check 结论均为 success）。未按仓、按跃升类型查看任何 CI 失败率，未据结局调整假设、门槛或仓表。
- 选题依据：`SCOPING.md`（候选 C1 过选题门）。

## 1. 题目与研究问题

题目（暂定）：Version-bump type predicts CI failure in automated dependency-update pull requests: a multi-ecosystem empirical study with repository holdout validation

- RQ1（主）：单依赖 Dependabot 版本更新 PR 中，semver 跃升类型（major / minor / patch）是否预测 CI 失败？major 相对 patch 的失败风险比是否达到预设门槛？
- RQ2（次）：跃升类型与 PR 结局（合并率、关闭未合并率、合并耗时）的关系如何？CI 失败与结局的关系如何？
- RQ3（次）：分组更新 PR 的 CI 失败率与单依赖 patch PR 相比如何？0.x 语义调整（0.x minor 视为 major 等价）是否改变 RQ1 结论？

## 2. 假设与判定门槛（冻结）

- H1：major 跃升 PR 的 CI 失败率至少为 patch 跃升的 1.8 倍（RR ≥ 1.8），且剂量反应单调（patch ≤ minor ≤ major 的失败率排序成立则记为单调性支持，单调性不作为主门槛、只作报告项）。
- 主判定（SUPPORTED 当且仅当三项全满足）：
  1. 全样本（primary 集）major vs patch 的 RR ≥ 1.8；
  2. RR 的 95% CI（log 法）下限 > 1.2；
  3. 留出仓集（holdout）major vs patch 的 RR ≥ 1.3（方向与量级复核）。
- 任一项不满足 → 判定 NOT SUPPORTED（如实报告阴性/不确定，不改门槛、不换口径重判）。Fisher 精确 p 值、CMH 跨仓共同 RR、生态分层 RR 均为报告项，不改变主判定。
- 退出条件：若 primary 集 major 组 CI 可观测 PR 数 < 40 或 patch 组 < 80（功效不足以区分 RR=1.8 与 1.0），则判定 INCONCLUSIVE（功效不足），报告实际 CI 宽度与所需样本量，不扩窗、不加仓追显著（扩样须新合同）。

## 3. 样本口径（冻结）

- 仓表（15 仓，按生态分层，dev/holdout 冻结如下；量级为冻结前 search total_count 探针值，仅用于框定框、未看结局）：

| 仓 | 生态 | split | 探针 PR 数 |
|---|---|---|---|
| webpack/webpack | npm | dev | 676 |
| microsoft/vscode | npm | holdout | 355 |
| microsoft/TypeScript | npm | dev | 112 |
| eslint/eslint | npm | holdout | 16 |
| pytest-dev/pytest | pip | dev | 184 |
| psf/requests | pip | holdout | 48 |
| pallets/flask | pip | dev | 22 |
| pallets/click | pip | holdout | 13 |
| apache/commons-io | maven | dev | 204 |
| apache/commons-lang | maven | holdout | 181 |
| google/guava | maven | dev | 98 |
| actions/setup-python | github-actions | holdout | 138 |
| actions/setup-node | github-actions | dev | 94 |
| actions/checkout | github-actions | holdout | 73 |
| actions/cache | github-actions | dev | 40 |

- 窗口：PR `created_at` ∈ [2024-01-01, 2026-06-30]（UTC）。窗口终点距冻结日约 5.5 个月，保证 CI 与合并结局基本落定；仍 open 的 PR 保留并单列状态。
- 纳入：`author:dependabot[bot]` 的 PR（search API 按季度分片枚举，避 1000 条上限）。框内全量（census），不抽样。
- 排除（仅从 primary 集排除、仍全量报告计数）：分组更新 PR（标题含 group 更新模式，单列 RQ3）；标题版本不可解析 PR（单列计数与样例）；CI 不可观测 PR（head SHA 无已完成 check-run 且无 status context，单列计数，敏感性分析以「全部计失败 / 全部计成功」给出 RR 界）。
- 已知探针排除：vercel/next.js（1 条）、django/django（0 条）、babel/babel（4 条）、python/mypy（6 条）、spring-projects/spring-framework（6 条）、golang/go（2 条）因量级过低不入框；facebook/react、junit-team/junit5 的 search 返回 422，不入框以保证口径可复现。排除依据仅为量级与可复现性，记录于此。

## 4. 变量定义（冻结）

- 跃升类型：标题正则 `^Bump (.+?) from (\S+) to (\S+)` 提取依赖与 from/to；版本去 `v` 前缀、去 build 元数据，取核心三段数值比较：首段异 → major；次段异 → minor；第三段异或仅预发布号异 → patch。整数版（如 actions 的 `from 6 to 7`）按补零三段处理，首段异即 major。分组模式（标题含 `group` 更新或 `with N updates`）优先判 grouped。解析失败 → unparsed。
- 0.x 调整（敏感性）：from 与 to 首段均为 0 且次段异 → major（`bump_type_0xadj`）。
- CI 失败：对 PR head SHA 取 check-runs（分页全量）与 combined status。check-run 按 name 取最新已完成运行（completed_at、id 最大者，避重跑旧失败残留）。任一最新运行结论 ∈ {failure, timed_out, action_required, startup_failure}，或任一 status context 为 failure / combined state 为 failure → CI 失败。cancelled / skipped / neutral / success 计非失败。CI 可观测：至少一条已完成 check-run 或至少一条 status context。
- 结局：merged（merged_at 非空）、closed-unmerged（state=closed 且未合并）、open；合并耗时 = merged_at − created_at（小时）。
- 协变量（报告/分层用）：生态、仓、changed_files、additions、deletions。

## 5. 最小实验与分析计划（冻结）

1. 采集（主机侧，gh 认证 API）：`scripts/collect.py` 按季度 search 枚举 → 逐 PR 拉详情 → 逐 head SHA 拉 check-runs/status；原始 JSONL 落盘 `data/prs_raw.jsonl`、`data/checks_raw.jsonl`，断点续跑，限流退避。采集日志 `data/collect_log.json`。
2. 冻结：`scripts/analyze.py` 生成 `data/frozen_prs.csv` 并记录 SHA-256；冻结后分析只读该 CSV 与原始 JSONL，不再回查 API 改数（如需补查，另记勘误）。
3. 分析（华硕机离线复跑为准）：`analyze.py`（纯标准库，无第三方依赖）在华硕机 `/home/instinct/sqj-work/handoff/ase/` 以 systemd-run 隔离（PrivateNetwork=yes）运行；重活锁 HEAVY_LOCK 串行。输出 `data/results.json` 与 `data/tables/*.csv`。主机侧同脚本复跑作一致性核对，两侧 results.json 关键数字须一致。
4. 统计：分跃升类型失败率 + Wilson 95% CI；major/minor/grouped vs patch 的 RR + log 法 95% CI + Fisher 精确检验；CMH 跨仓共同 RR；生态分层 RR；dev/holdout 分别估计；0.x 调整敏感性；CI 不可观测极端界敏感性。
5. 人工审计：种子 20261218 随机抽 30 条标题解析审计（人工核对依赖名与 from/to 与跃升判定）、20 条 CI 标签审计（对照原始 check-runs JSON 复核失败判定）；报告一致率，解析错误若系统性（如某生态标题模式漏检）须修正解析器并全量重跑、记录变更。
6. 功效报告：以实际 primary 集 n 与 patch 基线失败率计算可检测 RR（α=0.05 双侧、功效 80%）并报告；不事后改门槛。

## 6. 独立验证方式

- 仓级留出：holdout 7 仓在冻结时定死，主判定含 holdout 复核项（§2 第 3 项）；dev 集仅作管线调试与对照报告。
- 第三方复现：仓表 + 窗口 + 检索式 + 脚本全公开于本线目录；冻结 CSV 含 html_url 与 head SHA，任何人可按合同重跑 API 或直接复核冻结数据。GitHub 数据为公开数据，PR 状态随时间变化的漂移以冻结 CSV 为准并注明采集时间。
- 跨仓稳健性：CMH 共同 RR 与逐仓 RR 表检验单仓支配（webpack 量级最大，须报告剔除 webpack 后的 RR 敏感性）。

## 7. 效度威胁（预登记）

- CI 严格度异质：各仓 required checks 不同，失败定义跨仓不完全等价 → 仓分层（CMH、逐仓表）与生态分层应对，主对比为仓内跃升类型差异的汇总。
- 无 CI 仓/PR：CI 不可观测与跃升类型若相关（如 major 更易触发更多检查）可致选择偏倚 → 报告各跃升类型可观测率与极端界。
- 标题解析误差：非 semver 版本（日期版、CalVer）可能误判 → 人工审计 + unparsed 单列 + 0.x 敏感性。
- 结局混杂：安全更新与版本更新在标题上不可完全区分（Dependabot 安全 PR 标题同为 Bump）→ 本研究对象为全部 Dependabot 版本更新 PR，不声称区分安全/非安全；labels 字段保留作探索性分层，不作主判定。
- 时间漂移：分组更新机制在窗口内逐步推广，跃升构成随时间变 → 按年分层报告构成与 RR。
- 外推：框为高活跃明星仓，不声称代表全部 GitHub 仓；结论域限于「启用 Dependabot 且有 CI 的活跃开源仓」。

## 8. 交付与纪律

- 交付：`SCOPING.md`、`EXPERIMENT_CONTRACT.md`（本文件）、`scripts/`、`data/`、`PHASE1_REPORT.md`、`FIGURE_BRIEF.md`、`LITERATURE_CHECK.md`。
- 数字只来自脚本对冻结数据的计算；EDQUOT 回读验数（wc/md5）；不投稿、不联系编辑、不花钱；不使用 VerifyGate、SQJ、EMSE 方差篇、Dynasties、CCPE 等其他线材料与数据。
- 华硕机：重活走 HEAVY_LOCK；长任务分离运行 + DONE 标记轮询（COORDINATION.md）。
- 合同变更：冻结后如需变更（解析器修正除外且须记录），须新建合同版本并写明理由，旧判定保留对照。
