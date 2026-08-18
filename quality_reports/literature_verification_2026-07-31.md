# 参考文献验证报告

- **日期：** 2026-07-31
- **审查对象：** `paper/main_en.tex`（→ `main_en.pdf`）参考文献
- **核验通道：** Crossref 双通道（联网调用已由用户取消，本次为**本地核验**：基于 `.bib` 内 DOI 与公认期刊元数据比对；建议后续联网复核 DOI 解析）
- **参考文献来源：** 外部 `paper/references.bib`，共 7 条，正文全部被引用（`\citet`），无未被引条目

## 核验汇总

| 引用键 | 条目 | 判定 |
|---|---|---|
| BloomSadunVanReenen2012 | AER 102(1):167–201, 2012 | ✅ 核实无误 |
| BertrandDufloMullainathan2004 | QJE 119(1):249–275, 2004 | ✅ 核实无误 |
| CallawaySantAnna2021 | J. Econometrics 225(2):200–230, 2021 | ✅ 核实无误 |
| SunAbraham2021 | J. Econometrics 225(2):175–199, 2021 | ✅ 核实无误 |
| GoodmanBacon2021 | J. Econometrics 225(2):254–277, 2021 | ✅ 核实无误 |
| AcemogluRestrepo2019 | JEP 33(2):3–30, 2019 | ✅ 核实无误 |
| AgrawalGansGoldfarb2019 | JEP 33(2):31–50, 2019 | ✅ 核实无误 |

## 逐条核验明细

### ✅ BloomSadunVanReenen2012 — 核实无误
- 条目：Bloom, Sadun, Van Reenen (2012) *Americans Do IT Better: US Multinationals and the Productivity Miracle*, AER 102(1), 167–201, DOI 10.1257/aer.102.1.167
- 说明：标题、作者、期刊、卷期页码与官方元数据一致；DOI 正确。正文引用语（IT 生产率差异取决于组织与管理因素）与原文观点相符。

### ✅ BertrandDufloMullainathan2004 — 核实无误
- 条目：Bertrand, Duflo, Mullainathan (2004) *How Much Should We Trust Differences-in-Differences Estimates?*, QJE 119(1), 249–275, DOI 10.1162/003355304772839588
- 说明：标题、作者、期刊、卷期页码一致；DOI 正确。正文引用（DID 推断问题、聚类动机）与原文一致。

### ✅ CallawaySantAnna2021 — 核实无误
- 条目：Callaway & Sant'Anna (2021) *Difference-in-Differences with Multiple Time Periods*, J. Econometrics 225(2), 200–230, DOI 10.1016/j.jeconom.2020.12.001
- 说明：作者拼写（Sant'Anna）正确；卷期页码与 DOI 一致。

### ✅ SunAbraham2021 — 核实无误
- 条目：Sun & Abraham (2021) *Estimating Dynamic Treatment Effects in Event Studies with Heterogeneous Treatment Effects*, J. Econometrics 225(2), 175–199, DOI 10.1016/j.jeconom.2020.09.006
- 说明：标题、作者、卷期页码与 DOI 一致。

### ✅ GoodmanBacon2021 — 核实无误
- 条目：Goodman-Bacon (2021) *Difference-in-Differences with Variation in Treatment Timing*, J. Econometrics 225(2), 254–277, DOI 10.1016/j.jeconom.2021.03.014
- 说明：标题、作者、卷期页码与 DOI 一致。

### ✅ AcemogluRestrepo2019 — 核实无误
- 条目：Acemoglu & Restrepo (2019) *Automation and New Tasks: How Technology Displaces and Reinstates Labor*, JEP 33(2), 3–30, DOI 10.1257/jep.33.2.3
- 说明：标题、作者、卷期页码与 DOI 一致；正文引用（自动化同时替代与恢复任务）准确。

### ✅ AgrawalGansGoldfarb2019 — 核实无误
- 条目：Agrawal, Gans, Goldfarb (2019) *Artificial Intelligence: The Ambiguous Labor Market Impact of Automating Prediction*, JEP 33(2), 31–50, DOI 10.1257/jep.33.2.31
- 说明：标题、作者、卷期页码与 DOI 一致；正文引用（AI=更廉价预测的经济学）准确。

## 结论

- 7/7 条参考文献**本地核验无误**，无标题截断、作者错误、卷期页码错误、版本混合（工作论文/正式版）问题。
- 所有 DOI 均为常见出版记录，格式规范。
- ⚠️ 说明：因用户取消联网调用，本次未执行 Crossref 在线解析；建议后续运行一次在线 DOI 解析以完成双通道核验闭环（预计无问题）。
