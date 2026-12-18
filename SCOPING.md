# ASE 线范围扫描与候选比较（Phase 1 选题）

- 线：ASE（Automated Software Engineering, Springer, ISSN 0928-8910 / eISSN 1573-7535）
- 扫描日期：2026-12-18（America/Los_Angeles）/ 2026-12-19（Asia/Shanghai）
- 执行者：ASE 线 subagent；协调协议：`handoff_lines/_infra/COORDINATION.md`
- 交接依据：`HANDOFF_ACTION_REGISTER_2026-12-15.md` 七条试点线节「ASE：未定题。先做范围与近作比较，选可证伪、可独立验证的问题；不用 VerifyGate 等其他线材料。」

## 1. 检索记录（可复现）

| # | 来源 | 检索式 / 端点 | 日期 | 结果 |
|---|---|---|---|---|
| S1 | Crossref API | `GET https://api.crossref.org/journals/1573-7535/works?filter=from-pub-date:2025-01-01,until-pub-date:2026-12-31&rows=100&offset={0,100,200}&select=DOI,title,author,published,volume,issue,page&sort=published&order=desc` | 2026-12-18 | 共 230 条（2025–2026），全量落盘 `data/crossref_ase_all.json` |
| S2 | Springer 期刊页 | https://link.springer.com/journal/10515/volumes-and-issues | 2026-12-18 | Vol.32（2025）Issue 1–2；Vol.33（2026）；与 Crossref 口径一致 |
| S3 | Web 检索 | `Automated Software Engineering journal Springer 2025 articles volume 32`；`site:link.springer.com Automated Software Engineering journal 2025` | 2026-12-18 | 命中专刊征稿：Automated Program Repair 2025、Flaky Tests and Beyond、Search-Based SE in the Era of LLMs and Agentic Systems、Trustworthy LLMs、Explainability in ASE 等 |
| S4 | Crossref API | `query.bibliographic=Dependabot automated dependency update pull requests empirical study` 等 6 组候选方向检索式（见 §3 各候选） | 2026-12-18 | 候选近作清单落盘 `data/crossref_candidate_lit.json` |
| S5 | GitHub API（gh，账号 ToniAdreal） | `search/issues?q=repo:<R> type:pr author:dependabot[bot] created:2024-01-01..2026-06-30`（逐仓 total_count）；`repos/<R>/commits/<sha>/check-runs` 字段探针 | 2026-12-18 | 可行性探针：check-runs 返回结论分布（如 actions/checkout 合并样本 12/12 success）；各仓量级见 §4 |

说明：S1 为题名级主题编码的唯一计数口径；S3 仅作专刊方向旁证，不计数。Crossref 曾返回 429 一次，后续查询均加间隔并记录，未用未返回数据凑数。

## 2. ASE 刊 2025–2026 主题分布（S1，n=230，题名关键词编码，多标签）

| 主题 | 篇数 | 占比 | 代表作（DOI） |
|---|---|---|---|
| 需求/模型（含 model 泛词，含噪声） | 58 | 25.2% | —（泛词命中，不作热点结论） |
| LLM 代码生成与修复 | 56 | 24.3% | Context-aware prompting for LLM-based program repair, 10.1007/s10515-025-00528-2（题名含 dependency 亦计入下行，见注）；Enhancing search-based testing with LLMs for finding bugs in system simulators, 10.1007/s10515-025-00531-7；Are LLMs reliable code reviewers? systematic overcorrection in requirement conformance judgement（Vol.33） |
| 漏洞/安全 | 38 | 16.5% | An empirical study on fine-grained vulnerability localization via public disclosures and pre-trained LLMs, 10.1007/s10515-026-00714-w |
| 测试/模糊/变异 | 33 | 14.3% | Test case generation with Hecate, 10.1007/s10515-026-00718-6 |
| 代码审查/质量/重构 | 16 | 7.0% | Exploring the potential of general purpose LLMs in automated software refactoring（Vol.32 No.1，2025）；Qualifying AI software quality evaluators: a measurement systems analysis protocol for LLM code review and automated quality gates, 10.1007/s10515-026-00701-1 |
| 缺陷预测/故障定位 | 9 | 3.9% | Configuration-sensitive evaluation of cross-project defect prediction under strict target isolation, 10.1007/s10515-026-00691-0 |
| 形式化/验证 | 8 | 3.5% | Generating verified BPMN models with LLMs and formal verification, 10.1007/s10515-026-00707-9 |
| 智能体 | 7 | 3.0% | Agents in software engineering: survey, landscape, and vision（Vol.32 No.2，2025） |
| CI/DevOps/依赖自动化 | 4 | 1.7% | Continuous integration of architectural performance models with parametric dependencies – the CIPM approach, 10.1007/s10515-025-00521-9；其余 3 篇为 dependency 泛词命中（文档生成、追溯链接、漏洞图表示），无一篇研究依赖更新 PR 的 CI 结果 |

