# Prompt：复现主回归（Part A 第一步）

> 对应作业 2.2 节。四要素：**目标 / 边界 / 验证 / 汇报**。

## 【目标】
用 `data/raw/digital_transformation_firm_panel.csv` 复现主回归，估计"数字化转型对全要素生产率（log_tfp）的影响"：

$$
\log TFP_{it} = \alpha_i + \lambda_t + \tau\, Digital_{it} + \beta_1 CapInt_{it} + \beta_2 Export_{it} + \beta_3 SOE_{it} + \varepsilon_{it}
$$

- 固定效应：企业固定效应 `C(firm_id)` + 年份固定效应 `C(year)`
- 控制变量：`capital_intensity`、`export_share`、`soe`
- 聚类标准误：企业层面（`cov_type="cluster", groups=firm_id`）
- 目标：确认基线系数 `digital` 与已有 `output/stata_did_results.csv`（≈0.121）一致。

## 【边界】
- 这是**合成数据**演示，结果不能解释为真实企业数字化转型的因果证据。
- 不要虚构文献；只读 `data/`，不修改原始数据。
- 不要改动 `output/` 里已有的 Stata 结果文件。

## 【验证】
- 输出应包含：`digital` 的**系数、聚类标准误、t 值、p 值、样本量（应=3240）**。
- 系数符号应为正、量级约 0.12；若偏离较大或符号异常，请说明可能原因。
- 复现结果写入 `output/python_did_results.csv`（不覆盖已有 Stata 文件）。

## 【汇报】
汇报：系数、标准误、显著性、样本量；并与 `stata_did_results.csv` 对比，说明是否一致；给出你的观察（是否符合预期、有无问题）。
