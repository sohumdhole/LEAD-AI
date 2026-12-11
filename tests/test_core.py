"""Software checks for the PLS-SEM and fsQCA helpers and for the integrity of the raw data.
Simulated data here are used only to verify the code, never for any reported finding."""
import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from leadai import fsqca  # noqa: E402
from leadai.pls import PLSModel  # noqa: E402

RAW_SHA256 = {
    "study1_employee_ai_collaboration.xlsx": "c32f1118c90ad0d257a20c30e6b20e0be2347e34d14a3328aa29d5e0a7b16586",
    "study2_ai_manager_acceptance.csv": "0c296a32a29a746429bbc1426d9da4322ffd591357e23625be7f1e207b08ada1",
}


def _simulate(n=2000, beta=0.5, seed=1):
    rng = np.random.default_rng(seed)
    xi = rng.standard_normal(n)
    eta = beta * xi + np.sqrt(1 - beta**2) * rng.standard_normal(n)
    d = {}
    for name, f in (("x", xi), ("y", eta)):
        for k in range(4):
            d[f"{name}{k}"] = 0.85 * f + np.sqrt(1 - 0.85**2) * rng.standard_normal(n)
    return pd.DataFrame(d)


def test_raw_data_unchanged():
    for name, sha in RAW_SHA256.items():
        assert hashlib.sha256((ROOT / "data/raw" / name).read_bytes()).hexdigest() == sha


def test_pls_recovers_structure():
    df = _simulate()
    m = PLSModel(blocks={"X": [f"x{k}" for k in range(4)], "Y": [f"y{k}" for k in range(4)]}, paths=[("X", "Y")]).fit(df)
    # PLS composites attenuate the true path (0.5) and inflate the true loadings (0.85): known PLS behaviour
    assert 0.40 < m.path_coefs.loc["X", "Y"] < 0.50
    assert all(0.85 < l < 0.93 for l in m.loadings["X"])
    rel = m.reliability(df)
    assert rel.loc["X", "ave"] > 0.65 and rel.loc["X", "composite_reliability"] > 0.85


def test_cronbach_alpha_matches_formula():
    df = _simulate(n=500)
    cols = [f"x{k}" for k in range(4)]
    m = PLSModel(blocks={"X": cols, "Y": [f"y{k}" for k in range(4)]}, paths=[("X", "Y")]).fit(df)
    X = df[cols].to_numpy()
    k = X.shape[1]
    alpha = k / (k - 1) * (1 - X.var(axis=0, ddof=1).sum() / X.sum(axis=1).var(ddof=1))
    assert abs(m.reliability(df).loc["X", "cronbach_alpha"] - alpha) < 1e-12


def test_calibration_anchors():
    m = fsqca.calibrate([5.0, 3.0, 1.0], full=5.0, cross=3.0, non=1.0)
    assert abs(m[0] - 0.9526) < 1e-3 and abs(m[1] - 0.501) < 1e-9 and abs(m[2] - 0.0474) < 1e-3


def test_minimisation_simple():
    # outcome present when A and B both present; three observed rows, one positive
    tt = pd.DataFrame([dict(A=1, B=1, n=10, raw_consistency=0.95, pri=0.9),
                       dict(A=1, B=0, n=10, raw_consistency=0.40, pri=0.2),
                       dict(A=0, B=1, n=10, raw_consistency=0.40, pri=0.2),
                       dict(A=0, B=0, n=10, raw_consistency=0.30, pri=0.1)])
    terms = fsqca.minimise(tt, ["A", "B"], freq=1, cons_cut=0.8, pri_cut=0.7, use_remainders=True)
    assert terms == [{"A": 1, "B": 1}]
