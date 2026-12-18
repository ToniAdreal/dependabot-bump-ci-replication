# ASE 线 LITERATURE_CHECK（参考文献逐条核真）

- 核验日期：2026-12-18；核验脚本：`scripts/lit_verify.py`（修复轮记录于 `data/lit_verify_stdout.log` 与本文件注记）
- 结果：候选 59 条，已核实 **59 条**（≥45 门槛过线）；未核实 0 条。下表仅列已核实条目；原始核验记录 `data/lit_verified.json`。
- 核验标准：DOI 在 Crossref 解析且返回题名与预期题名片段一致（大小写不敏感；Backstabber 条目做弯引号归一）；arXiv 条目核 arXiv abs 页 citation_title。核不到的一律不计入，本轮无此情形。
- 修复轮说明：首轮 53/58；5 条未核实经逐条修复后全过（Munaiah DOI 更正为 10.1007/s10664-017-9512-6；Mujahid 改 JSS 版 10.1016/j.jss.2022.111588；Dependency-Induced Waste 复核通过；Backstabber 弯引号归一；重复的 semver adherence 槽位替换为 Kula et al. 并新增 PHANTOM 一条）。

## Dependabot与依赖更新机器人

用途：直接近作：本研究与之区别在版本更新 CI 结局与跃升剂量反应（见 SCOPING §3 C1）

1. Mirhosseini Samim; Parnin Chris (2017). Can automated pull requests encourage software developers to upgrade out-of-date dependencies?. *2017 32nd IEEE/ACM International Conference on Automated Software Engineering (ASE)*, 84-94. DOI: 10.1109/ase.2017.8115621 ｜ 核验：Crossref API per-DOI
2. Mohayeji Hamid; Agaronian Andrei; Constantinou Eleni; Zannone Nicola; Serebrenik Alexander (2023). Investigating the Resolution of Vulnerable Dependencies with Dependabot Security Updates. *2023 IEEE/ACM 20th International Conference on Mining Software Repositories (MSR)*, 234-246. DOI: 10.1109/msr59073.2023.00042 ｜ 核验：Crossref API per-DOI
3. Alfadel Mahmoud; Costa Diego Elias; Shihab Emad; Mkhallalati Mouafak (2021). On the Use of Dependabot Security Pull Requests. *2021 IEEE/ACM 18th International Conference on Mining Software Repositories (MSR)*, 254-265. DOI: 10.1109/msr52588.2021.00037 ｜ 核验：Crossref API per-DOI
4. Rebatchi Hocine; Bissyandé Tégawendé F.; Moha Naouel (2024). Dependabot and security pull requests: large empirical study. *Empirical Software Engineering*, 29. DOI: 10.1007/s10664-024-10523-y ｜ 核验：Crossref API per-DOI
5. Mohayeji Hamid; Agaronian Andrei; Constantinou Eleni; Zannone Nicola; Serebrenik Alexander (2025). Securing dependencies: A comprehensive study of Dependabot’s impact on vulnerability mitigation. *Empirical Software Engineering*, 30. DOI: 10.1007/s10664-025-10638-w ｜ 核验：Crossref API per-DOI

## 依赖风险与供应链

用途：依赖风险背景：漏洞传播、供应链攻击与更新动机

