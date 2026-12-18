# ASE 线 Phase 1 报告（冻结结论）

- 选题：C1 自动化依赖更新 PR 的版本跃升类型是否预测 CI 失败（`SCOPING.md` 过选题门）
- 合同链：`EXPERIMENT_CONTRACT.md`（v1 冻结 2026-12-18T17:12:16Z）→ v2 通道修正（GraphQL）→ v3 主分析窗修正（CI 留存边界）→ v4 截断补全规则 → v5 解析器修正（合同审计条款触发）
- 判定：**NOT SUPPORTED**（假设 H1 不成立；样本量过功效门，非 INCONCLUSIVE）
- 冻结数据：`data/frozen_prs.csv` SHA-256 `05afcccf19564083d6f3bcb7bc45e385c1be6cabb38e962d093893fab057a902`（2,780 行长窗全量；主分析窗 822 条）
- 分析脚本：`scripts/analyze.py` + `scripts/extra_tables.py`（纯标准库）；主机与华硕机双跑核对见 §7

## 1. 冻结数字（主分析窗 2026-04-01..2026-11-30，15 仓）

主分析窗 PR 822 条，CI 可观测率 100%（822/822 至少一条已完成 context）。单依赖可解析 531 条（major 75、minor 208、patch 248），grouped 249 条，unparsed 42 条（5.1%，均为标题无 from/to 的多依赖标题、SHA 版本 1 条、非 bump 标题 1 条）。

| 跃升类型 | n | CI 失败 | 失败率 [Wilson 95% CI] | 合并率 | 关闭未合并率 | 合并耗时中位数 (h) |
|---|---|---|---|---|---|---|
| major | 75 | 20 | 26.7% [18.0, 37.6] | 56.0% | 28.0% | 16.0 |
| minor | 208 | 67 | 32.2% [26.2, 38.8] | 53.4% | 41.3% | 9.7 |
| patch | 248 | 68 | 27.4% [22.2, 33.3] | 61.3% | 32.7% | 12.1 |
| grouped | 249 | 100 | 40.2% [34.3, 46.4] | 60.6% | 38.2% | 2.9 |
| unparsed | 42 | 21 | 50.0% [35.5, 64.5] | 31.0% | 59.5% | 24.6 |

数据源：`data/tables/by_bump_primary.csv`、`data/results.json`。

## 2. 主判定（RQ1）

- major vs patch：RR = 0.97，95% CI [0.63, 1.49]，Fisher 精确 p ≈ 1.00（20/75 vs 68/248）。
- 判定门三项：① RR ≥ 1.8 不满足（0.97）；② CI 下限 > 1.2 不满足（0.63）；③ holdout RR ≥ 1.3 不满足（holdout RR = 0.99 [0.58, 1.67]，13/50 vs 48/182）。dev 集 RR = 0.92 [0.45, 1.91]。
- 功效：major n=75 ≥ 40、patch n=248 ≥ 80，INCONCLUSIVE 条件不触发。以 patch 基线失败率 27.4% 计，80% 功效可检测 RR = 1.65，小于门槛 1.8；观测 CI 上限 1.49 已排除 1.8 量级的效应。即本阴性结果有信息量：数据与「major 失败风险至少 1.8 倍」不相容，而非功效不足。
- 剂量反应：失败率排序 patch 27.4% ≈ major 26.7% < minor 32.2%，单调性不成立。minor vs patch RR = 1.17 [0.89, 1.56]，p = 0.30。
- 稳健性：0.x 调整 RR = 0.96 [0.65, 1.42]；跨仓 CMH 共同 RR = 0.78；剔除 webpack RR = 1.08 [0.69, 1.68]；原窗∩可观测子集（2026-04..06）RR = 1.14 [0.57, 2.29]；CI 不可观测界退化为点估计（主窗可观测率 100%，u_major = u_patch = 0）。逐月 RR 在 0.25–3.15 间波动（月 major n 仅 4–20，噪声主导，见 `data/tables/monthly_counts.csv`）。
- 生态分层：npm RR = 0.41 [0.16, 1.05]（4/37 vs 53/199，p = 0.038；由 vscode 的 actions 类 major 低失败驱动，27 条中仅 3 失败）；github-actions RR = 1.01 [0.65, 1.58]；maven（major n=3）与 pip（major n=9、两组零失败）样本过小，不作生态结论。

## 3. 次级结果（RQ2/RQ3，探索性，未设门槛）

- RQ3 分组更新：grouped vs patch RR = 1.46 [1.14, 1.89]，p = 0.0032。但仓间异质极强：dev 集 grouped 失败率 45.8%（98/214，以 webpack 为主），holdout 仅 5.7%（2/35）。分组效应更可能是仓 CI 严格度与分组构成的代理，不作因果主张；成稿时须以仓分层呈现。
- RQ2 结局（主窗）：合并率 major 56.0%、minor 53.4%、patch 61.3%、grouped 60.6%；合并耗时中位数 grouped 2.9h 最短（自动合并/批量处理特征），major 16.0h 最长。
- RQ2 长窗（2024-01-01..2026-11-30，2,780 条，不依赖 CI 留存）：合并率 major 41.6%（184/442）、patch 74.6%（627/840）、grouped 41.7%（337/808）；关闭未合并率 major 53.6%、patch 23.3%；合并耗时中位数 major 8.9h、patch 3.7h。维护者对 major 的谨慎在长窗显著、主窗减弱（时期与构成差异，成稿时分开报告不合并解释）。
- CI 与结局（主窗）：CI 失败 PR 合并率 19.9%（55/276），CI 通过 PR 合并率 75.8%（414/546）。失败仍合并者：major 2/20、minor 9/67、patch 12/68、grouped 32/100。最终 head 失败仍合并可能含非必需检查失败、管理员合并与合并后重跑差异，成稿时作机制讨论不作强主张。
- 失败检查构成（主窗，`data/tables/fail_check_names.csv`）：lint 51、Basic validation build（三平台各 34）、Dependencies Check 33、Compile & Hygiene 30 等，失败以构建/lint/卫生类检查为主，与「破损变更触发测试失败」的朴素机制不完全对应。

