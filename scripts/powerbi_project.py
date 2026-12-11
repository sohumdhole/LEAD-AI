"""Generate the Power BI project (powerbi/LEAD-AI.pbip): TMDL semantic model + 8-page report.
Run scripts/powerbi_data.py first. Open LEAD-AI.pbip in Power BI Desktop, set the DataFolder parameter to
your powerbi/data folder (ending with a backslash), then Refresh."""
import json
import os
import uuid
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parents[1]
ROOT = str(BASE / "powerbi")
NAME = "LEAD-AI"
SM = f"{ROOT}/{NAME}.SemanticModel"
RP = f"{ROOT}/{NAME}.Report"
os.makedirs(f"{SM}/definition/tables", exist_ok=True)
os.makedirs(RP, exist_ok=True)
g = lambda: str(uuid.uuid5(uuid.NAMESPACE_URL, f"lead-ai/{next(_ctr)}"))
import itertools
_ctr = itertools.count()

S1, S2 = "Study 1: digital leadership", "Study 2: AI manager acceptance"
TABLES = ["dim_study", "fact_effects", "fact_measurement", "fact_htmt", "fact_conditional", "fact_modmed", "fact_jn",
          "fact_micom", "fact_mga", "fact_estimator_compare", "fact_cbsem_models", "fact_plspredict",
          "fact_fsqca_solutions", "fact_truth_table", "fact_necessity", "fact_responses"]
STUDY_LINKED = ["fact_effects", "fact_measurement", "fact_htmt", "fact_plspredict", "fact_responses"]
TEXT = {"study", "question", "dataset_doi", "licence", "main_outcome", "effect_type", "effect", "source", "target",
        "significance", "construct", "construct_label", "ave_check", "pair", "construct_a", "construct_b", "flag", "pathway",
        "digital_leadership", "compositional_invariance", "equal_means", "equal_variances", "path", "model", "item",
        "pls_vs_benchmark", "outcome", "solution", "configuration", "core_conditions", "sufficient", "condition",
        "condition_label", "effect_short", "path_short", "respondent_id", "gender_code", "age_group_code", "response_label"}
INT = {"respondents", "items", "dof", "n", "response", "PE", "EE", "SI", "FC", "HM", "PV", "HAB"}
NOSUM = TEXT | {"digital_leadership_sd", "respondents", "items", "dof", "PE", "EE", "SI", "FC", "HM", "PV", "HAB"}

def CF(measure, *conds):
    return f"CALCULATE({measure}, {', '.join(conds)})"

