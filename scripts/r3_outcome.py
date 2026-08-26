"""R3: 替换结果变量 — 把被解释变量从 log_tfp 换成 labor_productivity。

其余设定与主回归完全相同（企业+年份双向固定效应、capital_intensity、企业聚类）。
判断标准：digital 系数应仍显著为正（方向与主回归一致）；量级因单位不同不直接可比。
"""
from pathlib import Path

import pandas as pd
from linearmodels.panel import PanelOLS

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "raw" / "digital_transformation_firm_panel.csv"
OUTPUT_FILE = ROOT / "output" / "r3_labor_productivity_results.csv"

df = pd.read_csv(DATA_FILE)
df = df.set_index(["firm_id", "year"])

y = df["labor_productivity"]
x = df[["digital", "capital_intensity"]]

model = PanelOLS(y, x, entity_effects=True, time_effects=True)
res = model.fit(cov_type="clustered", cluster_entity=True)

coef = res.params["digital"]
se = res.std_errors["digital"]
t = res.tstats["digital"]
p = res.pvalues["digital"]
n = int(res.nobs)

print("=== R3 替换结果变量：labor_productivity ===")
print(f"digital 系数   = {coef:.4f}")
print(f"聚类标准误     = {se:.4f}")
print(f"t 值           = {t:.3f}")
print(f"p 值           = {p:.3e}")
print(f"样本量         = {n}")
print(f"--- 与主回归对比（log_tfp: 0.121, 显著为正）---")
print("方向一致:", "是（均为正）" if coef > 0 else "否（变号！）",
      "| 显著:", "是" if p < 0.05 else "否（不显著！）")

out = pd.DataFrame([{
    "outcome": "labor_productivity", "estimate": coef, "std_error": se,
    "t_value": t, "p_value": p, "n_obs": n,
}])
out.to_csv(OUTPUT_FILE, index=False)
print(f"\n结果已保存到 {OUTPUT_FILE}")