6. Decan Alexandre; Mens Tom; Constantinou Eleni (2018). On the impact of security vulnerabilities in the npm package dependency network. *Proceedings of the 15th International Conference on Mining Software Repositories*, 181-191. DOI: 10.1145/3196398.3196401 ｜ 核验：Crossref API per-DOI
7. Pashchenko Ivan; Vu Duc-Ly; Massacci Fabio (2020). A Qualitative Study of Dependency Management and Its Security Implications. *Proceedings of the 2020 ACM SIGSAC Conference on Computer and Communications Security*, 1513-1531. DOI: 10.1145/3372297.3417232 ｜ 核验：Crossref API per-DOI
8. Prana Gede Artha Azriadi; Sharma Abhishek; Shar Lwin Khin; Foo Darius; Santosa Andrew E.; Sharma Asankhaya; Lo David (2021). Out of sight, out of mind? How vulnerable dependencies affect open-source projects. *Empirical Software Engineering*, 26. DOI: 10.1007/s10664-021-09959-3 ｜ 核验：Crossref API per-DOI
9. Soto-Valero César; Durieux Thomas; Baudry Benoit (2021). A longitudinal analysis of bloated Java dependencies. *Proceedings of the 29th ACM Joint Meeting on European Software Engineering Conference and Symposium on the Foundations of Software Engineering*, 1021-1031. DOI: 10.1145/3468264.3468589 ｜ 核验：Crossref API per-DOI
10. Mujahid Suhaib; Abdalkareem Rabe; Shihab Emad (2023). What are the characteristics of highly-selected packages? A case study on the npm ecosystem. *Journal of Systems and Software*, 198, 111588. DOI: 10.1016/j.jss.2022.111588 ｜ 核验：Crossref API per-DOI (repair pass)
11. Wang Ying; Chen Bihuan; Huang Kaifeng; Shi Bowen; Xu Congying; Peng Xin; Wu Yijian; Liu Yang (2020). An Empirical Study of Usages, Updates and Risks of Third-Party Libraries in Java Projects. *2020 IEEE International Conference on Software Maintenance and Evolution (ICSME)*, 35-45. DOI: 10.1109/icsme46990.2020.00014 ｜ 核验：Crossref API bibliographic query + title match
12. Garrett Kalil; Ferreira Gabriel; Jia Limin; Sunshine Joshua; Kastner Christian (2019). Detecting Suspicious Package Updates. *2019 IEEE/ACM 41st International Conference on Software Engineering: New Ideas and Emerging Results (ICSE-NIER)*, 13-16. DOI: 10.1109/icse-nier.2019.00012 ｜ 核验：Crossref API per-DOI
13. Imtiaz Nasif; Khanom Aniqa; Williams Laurie (2023). Open or Sneaky? Fast or Slow? Light or Heavy?: Investigating Security Releases of Open Source Packages. *IEEE Transactions on Software Engineering*, 49, 1540-1560. DOI: 10.1109/tse.2022.3181010 ｜ 核验：Crossref API bibliographic query + title match
14. Canfora Gerardo; Di Sorbo Andrea; Forootani Sara; Pirozzi Antonio; Visaggio Corrado Aaron (2020). Investigating the vulnerability fixing process in OSS projects: Peculiarities and challenges. *Computers &amp; Security*, 99, 102067. DOI: 10.1016/j.cose.2020.102067 ｜ 核验：Crossref API bibliographic query + title match
15. Ohm Marc; Plate Henrik; Sykosch Arnold; Meier Michael (2020). Backstabber’s Knife Collection: A Review of Open Source Software Supply Chain Attacks. *Lecture Notes in Computer Science*, 23-43. DOI: 10.1007/978-3-030-52683-2_2 ｜ 核验：Crossref API per-DOI (repair pass)
16. Ladisa, Piergiorgio; Plate, Henrik; Martinez, Matias; Barais, Olivier (2022). Taxonomy of Attacks on Open-Source Software Supply Chains. *arXiv*. DOI: arXiv:2204.04008 ｜ 核验：arXiv abs page
17. Duan, Ruian; Alrawi, Omar; Kasturi, Ranjita Pai; Elder, Ryan; Saltaformaggio, Brendan; Lee, Wenke (2020). Towards Measuring Supply Chain Attacks on Package Managers for Interpreted Languages. *arXiv*. DOI: arXiv:2002.01139 ｜ 核验：arXiv abs page

## PR挖掘方法

用途：方法学依据：GitHub 挖掘效度与项目策展