EST = "AVERAGE(fact_effects[estimate])"
MEASURES = {
    "dim_study": [("Respondents (Study 1)", CF("SUM(dim_study[respondents])", f'dim_study[study] = "{S1}"'), "0"),
                  ("Respondents (Study 2)", CF("SUM(dim_study[respondents])", f'dim_study[study] = "{S2}"'), "0"),
                  ("R2 job crafting", CF("MAX(dim_study[r2_main])", f'dim_study[study] = "{S1}"'), "0.0%"),
                  ("R2 intention", CF("MAX(dim_study[r2_main])", f'dim_study[study] = "{S2}"'), "0.0%"),
                  ("R2 use", CF("MAX(dim_study[r2_secondary])", f'dim_study[study] = "{S2}"'), "0.0%")],
    "fact_effects": [("Effect estimate", EST, "+0.000;-0.000;0.000"),
                     ("CI lower", "AVERAGE(fact_effects[ci_low])", "+0.000;-0.000;0.000"),
                     ("CI upper", "AVERAGE(fact_effects[ci_high])", "+0.000;-0.000;0.000"),
                     ("Bootstrap p", "AVERAGE(fact_effects[p_boot])", "0.000"),
                     ("Significant effects", CF("COUNTROWS(fact_effects)", 'fact_effects[significance] = "Significant"'), "0"),
                     ("Indirect effect (Study 1)", CF(EST, 'fact_effects[effect_type] = "2 Indirect effect"', f'fact_effects[study] = "{S1}"'), "+0.000;-0.000;0.000"),
                     ("Path (Study 1)", CF(EST, 'fact_effects[effect_type] = "1 Direct path"', f'fact_effects[study] = "{S1}"'), "+0.000;-0.000;0.000"),
                     ("Path to intention", CF(EST, 'fact_effects[effect_type] = "1 Direct path"', 'fact_effects[target] = "Behavioural intention"'), "+0.000;-0.000;0.000"),
                     ("Indirect effect on use", CF(EST, 'fact_effects[effect_type] = "2 Indirect effect"', f'fact_effects[study] = "{S2}"'), "+0.000;-0.000;0.000"),
                     ("Total indirect effect", CF(EST, 'fact_effects[effect] = "Total indirect"'), "+0.000;-0.000;0.000"),
                     ("Direct effect", CF(EST, 'fact_effects[effect] = "Direct"'), "+0.000;-0.000;0.000"),
                     ("Total effect", CF(EST, 'fact_effects[effect] = "Total effect"'), "+0.000;-0.000;0.000")],
    "fact_measurement": [("AVE value", "AVERAGE(fact_measurement[ave])", "0.000"),
                         ("AVE before refinement", "AVERAGE(fact_measurement[ave_before_refinement])", "0.000"),
                         ("Cronbach alpha", "AVERAGE(fact_measurement[cronbach_alpha])", "0.000"),
                         ("rho_A value", "AVERAGE(fact_measurement[rho_a])", "0.000"),
                         ("Composite reliability", "AVERAGE(fact_measurement[composite_reliability])", "0.000"),
                         ("Lowest loading", "MIN(fact_measurement[min_loading])", "0.000"),
                         ("Lowest AVE", "MIN(fact_measurement[ave])", "0.000"),
                         ("Constructs", "COUNTROWS(fact_measurement)", "0"),
                         ("Constructs passing AVE", CF("COUNTROWS(fact_measurement)", 'fact_measurement[ave_check] = "Pass (>= 0.50)"'), "0")],
    "fact_htmt": [("HTMT value", "AVERAGE(fact_htmt[htmt])", "0.000"),
                  ("Highest HTMT", "MAX(fact_htmt[htmt])", "0.000"),
                  ("HTMT pairs", "COUNTROWS(fact_htmt) + 0", "0"),
                  ("Pairs above 0.90", CF("COUNTROWS(fact_htmt)", 'fact_htmt[flag] = "3 Above 0.90"'), "0"),
                  ("HTMT performance vs effort expectancy", CF("MAX(fact_htmt[htmt])", 'fact_htmt[pair] = "EE / PE"'), "0.000")],
    "fact_conditional": [("Conditional indirect effect", "AVERAGE(fact_conditional[estimate])", "+0.000;-0.000;0.000"),
                         ("Conditional CI lower", "AVERAGE(fact_conditional[ci_low])", "+0.000;-0.000;0.000"),
                         ("Conditional CI upper", "AVERAGE(fact_conditional[ci_high])", "+0.000;-0.000;0.000")],
    "fact_modmed": [("Index of moderated mediation", "AVERAGE(fact_modmed[index_moderated_mediation])", "+0.000;-0.000;0.000"),
                    ("Index: self-efficacy route", CF("AVERAGE(fact_modmed[index_moderated_mediation])", 'fact_modmed[pathway] = "AI self-efficacy"'), "+0.000;-0.000;0.000"),
                    ("Index: usefulness route", CF("AVERAGE(fact_modmed[index_moderated_mediation])", 'fact_modmed[pathway] = "Perceived AI usefulness"'), "+0.000;-0.000;0.000"),
                    ("Index: affect route", CF("AVERAGE(fact_modmed[index_moderated_mediation])", 'fact_modmed[pathway] = "Activated positive affect"'), "+0.000;-0.000;0.000")],
    "fact_jn": [("Conditional effect", "AVERAGE(fact_jn[effect])", "+0.000;-0.000;0.000"),
                ("JN lower bound", "AVERAGE(fact_jn[ci_low])", "+0.000;-0.000;0.000"),
                ("JN upper bound", "AVERAGE(fact_jn[ci_high])", "+0.000;-0.000;0.000")],
    "fact_micom": [("Constructs fully invariant", 'COUNTROWS(FILTER(fact_micom, fact_micom[compositional_invariance] = "Yes" && fact_micom[equal_means] = "Yes" && fact_micom[equal_variances] = "Yes")) + 0', "0"),
                   ("Compositional correlation", "AVERAGE(fact_micom[compositional_c])", "0.0000")],
    "fact_mga": [("Group difference", "AVERAGE(fact_mga[group_difference])", "+0.000;-0.000;0.000"),
                 ("Paths differing by gender", CF("COUNTROWS(fact_mga)", 'fact_mga[significance] = "Differs by gender"'), "0"),
                 ("Smallest permutation p", "MIN(fact_mga[permutation_p])", "0.000")],
    "fact_estimator_compare": [("PLS-SEM estimate", "AVERAGE(fact_estimator_compare[pls_sem])", "+0.000;-0.000;0.000"),
                               ("CB-SEM estimate", "AVERAGE(fact_estimator_compare[cb_sem])", "+0.000;-0.000;0.000")],
    "fact_cbsem_models": [("CFI value", "AVERAGE(fact_cbsem_models[cfi])", "0.000"),
                          ("TLI value", "AVERAGE(fact_cbsem_models[tli])", "0.000"),
                          ("RMSEA value", "AVERAGE(fact_cbsem_models[rmsea])", "0.000"),
                          ("Chi-square per df", "AVERAGE(fact_cbsem_models[chi2_per_df])", "0.00"),
                          ("CFI of measurement model", CF("MAX(fact_cbsem_models[cfi])", 'fact_cbsem_models[model] = "1 Measurement model (CFA)"'), "0.000")],
    "fact_plspredict": [("Q2 predict", "AVERAGE(fact_plspredict[q2_predict])", "0.000"),
                        ("RMSE PLS", "AVERAGE(fact_plspredict[rmse_pls])", "0.000"),
                        ("RMSE benchmark", "AVERAGE(fact_plspredict[rmse_lm])", "0.000"),
                        ("Items where PLS beats benchmark", CF("COUNTROWS(fact_plspredict)", 'fact_plspredict[pls_vs_benchmark] = "PLS better"'), "0"),
                        ("Items predicted", "COUNTROWS(fact_plspredict)", "0"),
                        ("RMSE PLS (Study 1)", CF("AVERAGE(fact_plspredict[rmse_pls])", f'fact_plspredict[study] = "{S1}"'), "0.000"),
                        ("RMSE benchmark (Study 1)", CF("AVERAGE(fact_plspredict[rmse_lm])", f'fact_plspredict[study] = "{S1}"'), "0.000"),
                        ("Study 1 items where PLS wins", CF("COUNTROWS(fact_plspredict)", 'fact_plspredict[pls_vs_benchmark] = "PLS better"', f'fact_plspredict[study] = "{S1}"') + " + 0", "0"),
                        ("Q2 predict (Study 2)", CF("AVERAGE(fact_plspredict[q2_predict])", f'fact_plspredict[study] = "{S2}"'), "0.000")],
    "fact_fsqca_solutions": [("Raw consistency", "AVERAGE(fact_fsqca_solutions[raw_consistency])", "0.000"),
                             ("Raw coverage", "AVERAGE(fact_fsqca_solutions[raw_coverage])", "0.000"),
                             ("Unique coverage", "AVERAGE(fact_fsqca_solutions[unique_coverage])", "0.000"),
                             ("Acceptance recipe consistency", CF("MAX(fact_fsqca_solutions[solution_consistency])", 'fact_fsqca_solutions[outcome] = "High intention"', 'fact_fsqca_solutions[solution] = "Complex"'), "0.000"),
                             ("Acceptance recipe coverage", CF("MAX(fact_fsqca_solutions[solution_coverage])", 'fact_fsqca_solutions[outcome] = "High intention"', 'fact_fsqca_solutions[solution] = "Complex"'), "0.000"),
                             ("Rejection recipes coverage", CF("MAX(fact_fsqca_solutions[solution_coverage])", 'fact_fsqca_solutions[outcome] = "Low intention"', 'fact_fsqca_solutions[solution] = "Parsimonious"'), "0.000")],
    "fact_truth_table": [("Cases", "SUM(fact_truth_table[n])", "0"),
                         ("Row consistency", "AVERAGE(fact_truth_table[raw_consistency])", "0.000"),
                         ("PRI value", "AVERAGE(fact_truth_table[pri])", "0.000"),
                         ("Sufficient rows", CF("COUNTROWS(fact_truth_table)", 'fact_truth_table[sufficient] = "Sufficient"'), "0")],
    "fact_necessity": [("Necessity consistency", "AVERAGE(fact_necessity[consistency])", "0.000"),
                       ("Necessity coverage", "AVERAGE(fact_necessity[coverage])", "0.000")],
    "fact_responses": [("Respondents", "DISTINCTCOUNT(fact_responses[respondent_id])", "0"),
                       ("Answers", "COUNTROWS(fact_responses)", "#,0"),
                       ("Mean response", "AVERAGE(fact_responses[response])", "0.00"),
                       ("Share answering 4 or 5", "DIVIDE(CALCULATE(COUNTROWS(fact_responses), fact_responses[response] >= 4), COUNTROWS(fact_responses))", "0%")],
}

