# LEAD-AI: Human-AI collaboration and leadership

Two robustness-first secondary analyses of open, CC BY 4.0 survey data on how AI is changing leadership and work.

| | Study 1 | Study 2 |
|---|---|---|
| Question | When does **digital leadership** turn employee-AI collaboration into proactive **AI job crafting**? | Would employees accept an **AI manager**? |
| Data | 372 employees, multiple enterprises in China ([10.17632/kc6jv7y589.1](https://doi.org/10.17632/kc6jv7y589.1)) | 555 white-collar bank employees ([10.17632/2kvrmjppc5.1](https://doi.org/10.17632/2kvrmjppc5.1)) |
| Methods | PLS-SEM, moderated mediation, Johnson-Neyman, CB-SEM, MICOM + multigroup, PLSpredict | UTAUT2 PLS-SEM, measurement refinement, PLSpredict, fsQCA (symmetric vs asymmetric) |

Preprint: [`manuscript/LEAD-AI_manuscript.pdf`](manuscript/LEAD-AI_manuscript.pdf) (not peer reviewed).
Interactive report: [`powerbi/LEAD-AI.pbip`](powerbi/) (8 pages; see [`powerbi/README.md`](powerbi/README.md)).

## Key findings

**Study 1.** Employee-AI collaboration was linked to AI job crafting directly and through AI self-efficacy, perceived AI usefulness and positive affect. Digital leadership strengthened the self-efficacy and usefulness pathways (both indices of moderated mediation significant; indirect effects roughly tripled from low to high digital leadership) but not the affect pathway. The pattern held in CB-SEM, with demographic controls, and across gender (full MICOM invariance, no significant path differences), and the model out-predicted a linear benchmark on every job-crafting item.

**Study 2.** Habit, hedonic motivation, performance expectancy and facilitating conditions predicted intention to accept an AI manager (R² = 0.47); social influence did not. fsQCA revealed an asymmetry: high intention required all seven conditions together, while low intention followed from either of two simple deficits (low effort expectancy with low enjoyment, or weak facilitating conditions with low price value).

**Reported weaknesses.** Performance and effort expectancy were not empirically distinct in Study 2 (HTMT CI includes 1); a merged-construct model is reported as a robustness check. All data are self-reported and cross-sectional, so causal ordering is not established; in Study 1 an alternative ordering fitted comparably.

## Reproduce

```bash
pip install -r requirements.txt
python run_all.py          # Study 1, Study 2, manuscript, claim verification, Power BI data + project (about 5-10 minutes)
pytest -q                  # software and data-integrity checks
```

Every number in the manuscript is generated from `results/*.json` by `scripts/build_manuscript.py`, and `scripts/verify_manuscript.py` fails if the text is stale or if a written claim (for example "social influence was not significant") does not hold in the results.

## Repository structure

```
data/raw/              original datasets, unchanged (see data/DATA_SOURCES.md)
src/leadai/pls.py      PLS-SEM: Mode A, path weighting, reliability, rho_A, HTMT, f2, VIF
src/leadai/stats.py    bootstrap summaries, OLS, Johnson-Neyman, PLSpredict
src/leadai/fsqca.py    calibration, necessity, truth table, Quine-McCluskey minimisation
scripts/study1.py      Study 1 pipeline
scripts/study2.py      Study 2 pipeline
scripts/build_manuscript.py, scripts/verify_manuscript.py
results/               JSON results, CSV tables, figures
manuscript/            preprint (Markdown, Word, PDF)
powerbi/               Power BI project (.pbip, TMDL semantic model, 8-page report) and its data
tests/                 pytest checks (simulated data used only to test code)
```

## Data licence and attribution

The datasets were created by their original authors and are redistributed unchanged under CC BY 4.0; see [`data/DATA_SOURCES.md`](data/DATA_SOURCES.md). The original articles were not linked from the dataset pages, so this is an independent analysis, not a replication of published estimates. Code is MIT-licensed.

## Author

Sohum Vivek Dhole, Dublin, Ireland. [github.com/sohumdhole](https://github.com/sohumdhole)