18. Gousios Georgios; Pinzger Martin; Deursen Arie van (2014). An exploratory study of the pull-based software development model. *Proceedings of the 36th International Conference on Software Engineering*, 345-355. DOI: 10.1145/2568225.2568260 ｜ 核验：Crossref API per-DOI
19. Kalliamvakou Eirini; Gousios Georgios; Blincoe Kelly; Singer Leif; German Daniel M.; Damian Daniela (2014). The promises and perils of mining GitHub. *Proceedings of the 11th Working Conference on Mining Software Repositories*, 92-101. DOI: 10.1145/2597073.2597074 ｜ 核验：Crossref API per-DOI
20. Munaiah Nuthan; Kroh Steven; Cabrey Craig; Nagappan Meiyappan (2017). Curating GitHub for engineered software projects. *Empirical Software Engineering*, 22, 3219-3253. DOI: 10.1007/s10664-017-9512-6 ｜ 核验：Crossref API per-DOI (repair pass)
21. Gousios Georgios; Zaidman Andy (2014). A dataset for pull-based development research. *Proceedings of the 11th Working Conference on Mining Software Repositories*, 368-371. DOI: 10.1145/2597073.2597122 ｜ 核验：Crossref API per-DOI
22. Pickerill Peter; Jungen Heiko Joshua; Ochodek Mirosław; Maćkowiak Michał; Staron Miroslaw (2020). PHANTOM: Curating GitHub for engineered software projects using time-series clustering. *Empirical Software Engineering*, 25, 2897-2929. DOI: 10.1007/s10664-020-09825-8 ｜ 核验：Crossref API per-DOI (repair pass addition)

## 软件机器人实证

用途：机器人 PR 接受与干扰的实证背景

23. Wessel Mairieli; de Souza Bruno Mendes; Steinmacher Igor; Wiese Igor S.; Polato Ivanilton; Chaves Ana Paula; Gerosa Marco A. (2018). The Power of Bots. *Proceedings of the ACM on Human-Computer Interaction*, 2, 1-19. DOI: 10.1145/3274451 ｜ 核验：Crossref API per-DOI
24. Dey Tapajit; Mousavi Sara; Ponce Eduardo; Fry Tanner; Vasilescu Bogdan; Filippova Anna; Mockus Audris (2020). Detecting and Characterizing Bots that Commit Code. *Proceedings of the 17th International Conference on Mining Software Repositories*, 209-219. DOI: 10.1145/3379597.3387478 ｜ 核验：Crossref API per-DOI
25. Erlenhov Linda; Gomes de Oliveira Neto Francisco; Scandariato Riccardo; Leitner Philipp (2019). Current and Future Bots in Software Development. *2019 IEEE/ACM 1st International Workshop on Bots in Software Engineering (BotSE)*, 7-11. DOI: 10.1109/botse.2019.00009 ｜ 核验：Crossref API per-DOI
26. Wessel Mairieli; Wiese Igor; Steinmacher Igor; Gerosa Marco Aurelio (2021). Don't Disturb Me: Challenges of Interacting with Software Bots on Open Source Software Projects. *Proceedings of the ACM on Human-Computer Interaction*, 5, 1-21. DOI: 10.1145/3476042 ｜ 核验：Crossref API per-DOI
27. Santhanam Sivasurya; Hecking Tobias; Schreiber Andreas; Wagner Stefan (2022). Bots in software engineering: a systematic mapping study. *PeerJ Computer Science*, 8, e866. DOI: 10.7717/peerj-cs.866 ｜ 核验：Crossref API per-DOI
28. Wessel Mairieli; Steinmacher Igor (2020). The Inconvenient Side of Software Bots on Pull Requests. *Proceedings of the IEEE/ACM 42nd International Conference on Software Engineering Workshops*, 51-55. DOI: 10.1145/3387940.3391504 ｜ 核验：Crossref API bibliographic query + title match