def coltype(c):
    if c in TEXT: return "string", "Text.Type"
    if c in INT: return "int64", "Int64.Type"
    return "double", "type number"

open(f"{SM}/definition.pbism", "w").write(json.dumps({"version": "4.0", "settings": {}}, indent=2))
open(f"{SM}/definition/database.tmdl", "w").write("database\n\tcompatibilityLevel: 1567\n\n")
model = "model Model\n\tculture: en-US\n\tdefaultPowerBIDataSourceVersion: powerBI_V3\n\tsourceQueryCulture: en-IE\n\tdataAccessOptions\n\t\tlegacyRedirects\n\t\treturnErrorValuesAsNull\n\n"
model += "".join(f"ref table {t}\n" for t in TABLES) + "\nref expression DataFolder\n\n"
open(f"{SM}/definition/model.tmdl", "w").write(model)
open(f"{SM}/definition/expressions.tmdl", "w").write(
    'expression DataFolder = "C:\\Users\\Sohum\\OneDrive\\Documents\\LEAD-AI\\powerbi\\data\\" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]\n'
    f"\tlineageTag: {g()}\n\n\tannotation PBI_ResultType = Text\n\n")
for t in TABLES:
    df = pd.read_csv(f"{ROOT}/data/{t}.csv", nrows=50)
    lines = [f"table {t}", f"\tlineageTag: {g()}", ""]
    for name, expr, fmt in MEASURES.get(t, []):
        if expr.startswith("CALCULATE(COUNTROWS") and not expr.endswith("+ 0"):
            expr += " + 0"  # show 0 instead of (Blank)
        lines += [f"\tmeasure '{name}' = {expr}", f"\t\tformatString: {fmt}", f"\t\tlineageTag: {g()}", ""]
    types = []
    for c in df.columns:
        dt, mt = coltype(c)
        lines += [f"\tcolumn {c}", f"\t\tdataType: {dt}"] + (["\t\tformatString: 0.000"] if dt == "double" else []) + [f"\t\tlineageTag: {g()}",
                  f"\t\tsummarizeBy: {'none' if c in NOSUM else 'sum'}", f"\t\tsourceColumn: {c}", "",
                  "\t\tannotation SummarizationSetBy = Automatic", ""]
        types.append(f'{{"{c}", {mt}}}')
    m = ["let",
         f'    Source = Csv.Document(File.Contents(DataFolder & "{t}.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),',
         "    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),",
         f'    Typed = Table.TransformColumnTypes(Promoted, {{{", ".join(types)}}}, "en-US")',
         "in", "    Typed"]
    lines += [f"\tpartition {t} = m", "\t\tmode: import", "\t\tsource ="] + [f"\t\t\t\t{l}" for l in m] + ["", "\tannotation PBI_ResultType = Table", ""]
    open(f"{SM}/definition/tables/{t}.tmdl", "w").write("\n".join(lines) + "\n")
rels = []
for t in STUDY_LINKED:
    rels += [f"relationship {g()}", f"\tfromColumn: {t}.study", "\ttoColumn: dim_study.study", ""]
open(f"{SM}/definition/relationships.tmdl", "w").write("\n".join(rels) + "\n")

# ---------- report (legacy report.json layout, as in the KARST-WSI project that opens in Power BI Desktop)
def ref(kind, table, prop):
    return dict(kind=kind, table=table, prop=prop, alias=f"t{TABLES.index(table)}", qref=f"{table}.{prop}")
C = lambda t, p: ref("Column", t, p); M = lambda t, p: ref("Measure", t, p)

