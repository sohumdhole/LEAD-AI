"""Fuzzy-set QCA essentials (Ragin, 2008; Fiss, 2011): direct calibration, necessity analysis,
truth table construction, Boolean minimisation (Quine-McCluskey via sympy) and solution metrics."""
from __future__ import annotations

import itertools

import numpy as np
import pandas as pd


def calibrate(x, full: float, cross: float, non: float) -> np.ndarray:
    """Ragin's direct method: log-odds +3 at full membership, 0 at crossover, -3 at full non-membership."""
    x = np.asarray(x, dtype=float)
    dev = x - cross
    lo = np.where(dev >= 0, dev * (3.0 / (full - cross)), dev * (-3.0 / (non - cross)))
    m = 1 / (1 + np.exp(-lo))
    # avoid cases sitting exactly on the crossover (Fiss, 2011)
    return np.where(np.isclose(m, 0.5), 0.501, m)


def consistency(x, y) -> float:
    return float(np.minimum(x, y).sum() / x.sum())


def coverage(x, y) -> float:
    return float(np.minimum(x, y).sum() / y.sum())


def necessity(conds: pd.DataFrame, y: np.ndarray) -> pd.DataFrame:
    rows = []
    for c in conds.columns:
        for neg in (False, True):
            x = 1 - conds[c].to_numpy() if neg else conds[c].to_numpy()
            rows.append(dict(condition=("~" if neg else "") + c,
                             consistency=float(np.minimum(x, y).sum() / y.sum()),
                             coverage=float(np.minimum(x, y).sum() / x.sum())))
    return pd.DataFrame(rows)


def truth_table(conds: pd.DataFrame, y: np.ndarray) -> pd.DataFrame:
    C = conds.to_numpy()
    k = C.shape[1]
    rows = []
    for combo in itertools.product([0, 1], repeat=k):
        combo = np.array(combo)
        memb = np.where(combo == 1, C, 1 - C).min(axis=1)
        n = int((memb > 0.5).sum())
        s = memb.sum()
        inter = np.minimum(memb, y).sum()
        inter_neg = np.minimum(np.minimum(memb, y), 1 - y).sum()
        cons = inter / s if s > 0 else np.nan
        pri = (inter - inter_neg) / (s - inter_neg) if (s - inter_neg) > 0 else np.nan
        rows.append(dict(**{c: int(v) for c, v in zip(conds.columns, combo)}, n=n, raw_consistency=cons, pri=pri))
    return pd.DataFrame(rows)


def minimise(tt: pd.DataFrame, conds: list[str], freq: int, cons_cut: float, pri_cut: float,
             use_remainders: bool) -> list[dict]:
    from sympy import symbols
    from sympy.logic import SOPform
    from sympy.logic.boolalg import And, Not, Or

    syms = symbols(" ".join(conds))
    if len(conds) == 1:
        syms = (syms,)
    observed = tt[tt.n >= freq]
    positive = observed[(observed.raw_consistency >= cons_cut) & (observed.pri >= pri_cut)]
    minterms = [list(r[conds].astype(int)) for _, r in positive.iterrows()]
    if not minterms:
        return []
    dont = []
    if use_remainders:
        remainder = tt[tt.n < freq]
        dont = [list(r[conds].astype(int)) for _, r in remainder.iterrows()]
    expr = SOPform(list(syms), minterms, dont)
    terms = expr.args if isinstance(expr, Or) else (expr,)
    out = []
    for t in terms:
        lits = t.args if isinstance(t, And) else (t,)
        term = {}
        for l in lits:
            if isinstance(l, Not):
                term[str(l.args[0])] = 0
            else:
                term[str(l)] = 1
        out.append(term)
    return out


def term_membership(conds: pd.DataFrame, term: dict) -> np.ndarray:
    cols = [conds[c].to_numpy() if v == 1 else 1 - conds[c].to_numpy() for c, v in term.items()]
    return np.minimum.reduce(cols) if len(cols) > 1 else cols[0]


def solution_metrics(conds: pd.DataFrame, y: np.ndarray, terms: list[dict]) -> dict:
    if not terms:
        return dict(terms=[], solution_consistency=None, solution_coverage=None)
    mems = [term_membership(conds, t) for t in terms]
    sol = np.maximum.reduce(mems)
    sol_cov = coverage(sol, y)
    out_terms = []
    for i, (t, m) in enumerate(zip(terms, mems)):
        others = [mm for j, mm in enumerate(mems) if j != i]
        rest = np.maximum.reduce(others) if others else np.zeros_like(y)
        out_terms.append(dict(term=t, label=label(t), raw_consistency=consistency(m, y), raw_coverage=coverage(m, y),
                              unique_coverage=sol_cov - (coverage(rest, y) if others else 0.0)))
    return dict(terms=out_terms, solution_consistency=consistency(sol, y), solution_coverage=sol_cov)


def label(term: dict) -> str:
    return "*".join(("" if v else "~") + c for c, v in term.items())