## 4. 测量与审计

- 等价性验证（v2 门槛）：主窗随机 20 条（种子 20261218），GraphQL 标签与 REST 标签一致 20/20，通过（`data/equivalence_check.json`）。
- 截断补全（v4）：78 条截断 PR 中 REST 全量补查 21 条（FAILURE 15 + SUCCESS 抽查 5 + 含 2 条前 100 不一致者），与 rollup 规则一致 21/21；其余 57 条按 rollup 聚合状态定标。
- 解析审计（v5）：种子样本 30 条逐条人工核对 dep/from/to/跃升判定，30/30 正确；剩余 unparsed 42 条模式普查完成（多依赖无版本标题 40、SHA 版本 1、非 bump 标题 1）。
- CI 审计：等价性样本 20 条即 CI 标签审计（REST 复算），一致 20/20。
- 留存边界（v3）：2026-03 之前 PR 的 check 数据已被平台清除（GraphQL 与 REST 双通道实测为 0），主窗因此定为 2026-04-01 起；该边界与跃升类型无关，不构成选择偏倚，但结论域收窄为 2026 年活跃仓。

## 5. 修正前结果对照（透明度）

v1 解析器（漏检 conventional 前缀）下：primary 单依赖 216 条，major 20/33 中失败 16 条（48.5%），RR = 1.62 [1.01, 2.59]，因 major n=33<40 判 INCONCLUSIVE。该结果由选择性漏检驱动（漏检集中于 vscode/webpack/pytest 的前缀标题仓），不具效度，已按合同审计条款修正并全量重跑。修正前后对照文件：`data/results_v1parser.json`、`data/frozen_prs_v1parser.csv`。

## 6. 效度威胁

- 构念：CI 失败含无关失败（flaky、基础设施、lint 漂移），稀释跃升效应；失败检查构成显示构建/lint 类占优。结论应表述为「跃升类型不预测 CI 失败这一运行信号」，不延伸为「major 不更易破损」。
- 仓异质：vscode 占主窗 38%（315/822），其 major 以 GitHub Actions 版本跃升为主、失败率低；逐仓 RR 多数仓样本过小。CMH 与剔除 webpack 敏感性方向一致（均不支持 H1）。
- 时期：主窗为 2026 年 8 个月，分组更新机制仍在推广期；长窗 RQ2 与主窗 RQ2 的合并率差异提示时期效应。
- PENDING rollup 14 条按已完成 contexts 定标；若未完成检查最终失败，个别标签可能翻转（量级 ≤14/822，不改变判定方向，成稿时以敏感性注记）。
- 外推：框为 15 个高活跃明星仓（npm/pip/maven/actions），无 Go 生态代表（探针中 prometheus 915 条因冻结时序未入框，列未来工作）；结论域限于启用 Dependabot 且有 CI 的活跃开源仓。
- 安全/版本更新不可分：标题不区分安全更新与版本更新，unparsed 多依赖标题多为安全批量更新且失败率 50%，提示安全更新子群可能有不同风险结构，本研究不作子群主张。

## 7. 华硕机复现

- 华硕机路径：`/home/instinct/sqj-work/handoff/ase/`（Python 3.12.3，JDK Temurin 21.0.13.1 备查，本分析为纯 Python 标准库）。
- 数据传输：`prs_graphql.jsonl`（md5 3896048b25e4a5b83aa069d6f9ec08fd）、`prs_graphql_ext.jsonl`（md5 632824ca9827d71b12cfc4201c6fd135）、`contexts_rest_full.jsonl`（21 行）、`scripts/analyze.py`、`scripts/extra_tables.py`，传输后 md5 与主机一致。
- 运行：`run.sh` 于 2026-12-18T18:09:24Z 启动。HEAVY_LOCK 当时由 JOT 线重活占用（sqj-job 运行 JDK25 Harness，CPU 已用约 41 分钟，实查确认非陈旧锁）；按 COORDINATION 轻活条款，等待 5 分钟（10 次尝试）后以 instinct 身份直接运行（分析为纯标准库 Python，实测秒级完成），偏差与等待过程记于华硕机 `run.log`/`run_stdout.log`，完成标记 `DONE.marker` 于 18:14:34Z 落盘。
- 核对：华硕机 `frozen_prs.csv` SHA-256 `05afcccf19564083d6f3bcb7bc45e385c1be6cabb38e962d093893fab057a902`、md5 `d723d1b11c920128b020801bf89f49aa`，`results.json` md5 `6dc3e69443aa64fde5bbfa2089163397`，与主机逐字节一致；主判定数字（RR 0.97、holdout 0.99、NOT_SUPPORTED）双跑一致。

## 8. 去向建议

**成稿（负结果实证文）**。理由：主假设被有功效地否定（CI 上限排除门槛效应、holdout 同向、敏感性一致），且有可解释的次级结构（维护者行为分层强于 CI 分层、分组更新的仓异质风险、CI 留存方法学发现）。成稿主张收窄为：「在 2026 年活跃仓的 Dependabot 版本更新中，semver 跃升类型不预测 CI 失败；CI 信号与维护者合并行为对跃升类型的区分度脱钩。」不主张 major 无破损风险。图件按 `FIGURE_BRIEF.md` 16 张执行（Fig.13 分组图须带仓分层，Fig.16 功效图须标可检测 RR 1.65 与观测上限 1.49）。