L = lambda v: {"expr": {"Literal": {"Value": v}}}
S = lambda v: L(f"'{v}'")
COL = lambda h: {"solid": {"color": S(h)}}
BG, CARD_BORDER, INK, MUTED = "#F4F6FA", "#E3E8EF", "#1F2937", "#5B6576"

def fill_measure(qref, h): return {"properties": {"fill": COL(h)}, "selector": {"metadata": qref}}
def fill_value(table, col, val, h):
    return {"properties": {"fill": COL(h)}, "selector": {"data": [{"scopeId": {"Comparison": {"ComparisonKind": 0,
            "Left": {"Column": {"Expression": {"SourceRef": {"Entity": table}}, "Property": col}}, "Right": {"Literal": {"Value": f"'{val}'"}}}}}]}}
def fill_all(h): return {"properties": {"fill": COL(h)}}

def visual(vtype, x, y, w, h, roles, title, objects=None, sort=None, card=False):
    froms, seen, selects, proj = [], set(), [], {}
    for role, items in roles.items():
        proj[role] = []
        for it in items:
            if it["table"] not in seen:
                seen.add(it["table"]); froms.append({"Name": it["alias"], "Entity": it["table"], "Type": 0})
            sel = {it["kind"]: {"Expression": {"SourceRef": {"Source": it["alias"]}}, "Property": it["prop"]}, "Name": it["qref"]}
            if sel not in selects: selects.append(sel)
            proj[role].append({"queryRef": it["qref"]} | ({"active": True} if role in ("Category", "Rows") else {}))
    vc = {"title": [{"properties": {"show": L("false" if vtype == "textbox" else "true"), "text": S(title),
                                    "fontColor": COL(INK), "fontSize": L("11D"), "bold": L("true")}}],
          "background": [{"properties": {"show": L("true"), "color": COL("#FFFFFF"), "transparency": L("0D")}}],
          "border": [{"properties": {"show": L("true"), "color": COL(CARD_BORDER), "radius": L("10D")}}],
          "dropShadow": [{"properties": {"show": L("true"), "preset": S("BottomRight")}}],
          "padding": [{"properties": {"top": L("6D"), "bottom": L("6D"), "left": L("8D"), "right": L("8D")}}]}
    sv = {"visualType": vtype, "drillFilterOtherVisuals": True, "vcObjects": vc}
    if roles:
        sv["projections"] = proj
        q = {"Version": 2, "From": froms, "Select": selects}
        if sort:
            it, d = sort
            q["OrderBy"] = [{"Direction": d, "Expression": {it["kind"]: {"Expression": {"SourceRef": {"Source": it["alias"]}}, "Property": it["prop"]}}}]
        sv["prototypeQuery"] = q
    objs = dict(objects or {})
    if card:
        objs.setdefault("labels", [{"properties": {"color": COL(card), "fontSize": L("26D")}}])
        objs.setdefault("categoryLabels", [{"properties": {"show": L("false")}}])
    if vtype in ("tableEx", "pivotTable"):
        objs.setdefault("total", [{"properties": {"totals": L("false")}}])
        objs.setdefault("subTotals", [{"properties": {"rowSubtotals": L("false"), "columnSubtotals": L("false")}}]) if vtype == "pivotTable" else None
    if vtype == "slicer":
        objs.setdefault("data", [{"properties": {"mode": S("Dropdown")}}])
        objs.setdefault("header", [{"properties": {"show": L("false")}}])
    if objs: sv["objects"] = objs
    cfg = {"name": g().replace("-", "")[:20], "layouts": [{"id": 0, "position": {"x": x, "y": y, "z": 0, "width": w, "height": h}}],
           "singleVisual": sv}
    return {"x": x, "y": y, "z": 0, "width": w, "height": h, "config": json.dumps(cfg), "filters": "[]"}

def header(title, sub, accent):
    paras = [{"textRuns": [{"value": title, "textStyle": {"fontWeight": "bold", "fontSize": "20pt", "color": "#FFFFFF"}}]},
             {"textRuns": [{"value": sub, "textStyle": {"fontSize": "10pt", "color": "#E8EEF6"}}]}]
    v = visual("textbox", 0, 0, 1280, 62, {}, title, objects={"general": [{"properties": {"paragraphs": paras}}]})
    cfg = json.loads(v["config"]); vc = cfg["singleVisual"]["vcObjects"]
    vc["background"] = [{"properties": {"show": L("true"), "color": COL(accent), "transparency": L("0D")}}]
    vc["border"] = [{"properties": {"show": L("false")}}]; vc["dropShadow"] = [{"properties": {"show": L("false")}}]
    v["config"] = json.dumps(cfg); return v

pages = []
def page(name, title, sub, accent, vs):
    cfg = {"objects": {"background": [{"properties": {"color": COL(BG), "transparency": L("0D")}}],
                       "outspace": [{"properties": {"color": COL(BG)}}]}}
    pages.append({"name": g().replace("-", "")[:20], "displayName": name, "displayOption": 1, "width": 1280, "height": 720,
                  "filters": "[]", "config": json.dumps(cfg), "visualContainers": [header(title, sub, accent)] + vs})

def labels_on(color=MUTED): return [{"properties": {"show": L("true"), "color": COL(color)}}]
LEG_TOP = [{"properties": {"show": L("true"), "position": S("Top")}}]
SIG = {"Significant": "#1F5FA6", "Not significant": "#B8C0CC"}
sig_fill = lambda t: [fill_value(t, "significance", k, v) for k, v in SIG.items()]
STUDYC = {S1: "#0B6E99", S2: "#C2410C"}
ROUTE = {"AI self-efficacy": "#1F5FA6", "Perceived AI usefulness": "#2A9D8F", "Activated positive affect": "#D98E04"}
ATTR = "Data: Mendeley Data 10.17632/kc6jv7y589.1 and 10.17632/2kvrmjppc5.1 (CC BY 4.0). Secondary analysis; preprint, not peer reviewed."

