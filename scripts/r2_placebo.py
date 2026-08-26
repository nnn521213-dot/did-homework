"""R2: 安慰剂检验 — 随机假造处理时间，重复 500 次。

方法：在政策前样本（year < 2020，真实处理尚未发生）上，
每次随机从 2016–2019 抽一个"假处理年"，估计伪 DID 系数，重复 500 次。
若伪估计均值 ≈ 0 且真实估计 0.121 远离伪估计分布 → 主结果不是巧合。

实现：双向固定效应 = 组内变换（去企业均值 + 去年份均值 + 加总均值），
然后对去均值后的数据做 OLS（只取系数，速度快）。
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "raw" / "digital_transformation_firm_panel.csv"
OUTPUT_FILE = ROOT / "output" / "r2_placebo_results.csv"

RNG_SEED = 42          # 固定随机种子 → 结果可复现
N_ITER = 500
FAKE_YEARS = [2016, 2017, 2018, 2019]
REAL_ESTIMATE = 0.1209  # 主回归结果（output/stata_did_results.csv）

df = pd.read_csv(DATA_FILE)
pre = df[df["year"] < 2020].copy()  # 政策前样本

# ---- 双向固定效应 = 组内变换（分组键显式传入）----
def within(s, g1, g2):
    return (s - s.groupby(g1).transform("mean")
              - s.groupby(g2).transform("mean") + s.mean())

y = within(pre["log_tfp"], pre["firm_id"], pre["year"])
cap = within(pre["capital_intensity"], pre["firm_id"], pre["year"])

def fake_did(fake_year):
    fake = ((pre["treated"] == 1) & (pre["year"] >= fake_year)).astype(float)
    fd = within(fake, pre["firm_id"], pre["year"])
    X = np.column_stack([fd, cap])
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    return beta[0]

# ---- sanity check：全样本、真实 digital → 应≈0.1209 ----
d_all = df.copy()
d_all["digital"] = d_all["digital"].astype(float)
X_all = np.column_stack([
    within(d_all["digital"], d_all["firm_id"], d_all["year"]),
    within(d_all["capital_intensity"], d_all["firm_id"], d_all["year"]),
])
beta_all, *_ = np.linalg.lstsq(X_all, within(d_all["log_tfp"], d_all["firm_id"], d_all["year"]), rcond=None)
print(f"[sanity check] 全样本真实 digital 系数 = {beta_all[0]:.4f}（应≈0.1209）")

# ---- 安慰剂：500 次随机假处理年 ----
rng = np.random.default_rng(RNG_SEED)
est = np.zeros(N_ITER)
for i in range(N_ITER):
    fy = int(rng.choice(FAKE_YEARS))
    est[i] = fake_did(fy)

mean, std = est.mean(), est.std()
p5, p95 = np.percentile(est, 5), np.percentile(est, 95)
pct_below = (est < REAL_ESTIMATE).mean()  # 真实估计超过多少比例的伪估计

print(f"\n=== R2 安慰剂结果（{N_ITER} 次随机假处理年）===")
print(f"伪估计均值      = {mean:.4f}  （应≈0）")
print(f"伪估计标准差    = {std:.4f}")
print(f"5% ~ 95% 分位   = {p5:.4f} ~ {p95:.4f}")
print(f"真实估计 0.1209 超过 {100*pct_below:.1f}% 的伪估计")
passed = abs(mean) < 0.02 and pct_below > 0.95
print("结论:", "通过（伪估计≈0，真实估计远离分布，主结果不是巧合）"
      if passed else "未通过（需谨慎解释主结果）")

# ---- 保存 ----
out = pd.DataFrame([{
    "n_iter": N_ITER, "seed": RNG_SEED, "mean": mean, "std": std,
    "p5": p5, "p95": p95, "real_estimate": REAL_ESTIMATE,
    "pct_below_real": pct_below, "passed": passed,
}])
out.to_csv(OUTPUT_FILE, index=False)
print(f"\n结果已保存到 {OUTPUT_FILE}")
