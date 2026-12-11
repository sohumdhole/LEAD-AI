"""Study 1: Employee-AI collaboration, motivational mediators, AI job crafting, and digital leadership.

Data: Mendeley Data, DOI 10.17632/kc6jv7y589.1 (CC BY 4.0). N = 372.
Outputs: results/study1_results.json, results/tables/study1_*.csv, results/figures/study1_*.png
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from leadai.pls import PLSModel, full_collinearity_vif, harman_first_factor_share  # noqa: E402
from leadai.stats import boot_summary, johnson_neyman, ols, pls_predict  # noqa: E402

SEED = 20261211
N_BOOT = int(__import__("os").environ.get("N_BOOT", 5000))
N_PERM = int(__import__("os").environ.get("N_PERM", 1000))
RES = ROOT / "results"
TAB = RES / "tables"
FIG = RES / "figures"

BLOCKS = {
    "EAC": [f"EAC{i}" for i in range(1, 6)],
    "AISE": [f"AISE{i}" for i in range(1, 5)],
    "PAU": [f"PAU{i}" for i in range(1, 6)],
    "APA": [f"APA{i}" for i in range(1, 4)],
    "AIC": [f"AIC{i}" for i in range(1, 7)],
    "DL": [f"DL{i}" for i in range(1, 7)],
}
MEDIATORS = ["AISE", "PAU", "APA"]
PATHS = [("EAC", m) for m in MEDIATORS] + [("DL", m) for m in MEDIATORS] + \
        [(m, "AIC") for m in MEDIATORS] + [("EAC", "AIC")]
LABELS = {"EAC": "Employee-AI collaboration", "AISE": "AI self-efficacy", "PAU": "Perceived AI usefulness",
          "APA": "Activated positive affect", "AIC": "AI job crafting", "DL": "Digital leadership"}


def make_model() -> PLSModel:
    return PLSModel(blocks=BLOCKS, paths=PATHS)


def load() -> tuple[pd.DataFrame, dict]:
    df = pd.read_excel(ROOT / "data/raw/study1_employee_ai_collaboration.xlsx")
    items = [c for cols in BLOCKS.values() for c in cols]
    audit = {
        "n_rows": int(len(df)),
        "n_columns": int(df.shape[1]),
        "missing_values_items": int(df[items].isna().sum().sum()),
        "item_range": [int(df[items].min().min()), int(df[items].max().max())],
        "duplicate_ids": int(df["ID"].duplicated().sum()),
    }
    # check the composite columns shipped with the data equal item means
    max_dev = 0.0
    for lv, cols in BLOCKS.items():
        max_dev = max(max_dev, float((df[cols].mean(axis=1) - df[lv]).abs().max()))
    audit["max_abs_dev_shipped_composites_vs_item_means"] = max_dev
    sl = df[items].std(axis=1, ddof=0) == 0
    audit["straightliners_all_items_identical"] = int(sl.sum())
    audit["gender_counts"] = {str(k): int(v) for k, v in df["Gender"].value_counts().sort_index().items()}
    return df, audit


def moderation_estimates(m: PLSModel) -> dict:
    """Two-stage approach: interaction of standardised EAC and DL scores; first-stage regressions for each
    mediator; second stage from the structural model (mediators -> AIC). Returns a flat dict of estimates."""
    S = m.scores
    eac, dl = S["EAC"].to_numpy(), S["DL"].to_numpy()
    inter = eac * dl
    inter = (inter - inter.mean()) / inter.std(ddof=1)
    out = {}
    X = np.column_stack([eac, dl, inter])
    sd_raw = (eac * dl).std(ddof=1)
    for med in MEDIATORS:
        b, se, cov, df = ols(S[med].to_numpy(), X)
        bpath = m.path_coefs.loc[med, "AIC"]
        out[f"a1_{med}"] = b[1]
        out[f"a3_{med}"] = b[3]  # coefficient of the standardised product term
        out[f"b_{med}"] = bpath
        # index of moderated mediation per 1 SD of digital leadership (Hayes, 2015)
        out[f"index_modmed_{med}"] = b[3] / sd_raw * bpath
        for lab, z in (("low", -1.0), ("mean", 0.0), ("high", 1.0)):
            out[f"cond_indirect_{med}_{lab}"] = (b[1] + b[3] / sd_raw * z) * bpath
    return out


def structural_estimates(m: PLSModel) -> dict:
    B = m.path_coefs
    out = {f"path_{s}_{t}": B.loc[s, t] for s, t in PATHS}
    tot = 0.0
    for med in MEDIATORS:
        ind = B.loc["EAC", med] * B.loc[med, "AIC"]
        out[f"indirect_{med}"] = ind
        tot += ind
    out["indirect_total"] = tot
    out["direct_EAC_AIC"] = B.loc["EAC", "AIC"]
    out["total_EAC_AIC"] = tot + B.loc["EAC", "AIC"]
    for a, b in ((0, 1), (0, 2), (1, 2)):
        out[f"diff_indirect_{MEDIATORS[a]}_{MEDIATORS[b]}"] = out[f"indirect_{MEDIATORS[a]}"] - out[f"indirect_{MEDIATORS[b]}"]
    return out


def bootstrap(df: pd.DataFrame, rng) -> pd.DataFrame:
    rows = []
    n = len(df)
    for _ in range(N_BOOT):
        d = df.iloc[rng.integers(0, n, n)].reset_index(drop=True)
        m = make_model().fit(d)
        rows.append({**structural_estimates(m), **moderation_estimates(m)})
    return pd.DataFrame(rows)


def micom_and_mga(df: pd.DataFrame, rng) -> dict:
    """MICOM steps 2-3 (Henseler, Ringle & Sarstedt, 2016) and permutation MGA of path coefficients by gender."""
    g = df["Gender"].to_numpy()
    groups = sorted(np.unique(g))
    assert len(groups) == 2

    def stats_for(labels):
        d0, d1 = df[labels == groups[0]], df[labels == groups[1]]
        m0, m1 = make_model().fit(d0), make_model().fit(d1)
        mp = make_model().fit(df)
        res = {}
        for lv, cols in BLOCKS.items():
            Xs = (df[cols] - df[cols].mean()) / df[cols].std(ddof=1)
            s0 = Xs.to_numpy() @ m0.weights[lv]
            s1 = Xs.to_numpy() @ m1.weights[lv]
            res[f"c_{lv}"] = np.corrcoef(s0, s1)[0, 1]
            sp = mp.scores[lv].to_numpy()
            res[f"mean_{lv}"] = sp[labels == groups[0]].mean() - sp[labels == groups[1]].mean()
            res[f"logvar_{lv}"] = np.log(sp[labels == groups[0]].var(ddof=1)) - np.log(sp[labels == groups[1]].var(ddof=1))
        for s, t in PATHS:
            res[f"pathdiff_{s}_{t}"] = m0.path_coefs.loc[s, t] - m1.path_coefs.loc[s, t]
        return res

    obs = stats_for(g)
    perms = pd.DataFrame([stats_for(rng.permutation(g)) for _ in range(N_PERM)])
    out = {"groups": [int(x) for x in groups], "n_group": [int((g == x).sum()) for x in groups], "constructs": {}, "paths": {}}
    for lv in BLOCKS:
        c_q05 = float(np.quantile(perms[f"c_{lv}"], 0.05))
        mean_ci = np.quantile(perms[f"mean_{lv}"], [0.025, 0.975])
        var_ci = np.quantile(perms[f"logvar_{lv}"], [0.025, 0.975])
        out["constructs"][lv] = dict(
            c=float(obs[f"c_{lv}"]), c_perm_q05=c_q05, compositional_invariance=bool(obs[f"c_{lv}"] >= c_q05),
            mean_diff=float(obs[f"mean_{lv}"]), mean_perm_ci=[float(x) for x in mean_ci],
            equal_means=bool(mean_ci[0] <= obs[f"mean_{lv}"] <= mean_ci[1]),
            logvar_diff=float(obs[f"logvar_{lv}"]), var_perm_ci=[float(x) for x in var_ci],
            equal_variances=bool(var_ci[0] <= obs[f"logvar_{lv}"] <= var_ci[1]))
    for s, t in PATHS:
        k = f"pathdiff_{s}_{t}"
        p = float((np.abs(perms[k]) >= abs(obs[k])).mean())
        out["paths"][f"{s}->{t}"] = dict(diff=float(obs[k]), p_perm=p)
    return out


def cbsem(df: pd.DataFrame) -> dict:
    import semopy

    meas = "\n".join(f"{lv} =~ " + " + ".join(cols) for lv, cols in BLOCKS.items())
    struct_main = "\n".join([
        "AISE ~ EAC + DL", "PAU ~ EAC + DL", "APA ~ EAC + DL", "AIC ~ AISE + PAU + APA + EAC"])
    struct_full_med_only = "\n".join([
        "AISE ~ EAC + DL", "PAU ~ EAC + DL", "APA ~ EAC + DL", "AIC ~ AISE + PAU + APA"])
    struct_dl_antecedent = "\n".join([
        "EAC ~ DL", "AISE ~ EAC", "PAU ~ EAC", "APA ~ EAC", "AIC ~ AISE + PAU + APA + EAC"])
    specs = {"cfa": meas, "hypothesised": meas + "\n" + struct_main,
             "full_mediation": meas + "\n" + struct_full_med_only,
             "dl_as_antecedent": meas + "\n" + struct_dl_antecedent}
    out = {}
    for name, desc in specs.items():
        mod = semopy.Model(desc)
        mod.fit(df[[c for cols in BLOCKS.values() for c in cols]].astype(float), obj="MLW")
        st = semopy.calc_stats(mod).T.iloc[:, 0]
        ins = mod.inspect(std_est=True)
        res = dict(chi2=float(st["chi2"]), dof=int(st["DoF"]), cfi=float(st["CFI"]), tli=float(st["TLI"]),
                   rmsea=float(st["RMSEA"]), aic=float(st["AIC"]), bic=float(st["BIC"]))
        def _f(v):
            try:
                return float(v)
            except (TypeError, ValueError):
                return None
        reg = ins[(ins["op"] == "~") & ins["lval"].isin(BLOCKS.keys())]
        res["paths_std"] = {f"{r.rval}->{r.lval}": dict(beta=_f(r["Est. Std"]), p=_f(r["p-value"]))
                            for _, r in reg.iterrows()}
        if name == "cfa":
            ld = ins[(ins["op"] == "~") & ins["rval"].isin(BLOCKS.keys())]
            res["std_loadings"] = {f"{r.rval}:{r.lval}": _f(r["Est. Std"]) for _, r in ld.iterrows()}
            res["min_std_loading"] = min(v for v in res["std_loadings"].values() if v is not None)
        out[name] = res
    return out


def main():
    t0 = time.time()
    rng = np.random.default_rng(SEED)
    df, audit = load()
    items = [c for cols in BLOCKS.values() for c in cols]
    m = make_model().fit(df)
    rel = m.reliability(df)
    htmt = m.htmt(df)
    fl = m.fornell_larcker()
    cross = m.cross_loadings(df)
    loadings = pd.concat({lv: s for lv, s in m.loadings.items()}).rename("loading")
    rel.to_csv(TAB / "study1_reliability_validity.csv")
    htmt.to_csv(TAB / "study1_htmt.csv")
    fl.to_csv(TAB / "study1_fornell_larcker.csv")
    cross.to_csv(TAB / "study1_cross_loadings.csv")
    loadings.to_csv(TAB / "study1_outer_loadings.csv")
    cross_ok = all(cross.loc[i].idxmax() == lv for lv, cols in BLOCKS.items() for i in cols)

    cmb = {"harman_first_component_share": harman_first_factor_share(df[items]),
           "full_collinearity_vif": full_collinearity_vif(m.scores).to_dict()}

    est_struct = structural_estimates(m)
    est_mod = moderation_estimates(m)
    boots = bootstrap(df, rng)
    summary = {k: boot_summary(v, boots[k]) for k, v in {**est_struct, **est_mod}.items()}
    pd.DataFrame(summary).T.to_csv(TAB / "study1_bootstrap_estimates.csv")

    # Johnson-Neyman (OLS on construct scores, standardised moderator)
    S = m.scores
    jn = {}
    for med in MEDIATORS:
        eac, dl = S["EAC"].to_numpy(), S["DL"].to_numpy()
        b, se, cov, dfree = ols(S[med].to_numpy(), np.column_stack([eac, dl, eac * dl]))
        grid = np.linspace(-2.5, 2.5, 101)
        tab = johnson_neyman(b[1], b[3], cov[np.ix_([1, 3], [1, 3])], dfree, grid)
        tab.to_csv(TAB / f"study1_johnson_neyman_{med}.csv", index=False)
        sig = tab[tab.significant]
        jn[med] = dict(b_EAC=float(b[1]), b_interaction_raw_product=float(b[3]), p_interaction=float(
            2 * (1 - __import__("scipy").stats.t.cdf(abs(b[3] / se[3]), dfree))),
            significant_region_z=[float(sig.z.min()), float(sig.z.max())] if len(sig) else None,
            all_grid_significant=bool(tab.significant.all()))

    # Robustness: controls and straightliner exclusion (OLS on PLS scores)
    rob = {}
    ctrl = df[["Gender", "Age", "Education", "Tenure"]].to_numpy(dtype=float)
    Xb = np.column_stack([S[MEDIATORS].to_numpy(), S["EAC"].to_numpy(), ctrl])
    b, se, _, dfree = ols(S["AIC"].to_numpy(), Xb)
    rob["AIC_with_controls"] = {n: dict(b=float(bb), se=float(ss)) for n, bb, ss in
                                zip(["const"] + MEDIATORS + ["EAC", "Gender", "Age", "Education", "Tenure"], b, se)}
    keep = df[items].std(axis=1, ddof=0) > 0
    m2 = make_model().fit(df[keep].reset_index(drop=True))
    rob["paths_excluding_straightliners"] = {f"{s}->{t}": float(m2.path_coefs.loc[s, t]) for s, t in PATHS}
    rob["n_excluding_straightliners"] = int(keep.sum())

    micom = micom_and_mga(df, rng)
    pp = pls_predict(df, make_model, exo=["EAC", "DL"], target="AIC", seed=SEED)
    pp.to_csv(TAB / "study1_plspredict_AIC.csv")
    cb = cbsem(df)

    results = dict(
        dataset=dict(title="How Does Employee-AI Collaboration Foster Employee AI Job Crafting? A Proactive Motivation Model",
                     doi="10.17632/kc6jv7y589.1", licence="CC BY 4.0", source="Mendeley Data"),
        audit=audit, pls_iterations=m.n_iter,
        reliability=rel.to_dict(orient="index"),
        htmt_max=float(np.nanmax(htmt.to_numpy())),
        htmt={f"{a}|{b}": float(v) for (a, b), v in htmt.stack().items() if v == v},
        cross_loadings_ok=bool(cross_ok),
        fornell_larcker_ok=bool(all(fl.loc[lv, lv] > fl.loc[lv].drop(lv).abs().max() for lv in BLOCKS)),
        r2={k: float(v) for k, v in m.r2.items()},
        f2={f"{s}->{t}": float(v) for (s, t), v in m.f2().items()},
        inner_vif={f"{s}->{t}": float(v) for (s, t), v in m.inner_vif().items()},
        common_method=cmb, estimates=summary, johnson_neyman=jn, robustness=rob, micom_mga=micom,
        plspredict=dict(q2_predict=pp["q2_predict"].to_dict(), rmse_pls=pp["rmse_pls"].to_dict(),
                        rmse_lm=pp["rmse_lm"].to_dict(), n_items_pls_beats_lm=int(pp["pls_beats_lm"].sum()),
                        n_items=int(len(pp))),
        cbsem=cb, settings=dict(seed=SEED, n_boot=N_BOOT, n_perm=N_PERM), runtime_s=round(time.time() - t0, 1))
    (RES / "study1_results.json").write_text(json.dumps(results, indent=2, default=float))
    figures(m, summary, df)
    print(f"Study 1 done in {results['runtime_s']} s")


def figures(m, summary, df):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    # conditional indirect effects plot
    fig, ax = plt.subplots(figsize=(6.4, 3.6), dpi=150)
    labs = ["low", "mean", "high"]
    xs = np.arange(3)
    for i, med in enumerate(MEDIATORS):
        est = [summary[f"cond_indirect_{med}_{l}"]["estimate"] for l in labs]
        lo = [summary[f"cond_indirect_{med}_{l}"]["ci_low"] for l in labs]
        hi = [summary[f"cond_indirect_{med}_{l}"]["ci_high"] for l in labs]
        off = (i - 1) * 0.18
        ax.errorbar(xs + off, est, yerr=[np.subtract(est, lo), np.subtract(hi, est)], fmt="o", capsize=3,
                    label=LABELS[med])
    ax.axhline(0, color="grey", lw=0.8)
    ax.set_xticks(xs, ["Digital leadership\n-1 SD", "Mean", "+1 SD"])
    ax.set_ylabel("Indirect effect of EAC on AIC")
    ax.set_title("Conditional indirect effects (95% bootstrap CI)")
    ax.legend(fontsize=7, frameon=False)
    fig.tight_layout()
    fig.savefig(FIG / "study1_conditional_indirect_effects.png")
    plt.close(fig)


if __name__ == "__main__":
    main()
