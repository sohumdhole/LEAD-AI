# Data sources and licences

The code in this repository is MIT-licensed. The two datasets are **not** created by the author of this
repository. They are redistributed unchanged in `data/raw/` under their Creative Commons Attribution 4.0
licences (https://creativecommons.org/licenses/by/4.0/). File names were shortened; contents are byte-identical
(SHA-256 checked in `tests/test_core.py`).

| File | Original dataset | DOI | Licence |
|---|---|---|---|
| `raw/study1_employee_ai_collaboration.xlsx` (original name `Data.xlsx`) | *How Does Employee–AI Collaboration Foster Employee AI Job Crafting? A Proactive Motivation Model*, Mendeley Data, Version 1, published 2 November 2026 | 10.17632/kc6jv7y589.1 | CC BY 4.0 |
| `raw/study2_ai_manager_acceptance.csv` (original name `(DATA) Would it be better to have an AI manager ... Symmetric and asymmetric analysis.csv`) | *White-Collar Workers' AI Manager Acceptance and Use Dataset*, Mendeley Data, Version 1, published 9 October 2026 (Alanya Alaaddin Keykubat University) | 10.17632/2kvrmjppc5.1 | CC BY 4.0 |

Changes made: none to the data. All recoding (construct scores, calibration) happens in code.

The articles that originally analysed these datasets were not cited on the dataset pages and could not be
located at the time of writing; this repository is an independent secondary analysis and does not claim to
reproduce them exactly.