编码脚本与原始数据：`data/crossref_ase_all.json`（230 条全量）；编码规则为题名小写关键词子串匹配，多标签重复计数，占比以 230 为分母。静态分析（static analysis / SpotBugs / PMD / lint / alert）题名命中 0 篇。

结论：ASE 刊 2025–2026 高度集中于 LLM 修复/生成、漏洞检测、测试生成三条拥挤赛道；依赖自动化与 CI 结果实证近乎空白（1.7% 且无直接相关作），静态分析实证题名零命中。选题应在空白区取可证伪问题，避免与刊内近作及本批其他线正面重复。

## 3. 候选问题（5 个）

### C1. 自动化依赖更新 PR 的版本跃升类型是否预测 CI 失败（Dependabot，2024–2026 分组更新时代）

- 可证伪假设：单依赖 Dependabot PR 中，major 跃升的 CI 失败率（head SHA 至少一条 check-run 结论为 failure/timed_out/action_required，或 combined status 为 failure）至少为 patch 跃升的 1.8 倍；且 minor 居中（剂量反应）。否定条件：风险比 RR<1.8，或 RR 的 95% CI 下限 ≤1.2，或留出仓集方向反转。
- 最小实验：冻结 12–16 个启用 Dependabot 的活跃仓（npm/pip/maven/actions 多生态），窗口 2024-01-01..2026-06-30 的 dependabot[bot] PR 全量枚举；标题解析 from→to 版本判 major/minor/patch（分组 PR 单列）；逐 PR 拉 check-runs/status 定 CI 失败；算分层失败率、RR 与 CI、仓内分层与逻辑回归（控制生态、文件数、分组与否）。
- 独立验证：仓级留出（dev/holdout 按生态分层，冻结时定死）；冻结 CSV + 哈希 + 重查脚本，第三方可按仓表与窗口重跑 GitHub API 复核；主判定在 holdout 上复核方向与门槛。
- 与近作区别：Alfadel et al.（MSR 2021，10.1109/MSR52588.2021.00037）研究 2017–2020 年 Dependabot-preview 安全 PR 的接受率与合并时间，构建破损仅 3.2%（人工样本），且「潜在破损风险与合并时间无强关联」；EMSE 2024 大型实证（10.1007/s10664-024-10523-y）与 EMSE 2025《Securing dependencies》（10.1007/s10664-025-10638-w，合并比 57%、无回滚）聚焦安全更新的合并与漏洞缓解。本候选研究 2024–2026 版本更新（含分组更新这一新机制），主结局为客观 check-run CI 失败而非合并接受，核心对比为 semver 跃升剂量反应，Alfadel 的阴性关联使假设真实可证伪。ASE 刊内无同题作（§2）。
- 工作量与风险：中。API 调用约 2–4k 次（认证限额内）；风险为标题版本解析边缘情形（预发布号、非 semver、actions 的 `from 6 to 7` 整数版）、无 CI 的 PR 需单列口径、仓间 CI 严格度异质（以仓分层与留出应对）。

### C2. 跨工具佐证的静态分析告警是否预测未来缺陷修复（SpotBugs × PMD）

- 可证伪假设：发布版 R 上被 ≥2 个独立工具共同标记的文件，其后 12 个月内出现缺陷修复提交的概率显著高于仅被 1 个工具标记的文件（控制 LOC 与历史 churn 后 OR>1.5 且 CI 不含 1）。否定条件：调整后 OR 的 CI 含 1 或留出项目方向反转。
- 最小实验：2–3 个 Apache Commons 项目冻结标签，跑 SpotBugs 与 PMD，告警映射到文件；以提交信息关键词 + issue 引用标缺陷修复（抽样人工审计报精度）；逻辑回归 + 留一项目验证。
- 独立验证：留一项目外推；工具版本与规则集冻结，脚本可复跑。
- 与近作区别：ASE 刊内静态分析题名零命中；经典告警可操作性研究多以人工标注告警真伪为结局，本候选以未来修复提交为行为结局、跨工具佐证为预测子。仍属缺陷预测邻域（刊内 3.9%），新意强度弱于 C1。
- 工作量与风险：中高。需在华硕机离线备 SpotBugs/PMD 并编译多版本字节码；缺陷修复标签噪声为主要效度威胁，人工审计成本高；单生态（Java）外推弱。

### C3. CI 构建失败的提交级预测（经典特征 vs 简单基线）

