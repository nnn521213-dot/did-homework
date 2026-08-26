"""R4-R7 批量稳健性检验（一个脚本跑完四种）。

统一估计器：双向固定效应（企业+年份）= 组内变换，然后 OLS 取系数，
聚类稳健标准误（CR1）手动实现，可自由指定聚类层级（企业/行业/地区/二维）。

R4 改变控制变量：不加 / 基线 / 加 firm_size
R5 改变聚类层级：行业 / 地区 / 二维(企业+年份)
R6 极端值处理：log_tfp 1%/99% winsorize 后重跑
R7 样本调整：删电子行业 / 删上下5%企业 / 缩窗2018-2022
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "raw" / "digital_transformation_firm_panel.csv"
OUTPUT_FILE = ROOT / "output" / "r4_r7_summary.csv"

df = pd.read_csv(DATA_FILE)

# ---- 双向固定效应 = 组内变换（基于子样本自身分组）----
def within(s, d):
    return (s - s.groupby(d["firm_id"]).transform("mean")
              - s.groupby(d["year"]).transform("mean") + s.mean())

# ---- 聚类稳健标准误（CR1），支持单层/二维 ----
def cluster_se(y_dm, X, clusters):
    beta = np.linalg.lstsq(X, y_dm, rcond=None)[0]
    u = y_dm - X @ beta
    N, K = X.shape
    XpXi = np.linalg.inv(X.T @ X)
    def vc(g):
        meat = np.zeros((K, K))
        for gv in np.unique(g):
            idx = g == gv
            Xg, ug = X[idx], u[idx]
            meat += (Xg.T @ ug) @ (ug @ Xg)
        G = np.unique(g).size
        adj = (G / (G - 1)) * ((N - 1) / (N - K))
        return adj * (XpXi @ meat @ XpXi)
    if len(clusters) == 1:
        V = vc(clusters[0])
    else:
        g1, g2 = clusters
        g12 = np.arange(N)          # 平衡面板下 (firm, year) 交互相 = 每个观测
        V = vc(g1) + vc(g2) - vc(g12)
    return float(np.sqrt(V[0, 0]))

# ---- 跑一个 DID：返回 (digital系数, 聚类SE, 样本量) ----
def run_did(sub, xcols, clusters):
    y_dm = within(sub["log_tfp"], sub)
    X = np.column_stack([within(sub[c], sub) for c in xcols])
    beta = np.linalg.lstsq(X, y_dm, rcond=None)[0]
    se = cluster_se(y_dm, X, clusters) if clusters is not None else None
    return beta[0], se, len(sub)

results = []

# ---- 基线（sanity check）：应≈0.121 / 0.0047 ----
firm_g = df["firm_id"].to_numpy()
coef0, se0, n0 = run_did(df, ["digital", "capital_intensity"], [firm_g])
print(f"[sanity] 基线 digital={coef0:.4f}  se(firm)={se0:.4f}  n={n0}（应≈0.1209/0.0047）")

# ---- R4 改变控制变量 ----
for label, cols in [("R4a 无控制变量", ["digital"]),
                    ("R4b 基线(含capital_intensity)", ["digital", "capital_intensity"]),
                    ("R4c 加firm_size", ["digital", "capital_intensity", "firm_size"])]:
    c, s, n = run_did(df, cols, [firm_g])
    results.append({"check": label, "estimate": c, "std_error": s, "n_obs": n})
    print(f"{label}: digital={c:.4f}  se={s:.4f}")

# ---- R5 改变聚类层级（固定系数，换标准误）----
ind_g = df["industry"].astype("category").cat.codes.to_numpy()
prov_g = df["province"].astype("category").cat.codes.to_numpy()
year_g = df["year"].to_numpy()
y_dm0 = within(df["log_tfp"], df)
X0 = np.column_stack([within(df["digital"], df), within(df["capital_intensity"], df)])
for label, cl in [("R5a 聚类到行业", [ind_g]),
                  ("R5b 聚类到地区", [prov_g]),
                  ("R5c 二维(企业+年份)", [firm_g, year_g])]:
    s = cluster_se(y_dm0, X0, cl)
    results.append({"check": label, "estimate": coef0, "std_error": s, "n_obs": n0})
    print(f"{label}: digital={coef0:.4f}  se={s:.4f}  t={coef0/s:.2f}")

# ---- R6 极端值处理：winsorize log_tfp（1%/99%）----
lo, hi = df["log_tfp"].quantile(0.01), df["log_tfp"].quantile(0.99)
dfw = df.copy()
dfw["log_tfp"] = dfw["log_tfp"].clip(lo, hi)
coef6, se6, n6 = run_did(dfw, ["digital", "capital_intensity"], [dfw["firm_id"].to_numpy()])
results.append({"check": "R6 缩尾1%", "estimate": coef6, "std_error": se6, "n_obs": n6})
print(f"R6 缩尾1%: digital={coef6:.4f}  se={se6:.4f}  n={n6}")

# ---- R7 样本调整 ----
sub1 = df[df["industry"] != "electronics"]                       # 删电子行业
firm_mean = df.groupby("firm_id")["log_tfp"].mean()
keep = firm_mean.between(firm_mean.quantile(0.05), firm_mean.quantile(0.95))
sub2 = df[df["firm_id"].isin(keep[keep].index)]                  # 删上下5%企业
sub3 = df[df["year"].between(2018, 2022)]                        # 缩窗 2018-2022

for label, sub in [("R7a 删电子行业", sub1), ("R7b 删上下5%企业", sub2), ("R7c 缩窗2018-2022", sub3)]:
    g = sub["firm_id"].to_numpy()
    c, s, n = run_did(sub, ["digital", "capital_intensity"], [g])
    results.append({"check": label, "estimate": c, "std_error": s, "n_obs": n})
    print(f"{label}: digital={c:.4f}  se={s:.4f}  n={n}")

# ---- 保存 ----
out = pd.DataFrame(results)
out.to_csv(OUTPUT_FILE, index=False)
print(f"\n汇总已保存到 {OUTPUT_FILE}")