## CI与构建失败

用途：CI 结局测量背景：构建失败预测与无关失败

29. Hassan Foyzul (2019). Tackling Build Failures in Continuous Integration. *2019 34th IEEE/ACM International Conference on Automated Software Engineering (ASE)*, 1242-1245. DOI: 10.1109/ase.2019.00150 ｜ 核验：Crossref API per-DOI
30. Hassan Foyzul; Wang Xiaoyin (2017). Change-Aware Build Prediction Model for Stall Avoidance in Continuous Integration. *2017 ACM/IEEE International Symposium on Empirical Software Engineering and Measurement (ESEM)*, 157-162. DOI: 10.1109/esem.2017.23 ｜ 核验：Crossref API per-DOI
31. Weeraddana Nimmi Rashinika; Alfadel Mahmoud; McIntosh Shane (2024). Dependency-Induced Waste in Continuous Integration: An Empirical Study of Unused Dependencies in the npm Ecosystem. *Proceedings of the ACM on Software Engineering*, 1, 2632-2655. DOI: 10.1145/3660823 ｜ 核验：Crossref API per-DOI (repair pass)
32. Saidani Islem; Ouni Ali; Mkaouer Mohamed Wiem (2022). Improving the prediction of continuous integration build failures using deep learning. *Automated Software Engineering*, 29. DOI: 10.1007/s10515-021-00319-5 ｜ 核验：Crossref API per-DOI
33. Huang Yonghui Andie; da Costa Daniel Alencar; Dick Grant; El Mezouar Mariam; Xiao Liwen (2026). Is this build failure related to my patch? An empirical study of unrelated build failures in continuous integration. *Empirical Software Engineering*, 31. DOI: 10.1007/s10664-026-10874-8 ｜ 核验：Crossref API per-DOI
34. Orellana Gerardo; Laghari Gulsher; Murgia Alessandro; Demeyer Serge (2017). On the Differences between Unit and Integration Testing in the TravisTorrent Dataset. *2017 IEEE/ACM 14th International Conference on Mining Software Repositories (MSR)*, 451-454. DOI: 10.1109/msr.2017.25 ｜ 核验：Crossref API bibliographic query + title match

## PR接受与审查

用途：结局解释背景：PR 接受因素与审查实践

35. Weißgerber Peter; Neu Daniel; Diehl Stephan (2008). Small patches get in!. *Proceedings of the 2008 international working conference on Mining software repositories*, 67-76. DOI: 10.1145/1370750.1370767 ｜ 核验：Crossref API per-DOI
36. Rigby Peter C.; Bird Christian (2013). Convergent contemporary software peer review practices. *Proceedings of the 2013 9th Joint Meeting on Foundations of Software Engineering*, 202-212. DOI: 10.1145/2491411.2491444 ｜ 核验：Crossref API per-DOI
37. Kononenko Oleksii; Rose Tresa; Baysal Olga; Godfrey Michael; Theisen Dennis; de Water Bart (2018). Studying pull request merges. *Proceedings of the 40th International Conference on Software Engineering: Software Engineering in Practice*, 124-133. DOI: 10.1145/3183519.3183542 ｜ 核验：Crossref API per-DOI
38. Soares Daricélio Moreira; de Lima Júnior Manoel Limeira; Murta Leonardo; Plastino Alexandre (2015). Acceptance factors of pull requests in open-source projects. *Proceedings of the 30th Annual ACM Symposium on Applied Computing*, 1541-1546. DOI: 10.1145/2695664.2695856 ｜ 核验：Crossref API per-DOI

## 语义版本与破坏性变更

用途：跃升类型语义依据：semver 承诺与实际破损的偏离

