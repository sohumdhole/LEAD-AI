"""Static checks for the generated Power BI project (it cannot be opened in Power BI Desktop here):
every visual field exists, measure names are unique and do not clash (case-insensitively) with column names,
and DAX column references point at real columns."""
import json
import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1] / "powerbi"
tables = {}
measures = {}
for f in sorted((ROOT / "LEAD-AI.SemanticModel/definition/tables").glob("*.tmdl")):
    t = f.stem
    txt = f.read_text()
    tables[t] = list(pd.read_csv(ROOT / "data" / f"{t}.csv", nrows=1).columns)
    for m in re.findall(r"^\tmeasure '([^']+)' = (.+)$", txt, flags=re.M):
        measures.setdefault(m[0].lower(), []).append((t, m[0], m[1]))
errors = []
for k, v in measures.items():
    if len(v) > 1:
        errors.append(f"duplicate measure name {v}")
    t, name, expr = v[0]
    if name.lower() in [c.lower() for c in tables[t]]:
        errors.append(f"measure '{name}' clashes with a column in {t}")
    for tb, col in re.findall(r"(\w+)\[([^\]]+)\]", expr):
        if tb not in tables:
            errors.append(f"{name}: unknown table {tb}")
        elif col not in tables[tb] and col.lower() not in measures:
            errors.append(f"{name}: unknown column {tb}[{col}]")
    for ref in re.findall(r"(?<!\w)\[([^\]]+)\]", expr):
        pass
rep = json.loads((ROOT / "LEAD-AI.Report/report.json").read_text())
nvis = 0
for p in rep["sections"]:
    for vc in p["visualContainers"]:
        cfg = json.loads(vc["config"])
        q = cfg["singleVisual"].get("prototypeQuery")
        if not q:
            continue
        nvis += 1
        alias = {f["Name"]: f["Entity"] for f in q["From"]}
        for s in q["Select"]:
            kind = "Column" if "Column" in s else "Measure"
            t = alias[s[kind]["Expression"]["SourceRef"]["Source"]]
            prop = s[kind]["Property"]
            if kind == "Column" and prop not in tables[t]:
                errors.append(f"page {p['displayName']}: column {t}.{prop} missing")
            if kind == "Measure" and not any(x[0] == t and x[1] == prop for x in measures.get(prop.lower(), [])):
                errors.append(f"page {p['displayName']}: measure {t}.{prop} missing")
        for obj in cfg["singleVisual"].get("objects", {}).get("dataPoint", []):
            sel = obj.get("selector", {})
            if "metadata" in sel:
                t, m = sel["metadata"].split(".", 1)
                if not any(x[0] == t and x[1] == m for x in measures.get(m.lower(), [])):
                    errors.append(f"page {p['displayName']}: colour selector {sel['metadata']} not a measure")
            for d in sel.get("data", []):
                cmp = d["scopeId"]["Comparison"]
                t = cmp["Left"]["Column"]["Expression"]["SourceRef"]["Entity"]
                col = cmp["Left"]["Column"]["Property"]
                val = cmp["Right"]["Literal"]["Value"].strip("'")
                vals = set(pd.read_csv(ROOT / "data" / f"{t}.csv", usecols=[col])[col].astype(str))
                if val not in vals:
                    errors.append(f"page {p['displayName']}: colour value '{val}' not found in {t}.{col}")
print(f"{len(rep['sections'])} pages, {nvis} data visuals, {len(measures)} measures checked")
if errors:
    print("\n".join(errors))
    sys.exit(1)
print("Power BI project checks passed.")