# 1 Overview
A = "#1F3B73"
page("1 Overview", "LEAD-AI: human-AI collaboration and leadership", f"Two robustness-first secondary analyses.  {ATTR}", A, [
    visual("card", 20, 74, 240, 92, {"Values": [M("dim_study", "Respondents (Study 1)")]}, "Employees, Study 1", card=STUDYC[S1]),
    visual("card", 270, 74, 240, 92, {"Values": [M("fact_modmed", "Index: self-efficacy route")]}, "Leadership boost, self-efficacy route", card="#1F5FA6"),
    visual("card", 520, 74, 240, 92, {"Values": [M("dim_study", "R2 job crafting")]}, "Job crafting explained (R2)", card="#2A9D8F"),
    visual("card", 770, 74, 240, 92, {"Values": [M("dim_study", "Respondents (Study 2)")]}, "Employees, Study 2", card=STUDYC[S2]),
    visual("card", 1020, 74, 240, 92, {"Values": [M("dim_study", "R2 intention")]}, "AI-manager intention explained (R2)", card="#C2410C"),
    visual("clusteredBarChart", 20, 178, 400, 260, {"Category": [C("fact_effects", "effect_short")], "Y": [M("fact_effects", "Indirect effect (Study 1)")]},
           "Study 1: indirect routes from AI collaboration to job crafting", objects={"dataPoint": [fill_all("#1F5FA6")], "labels": labels_on()},
           sort=(M("fact_effects", "Indirect effect (Study 1)"), 2)),
    visual("clusteredColumnChart", 430, 178, 400, 260, {"Category": [C("fact_conditional", "digital_leadership")], "Series": [C("fact_conditional", "pathway")],
           "Y": [M("fact_conditional", "Conditional indirect effect")]}, "Study 1: indirect effects at low, mean and high digital leadership",
           objects={"dataPoint": [fill_value("fact_conditional", "pathway", k, v) for k, v in ROUTE.items()], "legend": LEG_TOP}),
    visual("clusteredBarChart", 840, 178, 420, 260, {"Category": [C("fact_effects", "source")], "Y": [M("fact_effects", "Path to intention")]},
           "Study 2: what drives intention to accept an AI manager", objects={"dataPoint": [fill_all("#C2410C")], "labels": labels_on()},
           sort=(M("fact_effects", "Path to intention"), 2)),
    visual("tableEx", 20, 448, 600, 258, {"Values": [C("dim_study", "study"), C("dim_study", "question"), C("dim_study", "respondents"),
           C("dim_study", "dataset_doi"), C("dim_study", "licence")]}, "The two studies"),
    visual("tableEx", 630, 448, 630, 258, {"Values": [C("fact_fsqca_solutions", "outcome"), C("fact_fsqca_solutions", "solution"),
           C("fact_fsqca_solutions", "configuration"), M("fact_fsqca_solutions", "Raw consistency"), M("fact_fsqca_solutions", "Raw coverage")]},
           "Study 2 recipes (fsQCA): acceptance needs everything, rejection needs one gap"),
])

# 2 Measurement quality
A = "#0F766E"
page("2 Measurement quality", "Measurement quality", "Reliability, convergent validity (AVE) and discriminant validity (HTMT). Use the study slicer.", A, [
    visual("slicer", 20, 74, 320, 80, {"Values": [C("dim_study", "study")]}, "Study"),
    visual("card", 350, 74, 220, 80, {"Values": [M("fact_measurement", "Constructs passing AVE")]}, "Constructs with AVE >= 0.50", card=A),
    visual("card", 580, 74, 220, 80, {"Values": [M("fact_measurement", "Lowest AVE")]}, "Lowest AVE", card="#2A9D8F"),
    visual("card", 810, 74, 220, 80, {"Values": [M("fact_htmt", "Highest HTMT")]}, "Highest HTMT", card="#B91C1C"),
    visual("card", 1040, 74, 220, 80, {"Values": [M("fact_htmt", "Pairs above 0.90")]}, "Construct pairs with HTMT > 0.90", card="#B91C1C"),
    visual("tableEx", 20, 164, 640, 270, {"Values": [C("fact_measurement", "construct_label"), C("fact_measurement", "items"), M("fact_measurement", "Cronbach alpha"),
           M("fact_measurement", "rho_A value"), M("fact_measurement", "Composite reliability"), M("fact_measurement", "AVE value"), M("fact_measurement", "Lowest loading")]},
           "Reliability and validity by construct"),
    visual("clusteredBarChart", 670, 164, 590, 270, {"Category": [C("fact_measurement", "construct_label")],
           "Y": [M("fact_measurement", "AVE before refinement"), M("fact_measurement", "AVE value")]},
           "AVE before and after item refinement (threshold 0.50)", objects={"dataPoint": [fill_measure("fact_measurement.AVE before refinement", "#B8C0CC"),
           fill_measure("fact_measurement.AVE value", A)], "legend": LEG_TOP}),
    visual("clusteredBarChart", 20, 444, 640, 262, {"Category": [C("fact_htmt", "pair")], "Series": [C("fact_htmt", "flag")], "Y": [M("fact_htmt", "HTMT value")]},
           "HTMT by construct pair (below 0.85 is good)", objects={"dataPoint": [fill_value("fact_htmt", "flag", "1 Below 0.85", "#2A9D8F"),
           fill_value("fact_htmt", "flag", "2 Between 0.85 and 0.90", "#D98E04"), fill_value("fact_htmt", "flag", "3 Above 0.90", "#B91C1C")], "legend": LEG_TOP},
           sort=(M("fact_htmt", "HTMT value"), 2)),
    visual("donutChart", 670, 444, 590, 262, {"Category": [C("fact_htmt", "flag")], "Y": [M("fact_htmt", "HTMT pairs")]}, "Number of construct pairs by HTMT band",
           objects={"dataPoint": [fill_value("fact_htmt", "flag", "1 Below 0.85", "#2A9D8F"), fill_value("fact_htmt", "flag", "2 Between 0.85 and 0.90", "#D98E04"),
           fill_value("fact_htmt", "flag", "3 Above 0.90", "#B91C1C")]}),
])