39. Zhang Lyuye; Liu Chengwei; Xu Zhengzi; Chen Sen; Fan Lingling; Chen Bihuan; Liu Yang (2022). Has My Release Disobeyed Semantic Versioning? Static Detection Based on Semantic Differencing. *Proceedings of the 37th IEEE/ACM International Conference on Automated Software Engineering*, 1-12. DOI: 10.1145/3551349.3556956 ｜ 核验：Crossref API per-DOI
40. Ochoa Lina; Degueule Thomas; Falleri Jean-Rémy; Vinju Jurgen (2022). Breaking bad? Semantic versioning and impact of breaking changes in Maven Central. *Empirical Software Engineering*, 27. DOI: 10.1007/s10664-021-10052-y ｜ 核验：Crossref API per-DOI
41. Raemaekers S.; van Deursen A.; Visser J. (2017). Semantic versioning and impact of breaking changes in the Maven repository. *Journal of Systems and Software*, 129, 140-158. DOI: 10.1016/j.jss.2016.04.008 ｜ 核验：Crossref API per-DOI
42. Raemaekers Steven; van Deursen Arie; Visser Joost (2014). Semantic Versioning versus Breaking Changes: A Study of the Maven Repository. *2014 IEEE 14th International Working Conference on Source Code Analysis and Manipulation*, 215-224. DOI: 10.1109/scam.2014.30 ｜ 核验：Crossref API per-DOI
43. Li Wenke; Wu Feng; Fu Cai; Zhou Fan (2023). A Large-Scale Empirical Study on Semantic Versioning in Golang Ecosystem. *2023 38th IEEE/ACM International Conference on Automated Software Engineering (ASE)*, 1604-1614. DOI: 10.1109/ase56229.2023.00140 ｜ 核验：Crossref API per-DOI
44. Bogart Chris; Kästner Christian; Herbsleb James; Thung Ferdian (2021). When and How to Make Breaking Changes. *ACM Transactions on Software Engineering and Methodology*, 30, 1-56. DOI: 10.1145/3447245 ｜ 核验：Crossref API bibliographic query + title match
45. Kula Raula Gaikovina; German Daniel M.; Ouni Ali; Ishio Takashi; Inoue Katsuro (2017). Do developers update their library dependencies?. *Empirical Software Engineering*, 23, 384-417. DOI: 10.1007/s10664-017-9521-5 ｜ 核验：Crossref API bibliographic query + title match (repair pass, replaces duplicate)

## ASE刊近作

用途：目标刊近作定位：主题分布与专刊方向（SCOPING §2）

