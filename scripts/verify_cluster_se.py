"""Manual cluster-robust (CR1) standard errors — cross-check for statsmodels.

statsmodels 0.14.6 under pandas 3.0 returns NaN for cov_type='cluster'
in this environment (known compatibility issue), so we compute the
sandwich estimator by hand to verify the clustered SE is ~0.0047
(matching output/stata_did_results.csv).
"""
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "raw" / "digital_transformation_firm_panel.csv"

data = pd.read_csv(DATA_FILE)

model = smf.ols(
    "log_tfp ~ digital + capital_intensity + export_share + soe + C(firm_id) + C(year)",
    data=data,
)
result = model.fit()  # plain OLS, homoskedastic

# Rebuild the design matrix exactly as the formula did (dropping first dummies)
X = pd.get_dummies(data[["firm_id", "year"]], columns=["firm_id", "year"], drop_first=True)
X = pd.concat([data[["digital", "capital_intensity", "export_share", "soe"]], X], axis=1)
X = X.to_numpy(dtype=float)
u = result.resid.to_numpy()
g = data["firm_id"].to_numpy()

XpXi = np.linalg.inv(X.T @ X)
ids = np.unique(g)
G = len(ids)
N = len(g)
K = X.shape[1]

meat = np.zeros((K, K))
for id_ in ids:
    idx = g == id_
    Xg, ug = X[idx], u[idx]
    meat += (Xg.T @ ug) @ (ug @ Xg)

# CR1 small-sample adjustment (same as Stata / statsmodels default)
V = XpXi @ meat @ XpXi
V *= (G / (G - 1)) * ((N - 1) / (N - K))

se = np.sqrt(V[0, 0])
coef = result.params["digital"]
t = coef / se
p = 2 * (1 - __import__("scipy").stats.t.cdf(abs(t), df=N - K))

print(f"coef(digital)             = {coef:.6f}")
print(f"manual cluster SE (CR1)   = {se:.6f}")
print(f"t-stat                    = {t:.3f}")
print(f"p-value                   = {p:.3e}")
print(f"n_obs                     = {N}")
print(f"Stata target: 0.1209 / 0.0047 / t=25.60")