# 3 Study 1 mediation
A = "#1F5FA6"
page("3 Study 1 mediation", "Study 1: how AI collaboration becomes job crafting", "PLS-SEM, 5,000 bootstrap resamples. Routes: can do (self-efficacy), reason to (usefulness), energised to (affect).", A, [
    visual("slicer", 20, 74, 260, 80, {"Values": [C("dim_study", "study")]}, "Study (for the table)"),
    visual("card", 290, 74, 235, 80, {"Values": [M("fact_effects", "Direct effect")]}, "Direct effect", card=A),
    visual("card", 535, 74, 235, 80, {"Values": [M("fact_effects", "Total indirect effect")]}, "Total indirect effect", card="#2A9D8F"),
    visual("card", 780, 74, 235, 80, {"Values": [M("fact_effects", "Total effect")]}, "Total effect", card=INK),
    visual("card", 1025, 74, 235, 80, {"Values": [M("dim_study", "R2 job crafting")]}, "Job crafting explained (R2)", card="#D98E04"),
    visual("clusteredBarChart", 20, 164, 620, 300, {"Category": [C("fact_effects", "effect_short")], "Series": [C("fact_effects", "significance")],
           "Y": [M("fact_effects", "Path (Study 1)")]}, "Structural paths (dark = 95% CI excludes zero)",
           objects={"dataPoint": sig_fill("fact_effects"), "legend": LEG_TOP}, sort=(M("fact_effects", "Path (Study 1)"), 2)),
    visual("clusteredColumnChart", 650, 164, 610, 300, {"Category": [C("fact_effects", "effect_short")], "Y": [M("fact_effects", "Indirect effect (Study 1)")]},
           "Indirect effects by route", objects={"dataPoint": [fill_all("#2A9D8F")], "labels": labels_on()}),
    visual("tableEx", 20, 474, 1240, 232, {"Values": [C("fact_effects", "effect_type"), C("fact_effects", "effect"), M("fact_effects", "Effect estimate"),
           M("fact_effects", "CI lower"), M("fact_effects", "CI upper"), M("fact_effects", "Bootstrap p"), C("fact_effects", "significance")]},
           "Estimates with 95% bootstrap intervals (choose the study above)"),
])

# 4 Study 1 digital leadership
A = "#D97706"
page("4 Digital leadership", "Study 1: when digital leadership makes the difference", "Moderated mediation (two-stage). Johnson-Neyman regions are in results/tables and the preprint.", A, [
    visual("card", 20, 74, 400, 80, {"Values": [M("fact_modmed", "Index: self-efficacy route")]}, "Index of moderated mediation: self-efficacy", card=ROUTE["AI self-efficacy"]),
    visual("card", 430, 74, 410, 80, {"Values": [M("fact_modmed", "Index: usefulness route")]}, "Index of moderated mediation: usefulness", card=ROUTE["Perceived AI usefulness"]),
    visual("card", 850, 74, 410, 80, {"Values": [M("fact_modmed", "Index: affect route")]}, "Index of moderated mediation: affect", card=ROUTE["Activated positive affect"]),
    visual("clusteredColumnChart", 20, 164, 1240, 300, {"Category": [C("fact_conditional", "digital_leadership")], "Series": [C("fact_conditional", "pathway")],
           "Y": [M("fact_conditional", "Conditional indirect effect")]}, "Conditional indirect effects on job crafting",
           objects={"dataPoint": [fill_value("fact_conditional", "pathway", k, v) for k, v in ROUTE.items()], "legend": LEG_TOP}),
    visual("tableEx", 20, 474, 760, 232, {"Values": [C("fact_conditional", "pathway"), C("fact_conditional", "digital_leadership"),
           M("fact_conditional", "Conditional indirect effect"), M("fact_conditional", "Conditional CI lower"), M("fact_conditional", "Conditional CI upper"),
           C("fact_conditional", "significance")]}, "Conditional indirect effects with 95% bootstrap intervals"),
    visual("tableEx", 790, 474, 470, 232, {"Values": [C("fact_modmed", "pathway"), M("fact_modmed", "Index of moderated mediation"),
           C("fact_modmed", "ci_low"), C("fact_modmed", "ci_high"), C("fact_modmed", "significance")]}, "Index of moderated mediation"),
])