46. Liu Bo; Jiang Yanjie; Zhang Yuxia; Niu Nan; Li Guangjie; Liu Hui (2025). Exploring the potential of general purpose LLMs in automated software refactoring: an empirical study. *Automated Software Engineering*, 32. DOI: 10.1007/s10515-025-00500-0 ｜ 核验：Crossref API per-DOI
47. Li Yingling; Cai Muxin; Chen Junjie; Xu Yang; Huang Lei; Li Jianping (2025). Context-aware prompting for LLM-based program repair. *Automated Software Engineering*, 32. DOI: 10.1007/s10515-025-00512-w ｜ 核验：Crossref API per-DOI
48. Wang Yanlin; Zhong Wanjun; Huang Yanxian; Shi Ensheng; Yang Min; Chen Jiachi; Li Hui; Ma Yuchi (2025). Agents in software engineering: survey, landscape, and vision. *Automated Software Engineering*, 32. DOI: 10.1007/s10515-025-00544-2 ｜ 核验：Crossref API per-DOI
49. Cao Jialun; Li Meiziniu; Wen Ming; Cheung Shing-Chi (2025). A study on prompt design, advantages and limitations of ChatGPT for deep learning program repair. *Automated Software Engineering*, 32. DOI: 10.1007/s10515-025-00492-x ｜ 核验：Crossref API per-DOI
50. Mazkatli Manar; Monschein David; Armbruster Martin; Heinrich Robert; Koziolek Anne (2025). Continuous integration of architectural performance models with parametric dependencies – the CIPM approach. *Automated Software Engineering*, 32. DOI: 10.1007/s10515-025-00521-9 ｜ 核验：Crossref API per-DOI
51. Dakhama Aidan; Even-Mendoza Karine; Langdon W. B; Menéndez Héctor D.; Petke Justyna (2025). Enhancing search-based testing with LLMs for finding bugs in system simulators. *Automated Software Engineering*, 32. DOI: 10.1007/s10515-025-00531-7 ｜ 核验：Crossref API per-DOI
52. Yan Hong; Sun Zongquan (2026). Qualifying AI software quality evaluators: a measurement systems analysis protocol for LLM code review and automated quality gates. *Automated Software Engineering*, 34. DOI: 10.1007/s10515-026-00701-1 ｜ 核验：Crossref API per-DOI
53. Yılmaz Emre Can; Oktaş Recai (2026). Configuration-sensitive evaluation of cross-project defect prediction under strict target isolation: Evidence from a go benchmark. *Automated Software Engineering*, 33. DOI: 10.1007/s10515-026-00691-0 ｜ 核验：Crossref API per-DOI
54. Bisceglia Nunzio Marco; Marzella Michael; Lazzari Daniele; Minervini Marcello; Formica Federico; Gargantini Angelo; Menghi Claudio; Bombarda Andrea (2026). Test case generation with Hecate: to infinity and beyond!. *Automated Software Engineering*, 34. DOI: 10.1007/s10515-026-00718-6 ｜ 核验：Crossref API per-DOI
55. Wang Yanlin; Huang Yanxian; Xu Sida; Shi Ensheng; Chen Jiachi; Zhong Wanjun; Zheng Zibin (2026). CodeCritic: towards effective code quality evaluation with large language models. *Automated Software Engineering*, 33. DOI: 10.1007/s10515-026-00632-x ｜ 核验：Crossref API per-DOI
56. Kotti Zoe; Dritsa Konstantina; Spinellis Diomidis; Louridas Panos (2026). The fools are certain; the wise are doubtful: Exploring LLM confidence in code completion. *Automated Software Engineering*, 33. DOI: 10.1007/s10515-026-00683-0 ｜ 核验：Crossref API per-DOI
57. Chenail-Larcher Zacharie; Mahmoudi Brahim; Moha Naouel; Stiévenart Quentin; Avellaneda Florent (2026). LLM Code Smells: A Taxonomy and Detection Approach. *Automated Software Engineering*, 34. DOI: 10.1007/s10515-026-00710-0 ｜ 核验：Crossref API per-DOI
58. Najmi Alaa; El-dosuky Mohamed (2026). An implemented and empirically evaluated framework for automated early detection and prevention of defects in software engineering. *Automated Software Engineering*, 34. DOI: 10.1007/s10515-026-00703-z ｜ 核验：Crossref API per-DOI

## 测试不确定性对照

用途：对照：flaky 修复赛道拥挤度（候选 C4 淘汰依据）

59. Li, Chengpeng; Behrang, Farnaz; Shi, August; Liu, Peng (2025). FlakyGuard: Automatically Fixing Flaky Tests at Industry Scale. *arXiv*. DOI: arXiv:2511.14002 ｜ 核验：arXiv abs page

## 与本研究主张的去重声明

- Alfadel et al. (2021) 与 EMSE 两篇 Dependabot 实证研究安全更新的合并接受与漏洞缓解；本研究研究 2026 年版本更新的 CI 失败与跃升类型剂量反应，结局、时期、机制对比均不同（详见 SCOPING §3 C1）。
- ASE 刊近作条目用于刊内定位：2025–2026 年 230 篇中 CI/依赖自动化仅 4 篇且无依赖更新 CI 结局研究（SCOPING §2，Crossref 全量编码）。
- 本批其他 7 线与已投稿 10 篇的去重见 SCOPING §4 选题门表。
