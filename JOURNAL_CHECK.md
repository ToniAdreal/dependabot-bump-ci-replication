# ASE 线期刊核查（负结果实证稿选刊）

- 核查日期：2026-12-18（America/Los_Angeles）/ 2026-12-19（Asia/Shanghai）
- 稿件：Dependabot 版本跃升类型与 CI 失败（主判定 NOT SUPPORTED，有信息量负结果，见 `PHASE1_REPORT.md`）
- 核查维度：scope 契合、负结果接受度、格式模板、AI 披露政策、零费用（订阅路线）

## 候选 1：Empirical Software Engineering（EMSE, Springer）— 选定

- Scope：应用软件工程强实证研究；明确「Both original and replicated studies can be reported… Preference is given to studies that can be replicated or expanded upon」（Aims & Scope, link.springer.com/journal/10664/aims-and-scope）。本稿为预登记判定门 + 仓级 holdout + 冻结数据复现的实证研究，契合度最高。
- 负结果接受度：EMSE 以实证严谨性与可复现性为取向，复制与阴性结果有明确版面传统；本稿阴性结果有功效证据支撑（可检测 RR 1.65 < 门槛 1.8，观测 CI 上限 1.49 排除门槛效应），属「有信息量阴性」而非功效不足，符合 EMSE 对阴性结果的证据要求。最接近的两篇 Dependabot 实证（Rebatchi et al. 2024、Mohayeji et al. 2025）即刊于 EMSE，本稿与先行工作的对话关系在本刊内最直接。
- 格式：Springer sn-jnl 模板（本地 TeX Live 可用，需加 mathptmx）；摘要 150–250 词；关键词 4–6 个；参考文献 author–date（sn-mathphys-ay）；单盲评审。
- AI 披露：Springer Nature 政策要求 AI 使用声明（AI Use Declaration），AI 不得列为作者；本稿声明一句通用披露（语言编辑与图件设计，数字来自冻结实验记录），数据图由脚本自冻结数据渲染，符合「数据图须源于可核验数据」要求。
- 费用：混合刊，订阅路线零费用；OA 为可选项（约 USD 2,290），不选。零费用门过。
- 分区参考：JCR Q2，IF 3.39，中科院计算机科学 2 区（2025 升级版）。

## 候选 2：Information and Software Technology（IST, Elsevier）— 备选 1

- Scope：软件开发实践改进的档案刊，实证研究可投，但刊内重心偏方法、工具与系统综述，纯阴性实证的中心性弱于 EMSE。
- 负结果接受度：无专门阴性/复制版面表述；结构化摘要强制五维（Context/Objectives/Methods/Results/Conclusion），阴性结果可写但需更强的实践含义框架。
- 格式：elsarticle；结构化摘要 ≤300 词；关键词 1–7；研究论文上限 15,000 词且每图每表计 200 词（本稿 16 图约占 3,200 词额度），篇幅压力较大；编号制参考文献。
- AI 披露：Elsevier 要求文末参考文献前设「Declaration of generative AI and AI-assisted technologies in the writing process」专节；数据可视化须在图注与方法中披露工具。
- 费用：订阅路线「No publication fee charged to authors」；OA APC USD 3,890 不选。零费用门过。
- 分区参考：JCR Q1，IF 4.65，中科院 2 区。

## 候选 3：Journal of Systems and Software（JSS, Elsevier）— 备选 2

- Scope：覆盖软件工程全域，要求文章提供实证等证据支撑；范围过宽，阴性实证的定位不如 EMSE 精准。
- 负结果接受度：接受率约 15%，竞争激烈；无阴性结果专门通道表述。另注意本项目 P5 稿曾被 JSS 桌拒（稿件级「永不回 JSS」规则仅约束 P5 本身，不约束本稿，但作为选刊风险计入排序）。
- 格式：elsarticle；摘要 ≤250 词；关键词 1–7；强制 Highlights（3–5 条，每条 ≤85 字符）。
- AI 披露：同 Elsevier 政策（文末专节声明 + 图注披露）。
- 费用：订阅路线零费用；OA APC USD 3,670 不选。零费用门过。
- 分区参考：JCR Q2，IF 3.81，中科院 2 区。

## 选定结论

**首选 EMSE**：scope 与实证定位精确契合、负结果有明确的证据型版面传统、与两篇最接近的 Dependabot 先行工作同刊对话、sn-jnl 模板本地可用、订阅零费用。备选排序：IST（1）→ JSS（2）。投稿前 7 天内须按站规复核费用、模板与 AI 政策（本核查为成稿期核查，不替代投稿前复核）。
