"""复现主回归（Part A 第二步）— 使用 linearmodels PanelOLS。

为什么用 PanelOLS？
- statsmodels 0.14.6 在 pandas 3.0 下 cov_type='cluster' 返回 NaN（兼容 bug）。
- PanelOLS 内置企业固定效应 + 年份固定效应 + 企业层面聚类标准误，
  结果应与 Stata（reghdfe / xtreg, cluster(firm_id)）一致。

目标：digital 系数 ≈ 0.121，聚类标准误 ≈ 0.0047，t ≈ 25.6（对照 output/stata_did_results.csv）。
"""
from pathlib import Path

import pandas as pd
from linearmodels.panel import PanelOLS

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "raw" / "digital_transformation_firm_panel.csv"
OUTPUT_FILE = ROOT / "output" / "python_did_results.csv"

# 1. 读数据，设置面板索引（企业 × 年份）
df = pd.read_csv(DATA_FILE)
df = df.set_index(["firm_id", "year"])

# 2. 设定主回归：log_tfp ~ digital + 控制变量，企业FE + 年份FE，聚类到企业
# 注意：soe（是否国企）与 export_share（出口占比）在时间上不随企业变化，
# 会被企业固定效应完全吸收（与 Stata 的 reghdfe/xtreg 行为一致），
# 因此这里显式只放入会变化的 digital 与 capital_intensity。
y = df["log_tfp"]
x = df[["digital", "capital_intensity"]]

model = PanelOLS(y, x, entity_effects=True, time_effects=True)
result = model.fit(cov_type="clustered", cluster_entity=True)

# 3. 提取 digital 系数结果
coef = result.params["digital"]
se = result.std_errors["digital"]
t = result.tstats["digital"]
p = result.pvalues["digital"]
n = int(result.nobs)

print(f"digital 系数     = {coef:.6f}")
print(f"聚类标准误       = {se:.6f}")
print(f"t 值             = {t:.3f}")
print(f"p 值             = {p:.3e}")
print(f"样本量           = {n}")
print(f"--- Stata 对照: 0.1209 / 0.0047 / t=25.60 / n=3240 ---")

# 4. 保存结果
out = pd.DataFrame(
    [{"term": "digital", "estimate": coef, "std_error_cluster_firm": se,
      "t_value": t, "p_value": p, "n_obs": n}]
)
out.to_csv(OUTPUT_FILE, index=False)
print(f"\n结果已保存到 {OUTPUT_FILE}")
