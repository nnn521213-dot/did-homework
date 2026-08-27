"""T1-T4 主题特定稳健性检验。

T1 数字化强度：digital × 标准化 managerial_capability（连续强度替代 0/1）
T2 异质性：按 行业(电子/纺织)、所有制(SOE/非SOE)、规模(中位上下) 分组回归
T3 机制互补性：digital × managerial_capability 交互项
T4 排除竞争性解释：吸收 行业×年份 固定效应（行业共同冲击）

统一估计器：双向固定效应=组内变换 + 手动 CR1 聚类（企业）。
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "raw" / "digital_transformation_firm_panel.csv"

df = pd.read_csv(DATA_FILE)

def within(s, d, by1, by2):
    # by2 若是列表（如 ["industry","year"]），合并成一个一维键再分组
    key2 = (d[by2[0]].astype(str) + "_" + d[by2[1]].astype(str)
            if isinstance(by2, list) else d[by2])
    return (s - s.groupby(d[by1]).transform("mean")
              - s.groupby(key2).transform("mean") + s.mean())

def run(sub, xcols, by1="firm_id", by2="year"):
    """双向固定效应回归，返回 (系数向量, 标准误向量, 样本量)。聚类到企业。"""
    y_dm = within(sub["log_tfp"], sub, by1, by2)
    X = np.column_stack([within(sub[c], sub, by1, by2) for c in xcols])
    beta = np.linalg.lstsq(X, y_dm, rcond=None)[0]
    u = y_dm - X @ beta
    N, K = X.shape
    XpXi = np.linalg.inv(X.T @ X)
    g = sub["firm_id"].to_numpy()
    meat = np.zeros((K, K))
    for gv in np.unique(g):
        idx = g == gv
        Xg, ug = X[idx], u[idx]
        meat += (Xg.T @ ug) @ (ug @ Xg)
    G = np.unique(g).size
    adj = (G / (G - 1)) * ((N - 1) / (N - K))
    se = np.sqrt(np.diag(adj * (XpXi @ meat @ XpXi)))
    return beta, se, len(sub)

# sanity check：主回归应≈0.1209 / 0.0047
b, s, n = run(df, ["digital", "capital_intensity"])
print(f"[sanity] digital={b[0]:.4f} se={s[0]:.4f} n={n}（应≈0.1209/0.0047）")

# ---- T1 数字化强度 ----
print("\n=== T1 数字化强度（digital × 标准化 managerial_capability）===")
df["digital_intensity"] = df["digital"] * df["managerial_capability"]
b, s, n = run(df, ["digital_intensity", "capital_intensity"])
print(f"digital_intensity 系数={b[0]:.4f} se={s[0]:.4f} t={b[0]/s[0]:.2f} n={n}")

# ---- T2 异质性 ----
print("\n=== T2 异质性（分组回归 digital 系数）===")
for lbl, sub in [("electronics 电子", df[df["industry"] == "electronics"]),
                 ("textile 纺织", df[df["industry"] == "textile"])]:
    b, s, n = run(sub, ["digital", "capital_intensity"])
    print(f"  {lbl}: digital={b[0]:.4f} se={s[0]:.4f} t={b[0]/s[0]:.2f} n={n}")
for lbl, sub in [("SOE 国企", df[df["soe"] == 1]), ("非SOE 民企", df[df["soe"] == 0])]:
    b, s, n = run(sub, ["digital", "capital_intensity"])
    print(f"  {lbl}: digital={b[0]:.4f} se={s[0]:.4f} t={b[0]/s[0]:.2f} n={n}")
med = df["firm_size"].median()
for lbl, sub in [("大型(>中位)", df[df["firm_size"] > med]), ("小型(<=中位)", df[df["firm_size"] <= med])]:
    b, s, n = run(sub, ["digital", "capital_intensity"])
    print(f"  {lbl}: digital={b[0]:.4f} se={s[0]:.4f} t={b[0]/s[0]:.2f} n={n}")

# ---- T3 机制互补性 ----
print("\n=== T3 机制互补性（digital × managerial_capability 交互项）===")
df["digital_x_cap"] = df["digital"] * df["managerial_capability"]
b, s, n = run(df, ["digital", "digital_x_cap", "capital_intensity"])
print(f"digital 系数       = {b[0]:.4f} se={s[0]:.4f} t={b[0]/s[0]:.2f}")
print(f"digital×cap 交互项 = {b[1]:.4f} se={s[1]:.4f} t={b[1]/s[1]:.2f}")

# ---- T4 排除竞争性解释 ----
print("\n=== T4 排除竞争性解释（吸收 industry×year 固定效应）===")
b, s, n = run(df, ["digital", "capital_intensity"], by2=["industry", "year"])
print(f"digital 系数={b[0]:.4f} se={s[0]:.4f} t={b[0]/s[0]:.2f} n={n}（吸收 行业×年份 共同冲击）")