# 5 Study 1 robustness
A = "#6D28D9"
page("5 Study 1 robustness", "Study 1: does the result survive?", "Second estimator (CB-SEM), alternative models, gender invariance (MICOM) and out-of-sample prediction (PLSpredict).", A, [
    visual("card", 20, 74, 300, 80, {"Values": [M("fact_cbsem_models", "CFI of measurement model")]}, "CFA fit (CFI)", card=A),
    visual("card", 330, 74, 300, 80, {"Values": [M("fact_micom", "Constructs fully invariant")]}, "Constructs invariant across gender (of 6)", card="#2A9D8F"),
    visual("card", 640, 74, 300, 80, {"Values": [M("fact_mga", "Paths differing by gender")]}, "Paths differing by gender", card=INK),
    visual("card", 950, 74, 310, 80, {"Values": [M("fact_plspredict", "Study 1 items where PLS wins")]}, "Job-crafting items where PLS out-predicts (of 6)", card="#D98E04"),
    visual("clusteredBarChart", 20, 164, 620, 300, {"Category": [C("fact_estimator_compare", "path_short")],
           "Y": [M("fact_estimator_compare", "PLS-SEM estimate"), M("fact_estimator_compare", "CB-SEM estimate")]}, "Same paths, two estimators",
           objects={"dataPoint": [fill_measure("fact_estimator_compare.PLS-SEM estimate", A), fill_measure("fact_estimator_compare.CB-SEM estimate", "#B8C0CC")], "legend": LEG_TOP}),
    visual("tableEx", 650, 164, 610, 150, {"Values": [C("fact_cbsem_models", "model"), M("fact_cbsem_models", "Chi-square per df"), M("fact_cbsem_models", "CFI value"),
           M("fact_cbsem_models", "TLI value"), M("fact_cbsem_models", "RMSEA value")]}, "CB-SEM model comparison"),
    visual("clusteredBarChart", 650, 324, 610, 140, {"Category": [C("fact_mga", "path_short")], "Y": [M("fact_mga", "Group difference")]},
           "Path differences between gender groups (none significant)", objects={"dataPoint": [fill_all("#B8C0CC")]}),
    visual("tableEx", 20, 474, 620, 232, {"Values": [C("fact_micom", "construct"), C("fact_micom", "compositional_invariance"), C("fact_micom", "equal_means"),
           C("fact_micom", "equal_variances"), M("fact_micom", "Compositional correlation")]}, "MICOM measurement invariance by gender"),
    visual("clusteredColumnChart", 650, 474, 610, 232, {"Category": [C("fact_plspredict", "item")], "Y": [M("fact_plspredict", "RMSE PLS (Study 1)"), M("fact_plspredict", "RMSE benchmark (Study 1)")]},
           "Job-crafting items: prediction error, PLS vs linear benchmark (lower is better)", objects={"dataPoint": [fill_measure("fact_plspredict.RMSE PLS (Study 1)", A),
           fill_measure("fact_plspredict.RMSE benchmark (Study 1)", "#B8C0CC")], "legend": LEG_TOP}),
])

# 6 Study 2 drivers
A = "#C2410C"
page("6 Study 2 drivers", "Study 2: would employees accept an AI manager?", "UTAUT2 PLS-SEM, 555 bank employees, 5,000 bootstrap resamples. Warning: performance and effort expectancy overlap (HTMT).", A, [
    visual("slicer", 20, 74, 260, 80, {"Values": [C("dim_study", "study")]}, "Study (for the table and prediction chart)"),
    visual("card", 290, 74, 235, 80, {"Values": [M("dim_study", "R2 intention")]}, "Intention explained (R2)", card=A),
    visual("card", 535, 74, 235, 80, {"Values": [M("dim_study", "R2 use")]}, "Use explained (R2)", card="#9A3412"),
    visual("card", 780, 74, 235, 80, {"Values": [M("fact_htmt", "HTMT performance vs effort expectancy")]}, "HTMT: performance vs effort", card="#B91C1C"),
    visual("card", 1025, 74, 235, 80, {"Values": [M("fact_plspredict", "Q2 predict (Study 2)")]}, "Mean Q2 predict (Study 2)", card="#2A9D8F"),
    visual("clusteredBarChart", 20, 164, 620, 300, {"Category": [C("fact_effects", "source")], "Series": [C("fact_effects", "significance")],
           "Y": [M("fact_effects", "Path to intention")]}, "Paths to intention (dark = 95% CI excludes zero)",
           objects={"dataPoint": sig_fill("fact_effects"), "legend": LEG_TOP}, sort=(M("fact_effects", "Path to intention"), 2)),
    visual("clusteredBarChart", 650, 164, 610, 300, {"Category": [C("fact_effects", "effect_short")], "Y": [M("fact_effects", "Indirect effect on use")]},
           "Indirect effects on use, through intention", objects={"dataPoint": [fill_all("#9A3412")], "labels": labels_on()},
           sort=(M("fact_effects", "Indirect effect on use"), 2)),
    visual("tableEx", 20, 474, 760, 232, {"Values": [C("fact_effects", "study"), C("fact_effects", "effect"), M("fact_effects", "Effect estimate"), M("fact_effects", "CI lower"),
           M("fact_effects", "CI upper"), C("fact_effects", "significance")]}, "Estimates with 95% bootstrap intervals (choose the study above)"),
    visual("clusteredColumnChart", 790, 474, 470, 232, {"Category": [C("fact_plspredict", "target")], "Y": [M("fact_plspredict", "RMSE PLS"), M("fact_plspredict", "RMSE benchmark")]},
           "PLSpredict: PLS vs benchmark error by target", objects={"dataPoint": [fill_measure("fact_plspredict.RMSE PLS", A),
           fill_measure("fact_plspredict.RMSE benchmark", "#B8C0CC")], "legend": LEG_TOP}),
])

