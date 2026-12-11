"""Study 2: Would employees accept an AI manager? UTAUT2 PLS-SEM plus fsQCA.

Data: Mendeley Data, DOI 10.17632/2kvrmjppc5.1 (CC BY 4.0). N = 555 white-collar bank employees.
Outputs: results/study2_results.json, results/tables/study2_*.csv, results/figures/study2_*.png
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from leadai import fsqca  # noqa: E402
from leadai.pls import PLSModel, full_collinearity_vif, harman_first_factor_share  # noqa: E402
from leadai.stats import boot_summary, ols, pls_predict  # noqa: E402

SEED = 20261212
N_BOOT = int(os.environ.get("N_BOOT", 5000))
RES, TAB, FIG = ROOT / "results", ROOT / "results/tables", ROOT / "results/figures"

CONSTRUCTS = ["PE", "EE", "SI", "FC", "HM", "PV", "HAB", "BI", "UB"]
BLOCKS = {c: [f"{c}{i}" for i in range(1, 6)] for c in CONSTRUCTS}
PATHS = [(c, "BI") for c in ["PE", "EE", "SI", "FC", "HM", "PV", "HAB"]] + [("FC", "UB"), ("HAB", "UB"), ("BI", "UB")]
LABELS = {"PE": "Performance expectancy", "EE": "Effort expectancy", "SI": "Social influence",
          "FC": "Facilitating conditions", "HM": "Hedonic motivation", "PV": "Price value", "HAB": "Habit",
          "BI": "Behavioural intention", "UB": "Use behaviour"}
FS_CONDS = ["PE", "EE", "SI", "FC", "HM", "PV", "HAB"]
FREQ, CONS, PRI = 5, 0.80, 0.70


def make_model() -> PLSModel:
    return PLSModel(blocks=BLOCKS, paths=PATHS)


def refine_measurement(df: pd.DataFrame) -> tuple[dict, list[dict]]:
    """Hair et al. (2022) guidance: drop the weakest indicator (loading < 0.708) of any construct whose AVE is
    below 0.50, one at a time, re-estimating after each removal, while keeping at least 3 indicators."""
    blocks = {k: list(v) for k, v in BLOCKS.items()}
    dropped = []
    while True:
        m = PLSModel(blocks=blocks, paths=PATHS).fit(df)
        rel = m.reliability(df)
        bad = rel[(rel.ave < 0.5) & (rel["items"] > 3)]
        if bad.empty:
            return blocks, dropped
        lv = bad.ave.idxmin()
        lo = m.loadings[lv]
        item = lo.idxmin()
        if lo[item] >= 0.708:
            return blocks, dropped
        dropped.append(dict(construct=lv, item=item, loading=float(lo[item]), ave_before=float(rel.loc[lv, "ave"])))
        blocks[lv].remove(item)


def load():
    df = pd.read_csv(ROOT / "data/raw/study2_ai_manager_acceptance.csv")
    items = [c for cols in BLOCKS.values() for c in cols]
    sl = df[items].std(axis=1, ddof=0) == 0
    pred_items = [c for k in FS_CONDS for c in BLOCKS[k]]
    sl_pred = df[pred_items].std(axis=1, ddof=0) == 0
    audit = dict(n_rows=int(len(df)), n_columns=int(df.shape[1]), missing_values_items=int(df[items].isna().sum().sum()),
                 item_range=[int(df[items].min().min()), int(df[items].max().max())],
                 straightliners_all_items_identical=int(sl.sum()),
                 straightliners_all_predictor_items_identical=int(sl_pred.sum()),
                 gender_counts={str(k): int(v) for k, v in df["Gender"].value_counts().sort_index().items()})
    return df, audit, sl_pred


def estimates(m: PLSModel) -> dict:
    B = m.path_coefs
    out = {f"path_{s}_{t}": B.loc[s, t] for s, t in PATHS}
    for c in ["PE", "EE", "SI", "FC", "HM", "PV", "HAB"]:
        out[f"indirect_{c}_UB_via_BI"] = B.loc[c, "BI"] * B.loc["BI", "UB"]
    out["total_HAB_UB"] = B.loc["HAB", "UB"] + B.loc["HAB", "BI"] * B.loc["BI", "UB"]
    out["total_FC_UB"] = B.loc["FC", "UB"] + B.loc["FC", "BI"] * B.loc["BI", "UB"]
    return out


def run_fsqca(df: pd.DataFrame, outcome: str, negate: bool = False) -> dict:
    means = pd.DataFrame({c: df[BLOCKS[c]].mean(axis=1) for c in FS_CONDS + [outcome]})
    anchors = {c: [float(np.percentile(means[c], q)) for q in (95, 50, 5)] for c in means.columns}
    cal = pd.DataFrame({c: fsqca.calibrate(means[c], *anchors[c]) for c in means.columns})
    y = cal[outcome].to_numpy()
    if negate:
        y = 1 - y
    conds = cal[FS_CONDS]
    nec = fsqca.necessity(conds, y)
    tt = fsqca.truth_table(conds, y)
    complex_terms = fsqca.minimise(tt, FS_CONDS, FREQ, CONS, PRI, use_remainders=False)
    pars_terms = fsqca.minimise(tt, FS_CONDS, FREQ, CONS, PRI, use_remainders=True)
    comp = fsqca.solution_metrics(conds, y, complex_terms)
    pars = fsqca.solution_metrics(conds, y, pars_terms)
    # core conditions: literals of parsimonious terms contained in a complex term
    for t in comp["terms"]:
        core = set()
        for p in pars_terms:
            if all(t["term"].get(k) == v for k, v in p.items()):
                core |= set(p.items())
        t["core"] = [("" if v else "~") + k for k, v in sorted(core)]
        t["peripheral"] = [("" if v else "~") + k for k, v in t["term"].items() if (k, v) not in core]
    tag = ("not_" if negate else "") + outcome
    tt.to_csv(TAB / f"study2_fsqca_truth_table_{tag}.csv", index=False)
    nec.to_csv(TAB / f"study2_fsqca_necessity_{tag}.csv", index=False)
    observed = tt[tt.n >= FREQ]
    return dict(outcome=("~" if negate else "") + outcome, anchors_p95_p50_p05=anchors,
                frequency_threshold=FREQ, consistency_cut=CONS, pri_cut=PRI,
                rows_observed=int(len(observed)), rows_positive=int(((observed.raw_consistency >= CONS) & (observed.pri >= PRI)).sum()),
                cases_in_observed_rows=int(observed.n.sum()),
                necessary_conditions=nec[nec.consistency >= 0.9].to_dict(orient="records"),
                max_necessity=nec.sort_values("consistency", ascending=False).head(3).to_dict(orient="records"),
                complex_solution=comp, parsimonious_solution=pars)


def main():
    t0 = time.time()
    rng = np.random.default_rng(SEED)
    df, audit, sl_pred = load()
    initial = make_model().fit(df)
    rel_initial = initial.reliability(df)
    rel_initial.to_csv(TAB / "study2_reliability_validity_initial.csv")
    htmt_initial_max = float(np.nanmax(initial.htmt(df).to_numpy()))
    refined, dropped = refine_measurement(df)
    BLOCKS.clear()
    BLOCKS.update(refined)
    items = [c for cols in BLOCKS.values() for c in cols]
    m = make_model().fit(df)
    rel = m.reliability(df)
    htmt = m.htmt(df)
    cross = m.cross_loadings(df)
    rel.to_csv(TAB / "study2_reliability_validity.csv")
    htmt.to_csv(TAB / "study2_htmt.csv")
    cross.to_csv(TAB / "study2_cross_loadings.csv")
    cross_ok = all(cross.loc[i].idxmax() == lv for lv, cols in BLOCKS.items() for i in cols)
    est = estimates(m)
    n = len(df)
    boots = []
    for _ in range(N_BOOT):
        d = df.iloc[rng.integers(0, n, n)].reset_index(drop=True)
        boots.append(estimates(make_model().fit(d)))
    boots = pd.DataFrame(boots)
    summary = {k: boot_summary(v, boots[k]) for k, v in est.items()}
    pd.DataFrame(summary).T.to_csv(TAB / "study2_bootstrap_estimates.csv")

    # robustness: exclude predictor straightliners; controls
    keep = ~sl_pred
    m2 = make_model().fit(df[keep].reset_index(drop=True))
    S = m.scores
    ctrl = df[["Age", "Gender", "Work Exp"]].to_numpy(dtype=float)
    preds = ["PE", "EE", "SI", "FC", "HM", "PV", "HAB"]
    b, se, _, _ = ols(S["BI"].to_numpy(), np.column_stack([S[preds].to_numpy(), ctrl]))
    rob = dict(n_excluding_predictor_straightliners=int(keep.sum()),
               paths_excluding_predictor_straightliners={f"{s}->{t}": float(m2.path_coefs.loc[s, t]) for s, t in PATHS},
               r2_excluding=float(m2.r2["BI"]),
               BI_with_controls={nm: dict(b=float(bb), se=float(ss)) for nm, bb, ss in
                                 zip(["const"] + preds + ["Age", "Gender", "WorkExp"], b, se)})

    # discriminant-validity robustness: merge PE and EE into one expectancy construct
    mb = {k: v for k, v in BLOCKS.items() if k not in ("PE", "EE")}
    mb = {"PEE": BLOCKS["PE"] + BLOCKS["EE"], **mb}
    mpaths = [("PEE" if s_ in ("PE", "EE") else s_, t) for s_, t in PATHS]
    mpaths = list(dict.fromkeys(mpaths))
    mm = PLSModel(blocks=mb, paths=mpaths).fit(df)
    mrel = mm.reliability(df)
    rob["merged_PE_EE"] = dict(paths={f"{s_}->{t}": float(mm.path_coefs.loc[s_, t]) for s_, t in mpaths},
                               r2_BI=float(mm.r2["BI"]), ave_PEE=float(mrel.loc["PEE", "ave"]),
                               composite_reliability_PEE=float(mrel.loc["PEE", "composite_reliability"]),
                               htmt_max=float(np.nanmax(mm.htmt(df).to_numpy())))
    # bootstrap CI for the critical HTMT pairs
    hb = {pair: [] for pair in ("EE|PE", "HM|EE")}
    rng_h = np.random.default_rng(SEED + 1)
    for _ in range(min(N_BOOT, 2000)):
        d = df.iloc[rng_h.integers(0, n, n)].reset_index(drop=True)
        H = PLSModel(blocks=BLOCKS, paths=PATHS).htmt(d)
        for pair in hb:
            a_, b_ = pair.split("|")
            hb[pair].append(H.loc[a_, b_])
    rob["htmt_bootstrap_ci"] = {k: [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))] for k, v in hb.items()}

    pp_bi = pls_predict(df, make_model, exo=preds, target="BI", seed=SEED)
    pp_ub = pls_predict(df, make_model, exo=preds, target="UB", seed=SEED)
    pp_bi.to_csv(TAB / "study2_plspredict_BI.csv")
    pp_ub.to_csv(TAB / "study2_plspredict_UB.csv")

    fs_bi = run_fsqca(df, "BI")
    fs_not_bi = run_fsqca(df, "BI", negate=True)
    fs_bi_rob = run_fsqca(df[keep].reset_index(drop=True), "BI")

    results = dict(
        dataset=dict(title="White-Collar Workers' AI Manager Acceptance and Use Dataset", doi="10.17632/2kvrmjppc5.1",
                     licence="CC BY 4.0", source="Mendeley Data"),
        audit=audit, pls_iterations=m.n_iter, reliability=rel.to_dict(orient="index"),
        measurement_refinement=dict(dropped_items=dropped, initial_reliability=rel_initial.to_dict(orient="index"),
                                    initial_htmt_max=htmt_initial_max, final_blocks=BLOCKS),
        htmt_max=float(np.nanmax(htmt.to_numpy())),
        htmt_pairs_over_085=[f"{a}|{b}" for (a, b), v in htmt.stack().items() if v > 0.85],
        htmt_pairs_over_090=[f"{a}|{b}" for (a, b), v in htmt.stack().items() if v > 0.90],
        cross_loadings_ok=bool(cross_ok), r2={k: float(v) for k, v in m.r2.items()},
        f2={f"{s}->{t}": float(v) for (s, t), v in m.f2().items()},
        inner_vif={f"{s}->{t}": float(v) for (s, t), v in m.inner_vif().items()},
        common_method=dict(harman_first_component_share=harman_first_factor_share(df[items]),
                           full_collinearity_vif=full_collinearity_vif(m.scores).to_dict()),
        estimates=summary, robustness=rob,
        plspredict=dict(BI=dict(q2_predict=pp_bi.q2_predict.to_dict(), n_items_pls_beats_lm=int(pp_bi.pls_beats_lm.sum()), n_items=int(len(pp_bi))),
                        UB=dict(q2_predict=pp_ub.q2_predict.to_dict(), n_items_pls_beats_lm=int(pp_ub.pls_beats_lm.sum()), n_items=int(len(pp_ub)))),
        fsqca=dict(BI=fs_bi, not_BI=fs_not_bi, BI_excluding_predictor_straightliners=fs_bi_rob),
        settings=dict(seed=SEED, n_boot=N_BOOT, fsqca_frequency=FREQ, fsqca_consistency=CONS, fsqca_pri=PRI),
        runtime_s=round(time.time() - t0, 1))
    (RES / "study2_results.json").write_text(json.dumps(results, indent=2, default=float))
    figure(summary)
    print(f"Study 2 done in {results['runtime_s']} s")


def figure(summary):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    preds = ["PE", "EE", "SI", "FC", "HM", "PV", "HAB"]
    est = [summary[f"path_{p}_BI"]["estimate"] for p in preds]
    lo = [summary[f"path_{p}_BI"]["ci_low"] for p in preds]
    hi = [summary[f"path_{p}_BI"]["ci_high"] for p in preds]
    fig, ax = plt.subplots(figsize=(6.4, 3.4), dpi=150)
    y = np.arange(len(preds))
    ax.errorbar(est, y, xerr=[np.subtract(est, lo), np.subtract(hi, est)], fmt="o", capsize=3, color="#1F5FA6")
    ax.axvline(0, color="grey", lw=0.8)
    ax.set_yticks(y, [LABELS[p] for p in preds])
    ax.invert_yaxis()
    ax.set_xlabel("Path coefficient on intention to accept an AI manager (95% bootstrap CI)")
    fig.tight_layout()
    fig.savefig(FIG / "study2_paths_BI.png")
    plt.close(fig)


if __name__ == "__main__":
    main()
