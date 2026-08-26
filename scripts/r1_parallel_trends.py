"""R1: 平行趋势正式检验 — 事件研究回归 + 处理前系数联合 F 检验。

方法：
1) 造事件研究虚拟变量（处理组 × 相对年份 -4..4，丢掉基准年 -1）
2) PanelOLS 双向固定效应（企业+年份），聚类到企业
3) 对处理前各期（-4,-3,-2）系数做联合 F 检验：H0 为它们全等于 0
   → p 大（>0.05）通过平行趋势；p 小（<0.05）平行趋势被破坏
"""
from pathlib import Path

import pandas as pd
from linearmodels.panel import PanelOLS

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "raw" / "digital_transformation_firm_panel.csv"
OUTPUT_FILE = ROOT / "output" / "r1_event_study_results.csv"

df = pd.read_csv(DATA_FILE)

# 1. 事件研究虚拟变量：处理组 × 相对年份；丢掉基准年 -1（2019）
for k in range(-4, 5):
    if k == -1:
        continue
    name = f"event_m{abs(k)}" if k < 0 else f"event_p{k}"
    df[name] = ((df["treated"] == 1) & (df["relative_year"] == k)).astype(int)

pre_vars = ["event_m4", "event_m3", "event_m2"]
event_vars = pre_vars + ["event_p0", "event_p1", "event_p2", "event_p3", "event_p4"]

# 2. 面板回归：企业FE + 年份FE + 企业聚类
d = df.set_index(["firm_id", "year"])
y = d["log_tfp"]
x = d[event_vars + ["capital_intensity"]]

model = PanelOLS(y, x, entity_effects=True, time_effects=True)
res = model.fit(cov_type="clustered", cluster_entity=True)

# 3. 汇报各期系数
rows = []
for v in event_vars:
    rows.append({
        "term": v, "estimate": res.params[v], "std_error": res.std_errors[v],
        "t_value": res.tstats[v], "p_value": res.pvalues[v],
    })
    print(f"{v:>10}: coef={res.params[v]:.4f}  se={res.std_errors[v]:.4f}  "
          f"t={res.tstats[v]:.2f}  p={res.pvalues[v]:.3f}")

# 4. 联合 F 检验：event_m4 = event_m3 = event_m2 = 0（用显式约束矩阵）
import numpy as np

names = res.params.index
k = len(names)
r = np.zeros((len(pre_vars), k))
for i, v in enumerate(pre_vars):
    r[i, names.get_loc(v)] = 1.0
f_test = res.wald_test(r)  # 默认原假设：约束值 = 0
print("\n=== 处理前系数联合 F 检验（平行趋势正式检验）===")
print(f"F = {f_test.stat:.3f}   p = {f_test.pval:.4f}")
print("结论:", "通过（处理前系数联合不显著，平行趋势成立）"
      if f_test.pval > 0.05 else "未通过（处理前就在分化，平行趋势被破坏）")

# 5. 保存结果
out = pd.DataFrame(rows)
out.to_csv(OUTPUT_FILE, index=False)
print(f"\n结果已保存到 {OUTPUT_FILE}")
