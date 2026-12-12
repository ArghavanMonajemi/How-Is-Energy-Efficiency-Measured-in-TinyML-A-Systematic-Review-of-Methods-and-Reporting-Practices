"""Publication-trend tests (paper Sec 3.2)."""
from pathlib import Path
import numpy as np, pandas as pd, statsmodels.api as sm
from scipy.stats import chisquare, kendalltau

ROOT = Path(__file__).resolve().parents[1]
df = pd.read_excel(ROOT / "data" / "extracted_data.xlsx")
counts = df["year"].value_counts().reindex(range(2018, 2026), fill_value=0).sort_index()
years, n = counts.index.to_numpy(), counts.to_numpy()
assert n.sum() == 46

chi2, p_chi = chisquare(n)                   # uniform expectation: 5.75 per year
tau, p_tau = kendalltau(years, n)            # tau-b (handles ties)
fit = sm.GLM(n, sm.add_constant(years - years.min()), family=sm.families.Poisson()).fit()
irr = np.exp(fit.params[1]); lo, hi = np.exp(fit.conf_int()[1])
disp = fit.deviance / fit.df_resid

lines = [f"yearly counts 2018-2025: {n.tolist()}",
         f"chi2({len(n) - 1}) = {chi2:.2f}, p = {p_chi:.4f}",
         f"Kendall tau-b = {tau:.2f}, p = {p_tau:.4f}",
         f"Poisson IRR/year = {irr:.2f} (95% CI {lo:.2f}-{hi:.2f}), p = {fit.pvalues[1]:.4f}",
         f"dispersion = {disp:.2f}"]
out = ROOT / "analysis" / "results"
out.mkdir(parents=True, exist_ok=True)
(out / "trend_tests.txt").write_text("\n".join(lines) + "\n")
print("\n".join(lines))

# the numbers printed in the paper
assert n.tolist() == [1, 1, 4, 6, 6, 5, 12, 11]
assert round(chi2, 2) == 20.09 and round(irr, 2) == 1.33 and round(disp, 2) == 0.66