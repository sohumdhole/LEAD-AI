"""Build the Power BI gold tables (powerbi/data/*.csv) from the raw data and the results files."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "powerbi/data"
OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(ROOT / "scripts"))
import study1  # noqa: E402
import study2  # noqa: E402

r1 = json.loads((ROOT / "results/study1_results.json").read_text())
r2 = json.loads((ROOT / "results/study2_results.json").read_text())
S1, S2 = "Study 1: digital leadership", "Study 2: AI manager acceptance"
LAB = {**study1.LABELS, **study2.LABELS}
SHORT = {"EAC": "AI collaboration", "AISE": "Self-efficacy", "PAU": "Usefulness", "APA": "Positive affect", "AIC": "Job crafting",
         "DL": "Digital leadership", "PE": "Performance exp.", "EE": "Effort exp.", "SI": "Social influence", "FC": "Facilitating cond.",
         "HM": "Enjoyment", "PV": "Price value", "HAB": "Habit", "BI": "Intention", "UB": "Use"}


def sigtxt(lo, hi):
    return "Significant" if (lo > 0 or hi < 0) else "Not significant"


# ---------- dim_study
pd.DataFrame([
    dict(study=S1, question="When does digital leadership turn employee-AI collaboration into AI job crafting?",
         respondents=r1["audit"]["n_rows"], dataset_doi="10.17632/kc6jv7y589.1", licence="CC BY 4.0",
         r2_main=r1["r2"]["AIC"], r2_secondary=None, main_outcome="AI job crafting"),
    dict(study=S2, question="Would employees accept an AI manager?", respondents=r2["audit"]["n_rows"],
         dataset_doi="10.17632/2kvrmjppc5.1", licence="CC BY 4.0", r2_main=r2["r2"]["BI"], r2_secondary=r2["r2"]["UB"], main_outcome="Intention to accept an AI manager"),
]).to_csv(OUT / "dim_study.csv", index=False)

# ---------- fact_effects (paths, indirect, total)
rows = []
for study, est, paths in ((S1, r1["estimates"], study1.PATHS), (S2, r2["estimates"], study2.PATHS)):
    for s, t in paths:
        e = est[f"path_{s}_{t}"]
        rows.append(dict(study=study, effect_type="1 Direct path", effect=f"{LAB[s]} -> {LAB[t]}", effect_short=f"{SHORT[s]} -> {SHORT[t]}", source=LAB[s], target=LAB[t],
                         estimate=e["estimate"], ci_low=e["ci_low"], ci_high=e["ci_high"], p_boot=e["p_boot"],
                         significance=sigtxt(e["ci_low"], e["ci_high"])))
e1 = r1["estimates"]
for med in study1.MEDIATORS:
    e = e1[f"indirect_{med}"]
    rows.append(dict(study=S1, effect_type="2 Indirect effect", effect=f"Via {LAB[med]}", effect_short=f"Via {SHORT[med]}", source=LAB["EAC"], target=LAB["AIC"],
                     estimate=e["estimate"], ci_low=e["ci_low"], ci_high=e["ci_high"], p_boot=e["p_boot"], significance=sigtxt(e["ci_low"], e["ci_high"])))
for key, lab in (("indirect_total", "Total indirect"), ("direct_EAC_AIC", "Direct"), ("total_EAC_AIC", "Total effect")):
    e = e1[key]
    rows.append(dict(study=S1, effect_type="3 Decomposition", effect=lab, effect_short=lab, source=LAB["EAC"], target=LAB["AIC"], estimate=e["estimate"],
                     ci_low=e["ci_low"], ci_high=e["ci_high"], p_boot=e["p_boot"], significance=sigtxt(e["ci_low"], e["ci_high"])))
e2 = r2["estimates"]
for c in ["PE", "EE", "SI", "FC", "HM", "PV", "HAB"]:
    e = e2[f"indirect_{c}_UB_via_BI"]
    rows.append(dict(study=S2, effect_type="2 Indirect effect", effect=f"{LAB[c]} -> use, via intention", effect_short=f"{SHORT[c]} (via intention)", source=LAB[c], target=LAB["UB"],
                     estimate=e["estimate"], ci_low=e["ci_low"], ci_high=e["ci_high"], p_boot=e["p_boot"], significance=sigtxt(e["ci_low"], e["ci_high"])))
pd.DataFrame(rows).to_csv(OUT / "fact_effects.csv", index=False)

# ---------- fact_measurement
rows = []
for study, rel, f2init in ((S1, r1["reliability"], None), (S2, r2["reliability"], r2["measurement_refinement"]["initial_reliability"])):
    for c, v in rel.items():
        rows.append(dict(study=study, construct=c, construct_label=LAB[c], items=int(v["items"]), cronbach_alpha=v["cronbach_alpha"],
                         rho_a=v["rho_a"], composite_reliability=v["composite_reliability"], ave=v["ave"],
                         min_loading=v["min_loading"], max_loading=v["max_loading"],
                         ave_check="Pass (>= 0.50)" if v["ave"] >= 0.5 else "Fail (< 0.50)",
                         ave_before_refinement=(f2init[c]["ave"] if f2init else v["ave"])))
pd.DataFrame(rows).to_csv(OUT / "fact_measurement.csv", index=False)

# ---------- fact_htmt
rows = []
for study, h in ((S1, r1["htmt"]), (S2, None)):
    if h is None:
        h = pd.read_csv(ROOT / "results/tables/study2_htmt.csv", index_col=0).stack().to_dict()
        h = {f"{a}|{b}": v for (a, b), v in h.items()}
    for pair, v in h.items():
        if v != v:
            continue
        a, b = pair.split("|")
        flag = "1 Below 0.85" if v < 0.85 else ("2 Between 0.85 and 0.90" if v <= 0.90 else "3 Above 0.90")
        rows.append(dict(study=study, pair=f"{a} / {b}", construct_a=LAB[a], construct_b=LAB[b], htmt=v, flag=flag))
pd.DataFrame(rows).to_csv(OUT / "fact_htmt.csv", index=False)

# ---------- fact_conditional (Study 1)
rows = []
lv = {"low": "1 Low (-1 SD)", "mean": "2 Mean", "high": "3 High (+1 SD)"}
for med in study1.MEDIATORS:
    for k, lab in lv.items():
        e = e1[f"cond_indirect_{med}_{k}"]
        rows.append(dict(pathway=LAB[med], digital_leadership=lab, estimate=e["estimate"], ci_low=e["ci_low"], ci_high=e["ci_high"],
                         significance=sigtxt(e["ci_low"], e["ci_high"])))
pd.DataFrame(rows).to_csv(OUT / "fact_conditional.csv", index=False)
pd.DataFrame([dict(pathway=LAB[m], index_moderated_mediation=e1[f"index_modmed_{m}"]["estimate"], ci_low=e1[f"index_modmed_{m}"]["ci_low"],
                   ci_high=e1[f"index_modmed_{m}"]["ci_high"], interaction_path=e1[f"a3_{m}"]["estimate"],
                   significance=sigtxt(e1[f"index_modmed_{m}"]["ci_low"], e1[f"index_modmed_{m}"]["ci_high"])) for m in study1.MEDIATORS]
             ).to_csv(OUT / "fact_modmed.csv", index=False)

# ---------- fact_jn (Study 1)
jn = []
for med in study1.MEDIATORS:
    t = pd.read_csv(ROOT / f"results/tables/study1_johnson_neyman_{med}.csv")
    t.insert(0, "pathway", f"EAC -> {LAB[med]}")
    t["significance"] = np.where(t.significant, "Significant", "Not significant")
    jn.append(t.drop(columns="significant").rename(columns={"z": "digital_leadership_sd"}))
pd.concat(jn).to_csv(OUT / "fact_jn.csv", index=False)

# ---------- Study 1 robustness tables
mic = r1["micom_mga"]
pd.DataFrame([dict(construct=LAB[c], compositional_c=v["c"], c_permutation_5pct=v["c_perm_q05"],
                   compositional_invariance="Yes" if v["compositional_invariance"] else "No",
                   equal_means="Yes" if v["equal_means"] else "No", equal_variances="Yes" if v["equal_variances"] else "No",
                   mean_difference=v["mean_diff"]) for c, v in mic["constructs"].items()]).to_csv(OUT / "fact_micom.csv", index=False)
pd.DataFrame([dict(path=k.replace("->", " -> "), path_short=" -> ".join(SHORT[x] for x in k.split("->")), group_difference=v["diff"], permutation_p=v["p_perm"],
                   significance="Differs by gender" if v["p_perm"] < 0.05 else "No gender difference")
              for k, v in mic["paths"].items()]).to_csv(OUT / "fact_mga.csv", index=False)
cb = r1["cbsem"]
rows = []
for s, t in study1.PATHS:
    k = f"{s}->{t}"
    rows.append(dict(path=f"{LAB[s]} -> {LAB[t]}", path_short=f"{SHORT[s]} -> {SHORT[t]}", pls_sem=e1[f"path_{s}_{t}"]["estimate"],
                     cb_sem=cb["hypothesised"]["paths_std"][k]["beta"]))
pd.DataFrame(rows).to_csv(OUT / "fact_estimator_compare.csv", index=False)
names = {"cfa": "1 Measurement model (CFA)", "hypothesised": "2 Hypothesised model", "full_mediation": "3 Full mediation (no direct path)",
         "dl_as_antecedent": "4 Digital leadership as antecedent"}
pd.DataFrame([dict(model=names[k], chi2=v["chi2"], dof=v["dof"], chi2_per_df=v["chi2"] / v["dof"], cfi=v["cfi"], tli=v["tli"],
                   rmsea=v["rmsea"], bic=v["bic"]) for k, v in cb.items()]).to_csv(OUT / "fact_cbsem_models.csv", index=False)

# ---------- fact_plspredict (both)
rows = []
for study, target, f in ((S1, "AI job crafting", "study1_plspredict_AIC.csv"), (S2, "Intention", "study2_plspredict_BI.csv"),
                         (S2, "Use", "study2_plspredict_UB.csv")):
    t = pd.read_csv(ROOT / "results/tables" / f, index_col=0)
    for item, v in t.iterrows():
        rows.append(dict(study=study, target=target, item=item, q2_predict=v.q2_predict, rmse_pls=v.rmse_pls, rmse_lm=v.rmse_lm,
                         pls_vs_benchmark="PLS better" if v.pls_beats_lm else "Benchmark better"))
pd.DataFrame(rows).to_csv(OUT / "fact_plspredict.csv", index=False)

# ---------- fsQCA tables (Study 2)
rows, tt_rows, nec_rows = [], [], []
for key, outcome in (("BI", "High intention"), ("not_BI", "Low intention")):
    f = r2["fsqca"][key]
    for sol, lab in (("complex_solution", "Complex"), ("parsimonious_solution", "Parsimonious")):
        for i, t in enumerate(f[sol]["terms"], 1):
            rows.append(dict(outcome=outcome, solution=lab, configuration=t["label"].replace("*", " AND ").replace("~", "NOT "),
                             core_conditions=", ".join(t.get("core") or []).replace("~", "NOT ") if lab == "Complex" else "",
                             raw_consistency=t["raw_consistency"], raw_coverage=t["raw_coverage"], unique_coverage=t["unique_coverage"],
                             solution_consistency=f[sol]["solution_consistency"], solution_coverage=f[sol]["solution_coverage"]))
    tag = "BI" if key == "BI" else "not_BI"
    tt = pd.read_csv(ROOT / f"results/tables/study2_fsqca_truth_table_{tag}.csv")
    tt = tt[tt.n >= study2.FREQ].copy()
    conds = study2.FS_CONDS
    tt["configuration"] = tt.apply(lambda r: " ".join(("" if r[c] else "~") + c for c in conds), axis=1)
    tt["sufficient"] = np.where((tt.raw_consistency >= study2.CONS) & (tt.pri >= study2.PRI), "Sufficient", "Not sufficient")
    tt["outcome"] = outcome
    tt_rows.append(tt[["outcome", "configuration", "n", "raw_consistency", "pri", "sufficient"] + conds])
    nec = pd.read_csv(ROOT / f"results/tables/study2_fsqca_necessity_{tag}.csv")
    nec["outcome"] = outcome
    nec["condition_label"] = nec.condition.map(lambda c: ("NOT " if c.startswith("~") else "") + LAB[c.lstrip("~")])
    nec_rows.append(nec)
pd.DataFrame(rows).to_csv(OUT / "fact_fsqca_solutions.csv", index=False)
pd.concat(tt_rows).to_csv(OUT / "fact_truth_table.csv", index=False)
pd.concat(nec_rows).to_csv(OUT / "fact_necessity.csv", index=False)

# ---------- respondents (long item responses) for the explorer
rows = []
d1 = pd.read_excel(ROOT / "data/raw/study1_employee_ai_collaboration.xlsx")
for _, r in d1.iterrows():
    rid = f"S1-{int(r.ID):03d}"
    for c, cols in study1.BLOCKS.items():
        for it in cols:
            rows.append((S1, rid, f"Code {int(r.Gender)}", f"Code {int(r.Age)}", LAB[c], it, int(r[it])))
d2 = pd.read_csv(ROOT / "data/raw/study2_ai_manager_acceptance.csv")
for i, r in d2.iterrows():
    rid = f"S2-{i + 1:03d}"
    for c in study2.CONSTRUCTS:
        for it in [f"{c}{k}" for k in range(1, 6)]:
            rows.append((S2, rid, f"Code {int(r.Gender)}", f"Code {int(r.Age)}", LAB[c], it, int(r[it])))
resp = pd.DataFrame(rows, columns=["study", "respondent_id", "gender_code", "age_group_code", "construct", "item", "response"])
resp["response_label"] = resp.response.map({1: "1 (lowest)", 2: "2", 3: "3", 4: "4", 5: "5 (highest)"})
resp.to_csv(OUT / "fact_responses.csv", index=False)
print({p.name: len(pd.read_csv(p)) for p in sorted(OUT.glob("*.csv"))})