- 可证伪假设：提交特征（变更文件数、作者经验、历史失败率等）对 GitHub Actions 构建失败的预测 AUC ≥0.75 且优于「上一构建结果」基线 ≥0.05。否定条件：AUC 差 <0.05 或 CI 含 0。
- 最小实验：公开 TravisTorrent 或自采 Actions 数据，时间切分训练/测试，逻辑回归 vs 基线。
- 独立验证：时间留出 + 跨仓留出。
- 与近作区别：构建失败预测为成熟赛道（TravisTorrent 上大量 AUC 0.8+ 报告），增量新意弱，ASE 审稿大概率以增量不足桌拒；且与 C1 的 CI 结局重叠，C1 的机制对比（跃升类型）比纯预测更有解释力。
- 工作量与风险：低中。数据老化（TravisTorrent 停更）或自采成本；结论可预期性高，证伪价值低。

### C4. Flaky 测试重跑策略是否掩盖真实失败

- 可证伪假设：在含 flaky 标注的公开数据集上，「失败重跑一次、任一通过即绿」的通用 CI 策略使真实回归被误放的比例 ≥5%。否定条件：误放率 <5% 或 CI 上限 <5%。
- 最小实验：IDoFT 等公开 flaky 数据集 + 重跑结果模拟/复跑子集。
- 独立验证：按项目留出；复跑子集实测校准模拟。
- 与近作区别：ASE 刊有 Flaky Tests 专刊征稿、ASE 会议 2025 有 FlakyGuard（arXiv:2511.14002，工业规模 flaky 修复 47.6%），赛道拥挤且在升温；与本批 IST（跨 JDK 变异分数稳定性）、STVR（变异分数区间）、SQJ（LLM 测试修复筛选）同属测试不确定性邻域，去重风险最高。
- 工作量与风险：中。真实回归真值难定，模拟假设易被攻击；复跑子集成本高。

### C5. LLM 代码审查的系统性过度纠正复核（独立复现）

- 可证伪假设：在独立代码审查基准上，LLM 审查者对合规代码的误报纠正率 ≥20% 且显著高于其对违规代码的漏报率。否定条件：误报纠正率 <20% 或两率差 CI 含 0。
- 最小实验：构造合规/违规配对样本，固定模型与提示，盲评判定。
- 独立验证：第二模型与第二样本集复核。
- 与近作区别：ASE 刊 Vol.33 已刊同题作《Are LLMs reliable code reviewers? systematic overcorrection in requirement conformance judgement》，正面重复；且与 SQJ 的 LLM 筛选主张邻近。直接淘汰。
- 工作量与风险：中。重复已刊结论，选题门不过。

## 4. 选题门判定（跑前冻结标准）

门标准（四项全过才选题）：①假设可证伪（有明确数值否定条件）；②数据公开可得或可自建；③实验可在华硕机独立复现（数据预取落盘后离线分析）；④不与本批其他 7 线（STTT v3 竞赛计分敏感性、SCP Java 取消语义、JOT 模式匹配派发性能、JSS JAR 镜像一致性、JSEP 虚拟线程采用、IST 跨 JDK 变异稳定性、STVR 变异分数区间）及已投稿 10 篇（SQJ LLM 测试修复筛选、EMSE 方差篇、Dynasties 奖牌叙事、CCPE JEP 491 pinning 等）重复主张。

| 候选 | ①可证伪 | ②数据 | ③华硕复现 | ④去重 | 判定 |
|---|---|---|---|---|---|
| C1 依赖更新 CI 失败 | 过（RR≥1.8 且 CI 下限>1.2，留出反转即否） | 过（GitHub 公开 API，S5 探针证实 check-runs 可得） | 过（预取 CSV 后华硕机离线分析） | 过（依赖自动化主张与 7 线及已投稿均无重叠；ASE 刊内空白） | **选题** |
| C2 静态分析佐证预测 | 过 | 过（本地 git + 工具） | 过（需离线备工具，较重） | 过 | 备选（新意弱于 C1，标签噪声大） |
| C3 CI 失败预测 | 过 | 过 | 过 | 过 | 不选（赛道成熟、增量弱，与 C1 结局重叠且解释力低） |
| C4 Flaky 重跑掩盖 | 过 | 部分（真值难定） | 部分（复跑成本高） | 不过（与 IST/STVR/SQJ 测试邻域去重风险高，刊内专刊拥挤） | 不选 |
| C5 LLM 审查过度纠正 | 过 | 过 | 过 | 不过（ASE 刊 Vol.33 已刊同题） | 淘汰 |

**选题结论：C1。** 题目（暂定）：《Version-bump type predicts CI failure in automated dependency-update pull requests: a multi-ecosystem empirical study with repository holdout validation》。冻结细节见 `EXPERIMENT_CONTRACT.md`。

仓表量级探针（S5，2024-01-01..2026-06-30 dependabot[bot] PR 数，search total_count）：microsoft/vscode 355、pytest-dev/pytest 184、apache/commons-lang 181、google/guava 98、actions/setup-node 94、actions/checkout 73、pallets/flask 22、vercel/next.js 1（排除）、django/django 0（排除）；facebook/react 搜索返回 422（不纳入，避免不可复现口径）。第二批仓探针结果补记于合同冻结仓表。
