"""Shared statistical helpers: bootstrap summaries, OLS, Johnson-Neyman, PLSpredict."""
from __future__ import annotations

import numpy as np
import pandas as pd

from .pls import PLSModel


def ols(y: np.ndarray, X: np.ndarray):
    """OLS with intercept. Returns coefficients (incl. intercept), standard errors, covariance, residual df."""
    Xc = np.column_stack([np.ones(len(y)), X])
    b, *_ = np.linalg.lstsq(Xc, y, rcond=None)
    resid = y - Xc @ b
    df = len(y) - Xc.shape[1]
    s2 = resid @ resid / df
    cov = s2 * np.linalg.inv(Xc.T @ Xc)
    return b, np.sqrt(np.diag(cov)), cov, df


def boot_summary(est: float, draws: np.ndarray) -> dict:
    draws = np.asarray(draws, dtype=float)
    draws = draws[np.isfinite(draws)]
    lo, hi = np.percentile(draws, [2.5, 97.5])
    se = draws.std(ddof=1)
    t = est / se if se > 0 else np.nan
    # two-sided bootstrap p based on proportion of draws on the other side of zero
    p = 2 * min((draws <= 0).mean(), (draws >= 0).mean())
    return dict(estimate=float(est), boot_se=float(se), t=float(t), ci_low=float(lo), ci_high=float(hi),
                p_boot=float(min(p, 1.0)), n_boot=int(len(draws)))


def johnson_neyman(b_x: float, b_xz: float, cov_x_xz: np.ndarray, df: int, z_grid: np.ndarray):
    """Conditional effect of X at moderator values z: b_x + b_xz*z, with t-based 95% CI."""
    from scipy import stats

    v_x, v_xz, c = cov_x_xz[0, 0], cov_x_xz[1, 1], cov_x_xz[0, 1]
    eff = b_x + b_xz * z_grid
    se = np.sqrt(v_x + z_grid**2 * v_xz + 2 * z_grid * c)
    tcrit = stats.t.ppf(0.975, df)
    return pd.DataFrame(dict(z=z_grid, effect=eff, ci_low=eff - tcrit * se, ci_high=eff + tcrit * se,
                             significant=(np.abs(eff / se) > tcrit)))


def pls_predict(data: pd.DataFrame, model_factory, exo: list[str], target: str, folds: int = 10,
                reps: int = 10, seed: int = 0) -> pd.DataFrame:
    """PLSpredict (Shmueli et al., 2016/2019) for the indicators of one endogenous construct.

    Predictions flow from the exogenous constructs through the estimated structural model (total effects),
    then to indicators via loadings. Benchmarks: training mean (for Q2_predict) and a linear model (LM) that
    regresses each target indicator on all exogenous indicators.
    """
    rng = np.random.default_rng(seed)
    proto = model_factory()
    t_items = proto.blocks[target]
    exo_items = [c for e in exo for c in proto.blocks[e]]
    n = len(data)
    sse = {k: np.zeros(len(t_items)) for k in ("pls", "lm", "mean")}
    count = 0
    for r in range(reps):
        idx = rng.permutation(n)
        for f in range(folds):
            test = idx[f::folds]
            train = np.setdiff1d(idx, test)
            dtr, dte = data.iloc[train], data.iloc[test]
            m = model_factory().fit(dtr)
            # exogenous scores for test cases using training standardisation and weights
            S = {}
            for e in exo:
                cols = m.blocks[e]
                mu, sd = dtr[cols].mean().to_numpy(), dtr[cols].std(ddof=1).to_numpy()
                raw = ((dte[cols].to_numpy() - mu) / sd) @ m.weights[e]
                tr_raw = ((dtr[cols].to_numpy() - mu) / sd) @ m.weights[e]
                S[e] = (raw - tr_raw.mean()) / tr_raw.std(ddof=1)
            # total effects from exogenous to target
            B = m.path_coefs.to_numpy()
            lvs = m.lvs
            T = np.linalg.inv(np.eye(len(lvs)) - B) - np.eye(len(lvs))
            yhat = sum(T[lvs.index(e), lvs.index(target)] * S[e] for e in exo)
            lam = m.loadings[target].to_numpy()
            mu_t, sd_t = dtr[t_items].mean().to_numpy(), dtr[t_items].std(ddof=1).to_numpy()
            pred_pls = np.outer(yhat, lam) * sd_t + mu_t
            Xtr = np.column_stack([np.ones(len(train)), dtr[exo_items].to_numpy()])
            Xte = np.column_stack([np.ones(len(test)), dte[exo_items].to_numpy()])
            Bl = np.linalg.lstsq(Xtr, dtr[t_items].to_numpy(), rcond=None)[0]
            pred_lm = Xte @ Bl
            obs = dte[t_items].to_numpy()
            sse["pls"] += ((obs - pred_pls) ** 2).sum(axis=0)
            sse["lm"] += ((obs - pred_lm) ** 2).sum(axis=0)
            sse["mean"] += ((obs - mu_t) ** 2).sum(axis=0)
            count += len(test)
    out = pd.DataFrame(index=t_items)
    out["rmse_pls"] = np.sqrt(sse["pls"] / count)
    out["rmse_lm"] = np.sqrt(sse["lm"] / count)
    out["q2_predict"] = 1 - sse["pls"] / sse["mean"]
    out["pls_beats_lm"] = out["rmse_pls"] < out["rmse_lm"]
    return out