# 7 Study 2 configurations
A = "#9F1239"
page("7 Study 2 configurations", "Study 2: recipes for acceptance and rejection (fsQCA)", "Calibration at the 95th/50th/5th percentiles; frequency >= 5, consistency >= 0.80, PRI >= 0.70.", A, [
    visual("slicer", 20, 74, 300, 80, {"Values": [C("fact_fsqca_solutions", "outcome")]}, "Outcome"),
    visual("card", 330, 74, 300, 80, {"Values": [M("fact_fsqca_solutions", "Acceptance recipe consistency")]}, "Acceptance recipe consistency", card=A),
    visual("card", 640, 74, 300, 80, {"Values": [M("fact_fsqca_solutions", "Acceptance recipe coverage")]}, "Acceptance recipe coverage", card="#BE123C"),
    visual("card", 950, 74, 310, 80, {"Values": [M("fact_fsqca_solutions", "Rejection recipes coverage")]}, "Rejection recipes coverage (parsimonious)", card=INK),
    visual("tableEx", 20, 164, 760, 260, {"Values": [C("fact_fsqca_solutions", "outcome"), C("fact_fsqca_solutions", "solution"), C("fact_fsqca_solutions", "configuration"),
           C("fact_fsqca_solutions", "core_conditions"), M("fact_fsqca_solutions", "Raw consistency"), M("fact_fsqca_solutions", "Raw coverage"),
           M("fact_fsqca_solutions", "Unique coverage")]}, "Sufficient configurations"),
    visual("clusteredBarChart", 790, 164, 470, 542, {"Category": [C("fact_necessity", "condition_label")], "Series": [C("fact_necessity", "outcome")],
           "Y": [M("fact_necessity", "Necessity consistency")]}, "Necessity consistency (0.90 needed; none reach it)",
           objects={"dataPoint": [fill_value("fact_necessity", "outcome", "High intention", "#2A9D8F"), fill_value("fact_necessity", "outcome", "Low intention", A)], "legend": LEG_TOP},
           sort=(M("fact_necessity", "Necessity consistency"), 2)),
    visual("tableEx", 20, 434, 760, 272, {"Values": [C("fact_truth_table", "outcome"), C("fact_truth_table", "configuration"), M("fact_truth_table", "Cases"),
           M("fact_truth_table", "Row consistency"), M("fact_truth_table", "PRI value"), C("fact_truth_table", "sufficient")]},
           "Truth table rows with at least 5 cases (~ = condition absent)", sort=(M("fact_truth_table", "Row consistency"), 2)),
])

# 8 Respondent explorer
A = "#334155"
page("8 Respondent explorer", "Respondent explorer", "Item-level answers (1 = lowest, 5 = highest). Demographic codes are shown as provided in the source data.", A, [
    visual("slicer", 20, 74, 300, 80, {"Values": [C("dim_study", "study")]}, "Study"),
    visual("slicer", 330, 74, 200, 80, {"Values": [C("fact_responses", "gender_code")]}, "Gender (code)"),
    visual("slicer", 540, 74, 200, 80, {"Values": [C("fact_responses", "age_group_code")]}, "Age group (code)"),
    visual("card", 750, 74, 165, 80, {"Values": [M("fact_responses", "Respondents")]}, "Respondents", card=A),
    visual("card", 925, 74, 165, 80, {"Values": [M("fact_responses", "Mean response")]}, "Mean response", card="#0B6E99"),
    visual("card", 1100, 74, 160, 80, {"Values": [M("fact_responses", "Share answering 4 or 5")]}, "Answering 4 or 5", card="#2A9D8F"),
    visual("clusteredBarChart", 20, 164, 500, 542, {"Category": [C("fact_responses", "construct")], "Y": [M("fact_responses", "Mean response")]},
           "Mean answer by construct", objects={"dataPoint": [fill_all("#0B6E99")], "labels": labels_on()}, sort=(M("fact_responses", "Mean response"), 2)),
    visual("hundredPercentStackedBarChart", 530, 164, 730, 300, {"Category": [C("fact_responses", "construct")], "Series": [C("fact_responses", "response_label")],
           "Y": [M("fact_responses", "Answers")]}, "Distribution of answers by construct",
           objects={"dataPoint": [fill_value("fact_responses", "response_label", k, v) for k, v in
                    {"1 (lowest)": "#B91C1C", "2": "#F59E0B", "3": "#CBD5E1", "4": "#60A5FA", "5 (highest)": "#1D4ED8"}.items()], "legend": LEG_TOP}),
    visual("tableEx", 530, 474, 730, 232, {"Values": [C("fact_responses", "construct"), C("fact_responses", "item"), M("fact_responses", "Mean response"),
           M("fact_responses", "Share answering 4 or 5"), M("fact_responses", "Respondents")]}, "Item-level summary"),
])

report = {"config": json.dumps({"version": "5.43", "themeCollection": {}, "activeSectionIndex": 0,
                                "linguisticSchemaSyncVersion": 0, "objects": {}}),
          "layoutOptimization": 0, "resourcePackages": [], "sections": pages, "publicCustomVisuals": []}
open(f"{RP}/report.json", "w").write(json.dumps(report, indent=1))
open(f"{RP}/definition.pbir", "w").write(json.dumps({"version": "1.0", "datasetReference": {"byPath": {"path": f"../{NAME}.SemanticModel"}, "byConnection": None}}, indent=2))
open(f"{ROOT}/{NAME}.pbip", "w").write(json.dumps({"version": "1.0", "artifacts": [{"report": {"path": f"{NAME}.Report"}}], "settings": {"enableAutoRecovery": True}}, indent=2))
theme = {"name": "LEAD-AI", "dataColors": ["#1F5FA6", "#C2410C", "#2A9D8F", "#D98E04", "#6D28D9", "#9F1239", "#0B6E99", "#334155"],
         "background": "#FFFFFF", "foreground": "#1F2937", "tableAccent": "#1F3B73"}
open(f"{ROOT}/LEAD-AI_theme.json", "w").write(json.dumps(theme, indent=2))
nm = sum(len(v) for v in MEASURES.values())
print("pbip written:", sum(len(p["visualContainers"]) for p in pages), "visuals on", len(pages), "pages,", nm, "measures")
