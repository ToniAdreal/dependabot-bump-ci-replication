# ASE 线 FIGURE_BRIEF（15–18 图逐张规格）

- 选题：C1 依赖更新跃升类型与 CI 失败（见 `EXPERIMENT_CONTRACT.md`）
- 图数：16 张（Fig.1–Fig.16）。无信号时按实际证据缩减，不凑图（见文末缩减规则）。
- 图件流程（用户 2026-12-15 定版，逐张遵守）：每张 figure 先让 ChatGPT 调用「图片生成器」产出参考图，指令必须明确提到「图片生成器」一词、逐张输出、High 档位；参考图只定版式与视觉，数据绝不从生成图取数，全部数据由脚本自冻结结果（`data/frozen_prs.csv`、`data/results.json`、`data/tables/*.csv`）渲染；图注写明数据来源文件与冻结哈希（`frozen_prs.csv` SHA-256 见 `PHASE1_REPORT.md`）。
- 前 2 张为系统框架图与研究逻辑图（Fig.1、Fig.2），其余为结果图。每张图须在正文被引用（引用位置见各图「正文引用」）。

## Fig.1 系统框架图：自动化依赖更新流水线与本研究观测点
- 图型：系统框架图（横向流水线 + 观测点标注）
- 内容：上游发布 → Dependabot 扫描/分组 → PR 创建（跃升类型判定点）→ CI 检查（check-runs/status 观测点）→ 合并/关闭结局；标注本研究三个观测面（标题版本、CI 结论、PR 结局）与数据来源（GitHub REST API）。
- 数据源：无数值数据（结构示意）；仓表与窗口注记来自 `EXPERIMENT_CONTRACT.md` §3。
- 要表达的结论：研究设计观测的是自动化流水线的真实运行记录，而非模拟。
- 正文引用：§2 Background / §3 Study design 首段。
- 「图片生成器」指令要点：学术论文系统框架图，白底，横向五段流水线，蓝灰配色，标注观测点。

## Fig.2 研究逻辑图：假设、对比与判定门
- 图型：研究逻辑图（假设树 / 判定流程）
- 内容：H1（major CI 失败率 ≥1.8× patch）→ 三项判定门（全样本 RR、CI 下限、holdout RR）→ SUPPORTED / NOT SUPPORTED / INCONCLUSIVE 三出口；旁支 RQ2（结局）、RQ3（分组与 0.x 敏感性）。
- 数据源：门槛数值来自 `EXPERIMENT_CONTRACT.md` §2（冻结值，非结果数据）。
- 要表达的结论：判定规则在看数据前已冻结，结果无论方向均可解释。
- 正文引用：§3 Study design 末段。
- 「图片生成器」指令要点：判定流程图，三出口颜色区分，门槛数值以文本框呈现。

## Fig.3 样本构成：各仓 PR 数与跃升类型构成
- 图型：堆叠横条图（仓 × 跃升类型计数）
- 数据源：`data/tables/per_repo.csv` + `data/frozen_prs.csv`（字段 repo、bump_type）
- 要表达的结论：样本量级与构成透明，webpack 量级最大这一支配风险可视化。
- 正文引用：§4.1 Sample。

## Fig.4 CI 可观测率：按跃升类型与生态
- 图型：分组条形图（可观测率 + Wilson CI 误差线）
- 数据源：`data/results.json`（by_bump_pooled、per_repo）/ `data/frozen_prs.csv`（ci_observed）
- 要表达的结论：选择偏倚风险的量级；各跃升类型可观测率是否均衡。
- 正文引用：§4.1 Sample / §6 Threats。

## Fig.5 主结果：各跃升类型 CI 失败率
- 图型：条形图 + Wilson 95% CI 误差线（major/minor/patch/grouped）
- 数据源：`data/tables/by_bump.csv`
- 要表达的结论：剂量反应是否成立（patch ≤ minor ≤ major）。
- 正文引用：§4.2 RQ1 主结果段。

## Fig.6 森林图：major vs patch 风险比（全样本、dev、holdout、CMH、0.x 调整）
- 图型：森林图（RR 点估计 + 95% CI，竖线标 RR=1 与门槛 1.8）
- 数据源：`data/results.json`（major_vs_patch_pooled/dev/holdout、cmh_rr_by_repo、major_vs_patch_0xadj）
- 要表达的结论：主判定三项门槛的可视化裁决。
- 正文引用：§4.2 RQ1 判定段。

## Fig.7 逐仓森林图：各仓 major vs patch RR
- 图型：森林图（15 仓，样本量标注）
- 数据源：`data/tables/per_repo.csv`
- 要表达的结论：效应跨仓一致性与单仓支配检验。
- 正文引用：§4.2 RQ1 稳健性段。

## Fig.8 生态分层：npm / pip / maven / github-actions 的失败率与 RR
- 图型：分面条形图 + RR 标注
- 数据源：`data/results.json`（by_ecosystem_major_vs_patch）/ `data/frozen_prs.csv`（ecosystem）
- 要表达的结论：效应是否跨生态成立，还是单生态现象。
- 正文引用：§4.2 RQ1 生态段。

