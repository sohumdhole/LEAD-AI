"""Check that (1) the manuscript is exactly what the current results produce and (2) the qualitative
claims written in the text hold in the results files. Exits non-zero on any mismatch."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from build_manuscript import build  # noqa: E402

errors = []
md_path = ROOT / "manuscript/LEAD-AI_manuscript.md"
if md_path.read_text() != build():
    errors.append("manuscript is stale: run scripts/build_manuscript.py")

r1 = json.loads((ROOT / "results/study1_results.json").read_text())
r2 = json.loads((ROOT / "results/study2_results.json").read_text())
e1, e2 = r1["estimates"], r2["estimates"]


def sig(e):
    return e["ci_low"] > 0 or e["ci_high"] < 0


checks = {
    "S1 HTMT < 0.85": r1["htmt_max"] < 0.85,
    "S1 all AVE >= 0.5": all(v["ave"] >= 0.5 for v in r1["reliability"].values()),
    "S1 moderated mediation AISE and PAU significant, APA not": sig(e1["index_modmed_AISE"]) and sig(e1["index_modmed_PAU"]) and not sig(e1["index_modmed_APA"]),
    "S1 all three indirect effects significant": all(sig(e1[f"indirect_{m}"]) for m in ["AISE", "PAU", "APA"]),
    "S1 AISE vs PAU indirect not different": not sig(e1["diff_indirect_AISE_PAU"]),
    "S1 AISE and PAU indirect larger than APA": sig(e1["diff_indirect_AISE_APA"]) and sig(e1["diff_indirect_PAU_APA"]),
    "S1 controls keep paths to AIC significant": all(abs(v["b"] / v["se"]) > 1.96 for k, v in r1["robustness"]["AIC_with_controls"].items() if k in ["AISE", "PAU", "APA", "EAC"]),
    "S1 MICOM full invariance": all(c["compositional_invariance"] and c["equal_means"] and c["equal_variances"] for c in r1["micom_mga"]["constructs"].values()),
    "S1 no MGA path differences": all(v["p_perm"] > 0.05 for v in r1["micom_mga"]["paths"].values()),
    "S1 Q2predict positive": all(v > 0 for v in r1["plspredict"]["q2_predict"].values()),
    "S2 all final AVE >= 0.5": all(v["ave"] >= 0.5 for v in r2["reliability"].values()),
    "S2 SI -> BI not significant": not sig(e2["path_SI_BI"]),
    "S2 HAB, HM, FC, PE -> BI significant": all(sig(e2[f"path_{c}_BI"]) for c in ["HAB", "HM", "FC", "PE"]),
    "S2 EE and PV -> BI not significant": not sig(e2["path_EE_BI"]) and not sig(e2["path_PV_BI"]),
    "S2 controls: same four predictors significant": all(abs(v["b"] / v["se"]) > 1.96 for k, v in r2["robustness"]["BI_with_controls"].items() if k in ["HAB", "HM", "FC", "PE"]) and all(abs(v["b"] / v["se"]) < 1.96 for k, v in r2["robustness"]["BI_with_controls"].items() if k in ["EE", "SI", "PV"]),
    "S2 no necessary condition for BI": len(r2["fsqca"]["BI"]["necessary_conditions"]) == 0,
    "S2 Q2predict positive": all(v > 0 for k in ["BI", "UB"] for v in r2["plspredict"][k]["q2_predict"].values()),
    "S2 HTMT EE|PE CI includes 1": r2["robustness"]["htmt_bootstrap_ci"]["EE|PE"][1] > 1,
}
for name, ok in checks.items():
    print(("PASS " if ok else "FAIL ") + name)
    if not ok:
        errors.append(name)
if errors:
    print("ERRORS:", errors)
    sys.exit(1)
print("All manuscript checks passed.")
