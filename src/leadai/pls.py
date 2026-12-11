"""Minimal, dependency-light PLS-SEM (PLS path modelling) implementation.

Reflective (Mode A) outer model, path-weighting inner scheme, standardised
indicators. Follows the Lohmoeller algorithm as described in Hair et al.
(2022, A Primer on PLS-SEM, 3rd ed.) and Dijkstra & Henseler (2015) for rho_A.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd


def _std(a: np.ndarray) -> np.ndarray:
    a = np.asarray(a, dtype=float)
    sd = np.atleast_1d(a.std(axis=0, ddof=1))
    sd[sd == 0] = 1.0
    if a.ndim == 1:
        sd = sd[0]
    return (a - a.mean(axis=0)) / sd


@dataclass
class PLSModel:
    """blocks: construct -> list of indicator columns.
    paths: list of (source, target) structural relations."""

    blocks: dict[str, list[str]]
    paths: list[tuple[str, str]]
    max_iter: int = 300
    tol: float = 1e-7
    # fitted attributes
    weights: dict[str, np.ndarray] = field(default_factory=dict, init=False)
    scores: pd.DataFrame | None = field(default=None, init=False)
    loadings: dict[str, pd.Series] = field(default_factory=dict, init=False)
    path_coefs: pd.DataFrame | None = field(default=None, init=False)
    r2: dict[str, float] = field(default_factory=dict, init=False)
    n_iter: int = field(default=0, init=False)

    @property
    def lvs(self) -> list[str]:
        return list(self.blocks)

    def predecessors(self, lv: str) -> list[str]:
        return [s for s, t in self.paths if t == lv]

    def successors(self, lv: str) -> list[str]:
        return [t for s, t in self.paths if s == lv]

    def fit(self, data: pd.DataFrame) -> "PLSModel":
        X = {lv: _std(data[cols].to_numpy()) for lv, cols in self.blocks.items()}
        w = {lv: np.ones(len(cols)) for lv, cols in self.blocks.items()}
        Y = {}
        for lv in self.lvs:
            Y[lv] = _std(X[lv] @ w[lv])
        for it in range(1, self.max_iter + 1):
            # inner proxies (path weighting scheme)
            Z = {}
            for lv in self.lvs:
                z = np.zeros(len(Y[lv]))
                pred = self.predecessors(lv)
                if pred:
                    P = np.column_stack([Y[p] for p in pred])
                    b = np.linalg.lstsq(P, Y[lv], rcond=None)[0]
                    z += P @ b
                for s in self.successors(lv):
                    z += np.corrcoef(Y[lv], Y[s])[0, 1] * Y[s]
                Z[lv] = z
            # outer update, Mode A
            new_w = {}
            for lv in self.lvs:
                n = len(Z[lv])
                cov = X[lv].T @ (Z[lv] - Z[lv].mean()) / (n - 1)
                score = X[lv] @ cov
                scale = score.std(ddof=1)
                new_w[lv] = cov / scale
            delta = max(np.max(np.abs(new_w[lv] - w[lv])) for lv in self.lvs)
            w = new_w
            for lv in self.lvs:
                Y[lv] = _std(X[lv] @ w[lv])
            if delta < self.tol:
                break
        self.n_iter = it
        # sign alignment: make loadings mostly positive
        for lv in self.lvs:
            r = np.array([np.corrcoef(X[lv][:, k], Y[lv])[0, 1] for k in range(X[lv].shape[1])])
            if r.sum() < 0:
                w[lv] = -w[lv]
                Y[lv] = -Y[lv]
        self.weights = {lv: w[lv] for lv in self.lvs}
        self.scores = pd.DataFrame(Y, index=data.index)
        self.loadings = {
            lv: pd.Series(
                [np.corrcoef(X[lv][:, k], Y[lv])[0, 1] for k in range(X[lv].shape[1])],
                index=self.blocks[lv],
            )
            for lv in self.lvs
        }
        coefs = pd.DataFrame(0.0, index=self.lvs, columns=self.lvs)
        for lv in self.lvs:
            pred = self.predecessors(lv)
            if not pred:
                continue
            P = np.column_stack([Y[p] for p in pred])
            b = np.linalg.lstsq(P, Y[lv], rcond=None)[0]
            coefs.loc[pred, lv] = b
            resid = Y[lv] - P @ b
            self.r2[lv] = 1 - resid.var(ddof=1) / Y[lv].var(ddof=1)
        self.path_coefs = coefs
        self._X = X
        return self

    # ---------------- measurement quality ----------------
    def reliability(self, data: pd.DataFrame) -> pd.DataFrame:
        rows = []
        for lv, cols in self.blocks.items():
            Xr = data[cols].to_numpy(dtype=float)
            k = Xr.shape[1]
            lam = self.loadings[lv].to_numpy()
            if k > 1:
                alpha = k / (k - 1) * (1 - Xr.var(axis=0, ddof=1).sum() / Xr.sum(axis=1).var(ddof=1))
            else:
                alpha = np.nan
            rho_c = lam.sum() ** 2 / (lam.sum() ** 2 + (1 - lam**2).sum())
            ave = (lam**2).mean()
            # Dijkstra-Henseler rho_A
            S = np.corrcoef(self._X[lv], rowvar=False) if k > 1 else np.array([[1.0]])
            wv = self.weights[lv]
            if k > 1:
                off = S - np.diag(np.diag(S))
                ww = np.outer(wv, wv)
                offw = ww - np.diag(np.diag(ww))
                rho_a = (wv @ wv) ** 2 * (wv @ off @ wv) / (wv @ offw @ wv)
            else:
                rho_a = np.nan
            rows.append(dict(construct=lv, items=k, cronbach_alpha=alpha, rho_a=rho_a,
                             composite_reliability=rho_c, ave=ave,
                             min_loading=lam.min(), max_loading=lam.max()))
        return pd.DataFrame(rows).set_index("construct")

    def htmt(self, data: pd.DataFrame) -> pd.DataFrame:
        R = data[[c for cols in self.blocks.values() for c in cols]].corr()
        lvs = self.lvs
        out = pd.DataFrame(np.nan, index=lvs, columns=lvs)
        for i, a in enumerate(lvs):
            for b in lvs[i + 1:]:
                ca, cb = self.blocks[a], self.blocks[b]
                het = R.loc[ca, cb].to_numpy().mean()

                def mono(c):
                    m = R.loc[c, c].to_numpy()
                    iu = np.triu_indices(len(c), 1)
                    return m[iu].mean()

                val = het / np.sqrt(mono(ca) * mono(cb))
                out.loc[b, a] = val
        return out

    def fornell_larcker(self) -> pd.DataFrame:
        C = self.scores.corr()
        for lv in self.lvs:
            C.loc[lv, lv] = np.sqrt((self.loadings[lv] ** 2).mean())
        return C

    def cross_loadings(self, data: pd.DataFrame) -> pd.DataFrame:
        items = [c for cols in self.blocks.values() for c in cols]
        return pd.DataFrame({lv: [np.corrcoef(data[i], self.scores[lv])[0, 1] for i in items] for lv in self.lvs}, index=items)

    def f2(self) -> dict[tuple[str, str], float]:
        out = {}
        Y = self.scores
        for s, t in self.paths:
            pred = self.predecessors(t)
            r2_in = self.r2[t]
            rest = [p for p in pred if p != s]
            if rest:
                P = Y[rest].to_numpy()
                b = np.linalg.lstsq(P, Y[t].to_numpy(), rcond=None)[0]
                r2_out = 1 - (Y[t].to_numpy() - P @ b).var(ddof=1) / Y[t].var(ddof=1)
            else:
                r2_out = 0.0
            out[(s, t)] = (r2_in - r2_out) / (1 - r2_in)
        return out

    def inner_vif(self) -> dict[tuple[str, str], float]:
        out = {}
        Y = self.scores
        for t in {t for _, t in self.paths}:
            pred = self.predecessors(t)
            for p in pred:
                rest = [q for q in pred if q != p]
                if not rest:
                    out[(p, t)] = 1.0
                    continue
                P = np.column_stack([np.ones(len(Y)), Y[rest].to_numpy()])
                b = np.linalg.lstsq(P, Y[p].to_numpy(), rcond=None)[0]
                r2 = 1 - (Y[p].to_numpy() - P @ b).var(ddof=1) / Y[p].var(ddof=1)
                out[(p, t)] = 1 / (1 - r2)
        return out


def full_collinearity_vif(scores: pd.DataFrame) -> pd.Series:
    """Kock (2015) full collinearity test: VIF of each construct on all others."""
    out = {}
    for c in scores.columns:
        rest = [o for o in scores.columns if o != c]
        P = np.column_stack([np.ones(len(scores)), scores[rest].to_numpy()])
        b = np.linalg.lstsq(P, scores[c].to_numpy(), rcond=None)[0]
        r2 = 1 - (scores[c].to_numpy() - P @ b).var(ddof=1) / scores[c].var(ddof=1)
        out[c] = 1 / (1 - r2)
    return pd.Series(out)


def harman_first_factor_share(items: pd.DataFrame) -> float:
    """Share of variance explained by the first unrotated principal component."""
    ev = np.linalg.eigvalsh(items.corr().to_numpy())
    return float(ev[-1] / ev.sum())