## Fig.9 时间趋势：主分析窗逐月（2026-04..11）跃升构成与失败率
- 图型：双轴图（构成堆叠条 + 失败率折线）或分面条形
- 数据源：`data/tables/monthly_counts.csv`（v3 主分析窗修正后逐月口径）
- 要表达的结论：分组更新推广期构成变化是否混杂主效应。
- 正文引用：§4.2 RQ1 时间段 / §6 Threats。

## Fig.10 结局图：各跃升类型合并率与关闭未合并率
- 图型：分组条形图
- 数据源：`data/tables/by_bump.csv`（merged_rate、closed_unmerged_rate）
- 要表达的结论：RQ2——维护者对不同跃升类型的接受差异。
- 正文引用：§4.3 RQ2。

## Fig.11 合并耗时：各跃升类型合并耗时分布
- 图型：箱线图（log 小时）+ 中位数标注
- 数据源：`data/frozen_prs.csv`（hours_to_merge）
- 要表达的结论：RQ2——major 是否需要更长审查（与 Alfadel 2021 阴性关联对照）。
- 正文引用：§4.3 RQ2。

## Fig.12 CI 失败与结局：失败 PR 的合并/关闭构成
- 图型：马赛克图或堆叠条（CI 失败/成功 × merged/closed-unmerged/open）
- 数据源：`data/frozen_prs.csv`（ci_failed、merged、state）
- 要表达的结论：CI 信号在合并决策中的实际权重（失败仍合并的比例）。
- 正文引用：§4.3 RQ2 / §5 Discussion。

## Fig.13 分组更新对比：grouped vs 单依赖 patch 失败率（带仓分层）
- 图型：条形图 + RR 标注，下方分面显示 dev/holdout 与 webpack/vscode 分层
- 数据源：`data/results.json`（grouped_vs_patch）/ `data/tables/by_bump_primary.csv` / `data/tables/dev_holdout_by_bump.csv`
- 要表达的结论：RQ3——分组 pooled RR 1.46 [1.14, 1.89]，但 dev 失败率 45.8% vs holdout 5.7%，效应由仓异质驱动，图面必须呈现分层以防误读为分组机制效应。
- 正文引用：§4.4 RQ3。

## Fig.14 敏感性汇总：0.x 调整、剔除 webpack、CI 不可观测极端界下的 RR
- 图型：森林图（敏感性变体）
- 数据源：`data/results.json`（major_vs_patch_0xadj）+ Phase1 敏感性计算（`data/tables/` 补充表，脚本生成）
- 要表达的结论：主结论对口径选择的稳健性边界。
- 正文引用：§4.5 Sensitivity。

## Fig.15 失败检查构成：最常见的失败 check 名称（Top 15）
- 图型：横条图（计数，标注生态）
- 数据源：`data/frozen_prs.csv`（fail_check_names 聚合）
- 要表达的结论：失败来自构建/测试/ lint 哪一类检查，机制解释。
- 正文引用：§5 Discussion。

## Fig.16 功效与精度：实际样本下可检测 RR 曲线
- 图型：功效曲线（RR 横轴、功效纵轴，标实际 n 与门槛 1.8）
- 数据源：`data/results.json` 实际 n 与基线率代入功效公式（脚本计算，公式写入图注）；冻结值：可检测 RR（80% 功效）= 1.65，观测 RR 95% CI 上限 1.49
- 要表达的结论：阴性结果时区分「无效应」与「功效不足」——本研究可检测 RR 小于门槛且 CI 上限排除 1.8，属有信息量的阴性。
- 正文引用：§4.2 RQ1 判定段 / §6 Threats。

## 缩减规则（无信号时）
- 若主判定为 INCONCLUSIVE（功效不足），Fig.16 保留并升为主图之一，Fig.15 可删（失败样本过少时无机制解释力）。
- 若分组 PR 量 <30，Fig.13 降为正文表格，图数减至 15。
- 若某生态 major 样本 <10，Fig.8 该生态只报率不报 RR，图保留。
- 任何删减须在 `PHASE1_REPORT.md` 记录理由，图数下限 15（删 Fig.13 时以 Fig.9 分年 RR 森林图补位，数据源同 Fig.9）。

## Phase 1 实测后的适用判定（2026-12-18）
- 主判定 NOT_SUPPORTED 且功效充足（可检测 RR 1.65 < 门槛 1.8），16 张全保留，不触发缩减。
- Fig.8：maven（major n=3）与 pip（major n=9）只报失败率不报 RR；npm 与 github-actions 报 RR。
- Fig.4（CI 可观测率）：主窗可观测率 100%，图面改为留存边界图（逐月 rollup 存在率 2024-01..2026-11，数据源 `data/prs_graphql.jsonl` 逐月统计），表达 v3 窗口修正依据；原可观测率对比以正文一句带过。
