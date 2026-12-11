"""Build manuscript/LEAD-AI_manuscript.md from the results JSON files, so every number in the text is
generated from an executed result. scripts/verify_manuscript.py checks that the committed manuscript matches."""
from __future__ import annotations

import json
from pathlib import Path

from scipy import stats

ROOT = Path(__file__).resolve().parents[1]


def f(x, d=3):
    return f"{x:.{d}f}"


def ci(e, d=3):
    return f"[{e['ci_low']:.{d}f}, {e['ci_high']:.{d}f}]"


def p(e):
    return "p < 0.001" if e["p_boot"] < 0.001 else f"p = {e['p_boot']:.3f}"


def build() -> str:
    r1 = json.loads((ROOT / "results/study1_results.json").read_text())
    r2 = json.loads((ROOT / "results/study2_results.json").read_text())
    e1, e2 = r1["estimates"], r2["estimates"]
    rel1, rel2 = r1["reliability"], r2["reliability"]
    cb = r1["cbsem"]
    d_chi = cb["full_mediation"]["chi2"] - cb["hypothesised"]["chi2"]
    d_df = cb["full_mediation"]["dof"] - cb["hypothesised"]["dof"]
    p_chi = 1 - stats.chi2.cdf(d_chi, d_df)
    q2 = r1["plspredict"]["q2_predict"].values()
    mic = r1["micom_mga"]
    mga_min_p = min(v["p_perm"] for v in mic["paths"].values())
    jn = r1["johnson_neyman"]
    fs = r2["fsqca"]["BI"]
    fsn = r2["fsqca"]["not_BI"]
    drop = r2["measurement_refinement"]["dropped_items"]
    rob2 = r2["robustness"]
    s1n = r1["audit"]["n_rows"]
    s2n = r2["audit"]["n_rows"]
    ave1 = [v["ave"] for v in rel1.values()]
    cr1 = [v["composite_reliability"] for v in rel1.values()]
    a1 = [v["cronbach_alpha"] for v in rel1.values()]
    ave2 = [v["ave"] for v in rel2.values()]
    cr2 = [v["composite_reliability"] for v in rel2.values()]
    pp2 = r2["plspredict"]
    orig = {k.replace("path_", "").replace("_", "->", 1): v["estimate"] for k, v in e2.items() if k.startswith("path_")}
    max_change_sl = max(abs(rob2["paths_excluding_predictor_straightliners"][k] - orig[k]) for k in orig)
    mp = rob2["merged_PE_EE"]["paths"]
    max_change_merge = max(abs(mp[k] - orig[k]) for k in mp if k in orig)

    def path_row(key, label):
        e = e1[key]
        return f"| {label} | {f(e['estimate'])} | {ci(e)} | {p(e)} |"

    def path_row2(key, label):
        e = e2[key]
        return f"| {label} | {f(e['estimate'])} | {ci(e)} | {p(e)} |"

    fs_terms_neg = "\n".join(
        f"| {t['label']} | {', '.join(t['core'])} | {f(t['raw_consistency'])} | {f(t['raw_coverage'])} | {f(t['unique_coverage'])} |"
        for t in fsn["complex_solution"]["terms"])
    fs_pars_neg = "; ".join(f"{t['label']} (consistency {f(t['raw_consistency'])}, coverage {f(t['raw_coverage'])})"
                            for t in fsn["parsimonious_solution"]["terms"])
    fs_pos = fs["complex_solution"]["terms"][0]

    md = f"""---
title: "LEAD-AI: Human-AI collaboration and leadership. Two robustness-first secondary analyses of open survey data"
author: "Sohum Vivek Dhole (Independent Researcher, Dublin, Ireland; dholesohum@gmail.com)"
date: "December 2026. Preprint, not peer reviewed. Code: github.com/sohumdhole/LEAD-AI"
---

# Abstract

Artificial intelligence is changing both how employees work and who, or what, leads them. This preprint re-analyses two openly licensed (CC BY 4.0) survey datasets with a robustness-first design. Study 1 (N = {s1n} employees) asks when digital leadership turns employee-AI collaboration into AI job crafting. Using PLS-SEM with 5,000 bootstrap resamples, employee-AI collaboration was related to AI job crafting directly ({f(e1['direct_EAC_AIC']['estimate'])}, 95% CI {ci(e1['direct_EAC_AIC'])}) and indirectly through AI self-efficacy, perceived AI usefulness and activated positive affect (total indirect {f(e1['indirect_total']['estimate'])}, {ci(e1['indirect_total'])}). Digital leadership strengthened the self-efficacy and usefulness pathways (indices of moderated mediation {f(e1['index_modmed_AISE']['estimate'])} and {f(e1['index_modmed_PAU']['estimate'])}, both CIs excluding zero) but not the affect pathway ({f(e1['index_modmed_APA']['estimate'])}, {ci(e1['index_modmed_APA'])}). Results held in covariance-based SEM, with demographic controls, and across gender after measurement invariance was established; the model out-predicted a linear benchmark on all {r1['plspredict']['n_items']} job-crafting items. Study 2 (N = {s2n} bank employees) asks whether employees would accept an AI manager. Habit, hedonic motivation, performance expectancy and facilitating conditions predicted intention (R² = {f(r2['r2']['BI'])}), while social influence did not. Fuzzy-set QCA showed a strong asymmetry: high intention required all seven conditions together (consistency {f(fs_pos['raw_consistency'])}, coverage {f(fs_pos['raw_coverage'])}), whereas low intention arose from either of two simple deficits. Discriminant validity between performance and effort expectancy was not supported, and I report this rather than hide it. Together the studies suggest that leaders shape whether working with AI becomes proactive change, and that acceptance of AI in a leadership role is fragile.

# 1. Introduction

Two questions sit at the centre of research on AI and leadership. First, when employees collaborate with AI, what turns that collaboration into proactive change in their own work, and what is the leader's role? Second, would employees accept AI performing managerial functions at all? Both questions are usually studied with cross-sectional surveys analysed once, by the team that collected the data. Re-analysing open data with different estimators and stricter checks is a cheap way to learn which findings are robust and which depend on analytic choices.

This project does that for two recent open datasets. It makes three contributions. (1) For Study 1, it tests a moderated mediation model in which digital leadership conditions the motivational pathways of the proactive motivation model ("can do", "reason to", "energized to"; Parker, Bindl & Strauss, 2010), and it checks the result with a second estimator (CB-SEM), alternative causal orderings, measurement invariance across gender and out-of-sample prediction. (2) For Study 2, it combines a symmetric method (PLS-SEM) with an asymmetric one (fsQCA; Ragin, 2008; Fiss, 2011) to ask not only which factors matter on average but which combinations are sufficient for accepting, or rejecting, an AI manager. (3) It reports where the evidence is weak, including a discriminant validity failure and the limits of cross-sectional data for causal ordering.

# 2. Data and ethics

Both datasets were downloaded from Mendeley Data and are licensed CC BY 4.0. Study 1 uses *How Does Employee-AI Collaboration Foster Employee AI Job Crafting? A Proactive Motivation Model* (DOI 10.17632/kc6jv7y589.1): {s1n} employees from multiple enterprises in China, collected in three waves according to the dataset description, with 29 five-point items measuring employee-AI collaboration (EAC, 5 items), AI self-efficacy (AISE, 4), perceived AI usefulness (PAU, 5), activated positive affect (APA, 3), AI job crafting (AIC, 6) and digital leadership (DL, 6). Study 2 uses the *White-Collar Workers' AI Manager Acceptance and Use Dataset* (DOI 10.17632/2kvrmjppc5.1): {s2n} bank employees answering 45 five-point UTAUT2 items (Venkatesh, Thong & Xu, 2012) on accepting AI in managerial roles. Both are anonymised; this is a secondary analysis and no new data were collected. The original articles were not cited on the dataset pages and could not be located, so this work is an independent analysis rather than a replication of published estimates.

Data audit. Study 1 had {r1['audit']['missing_values_items']} missing values, no duplicate IDs and no straight-lining respondents; the composite scores shipped with the file matched item means (maximum deviation below 1e-9). Study 2 had {r2['audit']['missing_values_items']} missing values; {r2['audit']['straightliners_all_predictor_items_identical']} respondent gave identical answers to every predictor item and was excluded in a robustness check.

# 3. Methods

PLS-SEM was estimated with a purpose-built, unit-tested implementation of the PLS path modelling algorithm (Mode A, path weighting scheme; Hair et al., 2022). Reflective measurement was assessed with loadings, Cronbach's alpha, rho_A (Dijkstra & Henseler, 2015), composite reliability, average variance extracted (AVE) and the heterotrait-monotrait ratio (HTMT; Henseler, Ringle & Sarstedt, 2015). Common method variance was checked with Harman's single-factor test and full collinearity VIFs (Kock, 2015), recognising that both are weak diagnostics (Podsakoff et al., 2003). Path coefficients, indirect effects and their differences used 5,000 percentile bootstrap resamples, re-estimating the whole model each time.

Moderation (Study 1) followed the two-stage approach: the product of standardised EAC and DL construct scores predicted each mediator together with both main effects. The index of moderated mediation (Hayes, 2015) is the product-term coefficient, per standard deviation of DL, multiplied by the mediator's path to AIC; conditional indirect effects are reported at DL = -1 SD, mean and +1 SD, with Johnson-Neyman regions from OLS on construct scores. Measurement invariance across gender used MICOM steps 2 and 3 with 1,000 permutations (Henseler, Ringle & Sarstedt, 2016), followed by permutation tests of path differences. Out-of-sample predictive power used PLSpredict (Shmueli et al., 2019) with 10-fold cross-validation repeated 10 times, benchmarked against a linear model. As a second estimator, Study 1 was re-estimated with maximum-likelihood CB-SEM in semopy (Igolkina & Meshcheryakov, 2020), including a full-mediation model and a model in which DL precedes EAC.

In Study 2, indicators were dropped one at a time, weakest first, from any construct with AVE below 0.50 when the loading was below 0.708, keeping at least three indicators. fsQCA used construct means calibrated with the direct method at the 95th, 50th and 5th percentiles (full membership, crossover, full non-membership), a frequency threshold of {fs['frequency_threshold']} cases, raw consistency of at least {fs['consistency_cut']:.2f} and PRI of at least {fs['pri_cut']:.2f}. Complex solutions use observed rows only; parsimonious solutions also use logical remainders. Core conditions are those that appear in both.

# 4. Study 1 results: digital leadership and employee-AI collaboration

Measurement. All loadings exceeded {f(min(v['min_loading'] for v in rel1.values()))}; Cronbach's alpha ranged from {f(min(a1))} to {f(max(a1))}, composite reliability from {f(min(cr1))} to {f(max(cr1))} and AVE from {f(min(ave1))} to {f(max(ave1))}. The largest HTMT was {f(r1['htmt_max'])}, below 0.85, and every item loaded highest on its own construct. In CB-SEM the six-factor CFA fitted well (χ² = {f(cb['cfa']['chi2'], 1)}, df = {cb['cfa']['dof']}, CFI = {f(cb['cfa']['cfi'])}, TLI = {f(cb['cfa']['tli'])}, RMSEA = {f(cb['cfa']['rmsea'])}; smallest standardised loading {f(cb['cfa']['min_std_loading'])}). The first unrotated component explained {f(r1['common_method']['harman_first_component_share'] * 100, 1)}% of variance and the largest full collinearity VIF was {f(max(r1['common_method']['full_collinearity_vif'].values()), 2)}, so a single method factor is unlikely to dominate.

Structural model. The model explained {f(r1['r2']['AIC'] * 100, 1)}% of the variance in AI job crafting, {f(r1['r2']['AISE'] * 100, 1)}% in AI self-efficacy, {f(r1['r2']['PAU'] * 100, 1)}% in perceived usefulness and only {f(r1['r2']['APA'] * 100, 1)}% in positive affect.

| Path | Estimate | 95% bootstrap CI | p |
|---|---|---|---|
{path_row('path_EAC_AISE', 'EAC -> AI self-efficacy')}
{path_row('path_EAC_PAU', 'EAC -> perceived AI usefulness')}
{path_row('path_EAC_APA', 'EAC -> activated positive affect')}
{path_row('path_AISE_AIC', 'AI self-efficacy -> AI job crafting')}
{path_row('path_PAU_AIC', 'Perceived AI usefulness -> AI job crafting')}
{path_row('path_APA_AIC', 'Activated positive affect -> AI job crafting')}
{path_row('path_EAC_AIC', 'EAC -> AI job crafting (direct)')}
{path_row('indirect_AISE', 'Indirect via AI self-efficacy')}
{path_row('indirect_PAU', 'Indirect via perceived AI usefulness')}
{path_row('indirect_APA', 'Indirect via activated positive affect')}
{path_row('indirect_total', 'Total indirect effect')}

The self-efficacy and usefulness pathways did not differ significantly from each other (difference {f(e1['diff_indirect_AISE_PAU']['estimate'])}, {ci(e1['diff_indirect_AISE_PAU'])}), but both were larger than the affect pathway. Mediation was partial: the CB-SEM full-mediation model fitted significantly worse than the hypothesised model (Δχ² = {f(d_chi, 2)}, Δdf = {d_df}, p = {f(p_chi)}).

Moderated mediation. Digital leadership strengthened the first stage of two pathways.

| Pathway | Index of moderated mediation | 95% CI | Indirect at DL -1 SD | at +1 SD |
|---|---|---|---|---|
| AI self-efficacy | {f(e1['index_modmed_AISE']['estimate'])} | {ci(e1['index_modmed_AISE'])} | {f(e1['cond_indirect_AISE_low']['estimate'])} {ci(e1['cond_indirect_AISE_low'])} | {f(e1['cond_indirect_AISE_high']['estimate'])} {ci(e1['cond_indirect_AISE_high'])} |
| Perceived AI usefulness | {f(e1['index_modmed_PAU']['estimate'])} | {ci(e1['index_modmed_PAU'])} | {f(e1['cond_indirect_PAU_low']['estimate'])} {ci(e1['cond_indirect_PAU_low'])} | {f(e1['cond_indirect_PAU_high']['estimate'])} {ci(e1['cond_indirect_PAU_high'])} |
| Activated positive affect | {f(e1['index_modmed_APA']['estimate'])} | {ci(e1['index_modmed_APA'])} | {f(e1['cond_indirect_APA_low']['estimate'])} {ci(e1['cond_indirect_APA_low'])} | {f(e1['cond_indirect_APA_high']['estimate'])} {ci(e1['cond_indirect_APA_high'])} |

![Figure 1. Conditional indirect effects of employee-AI collaboration on AI job crafting at low, mean and high digital leadership (95% bootstrap CIs).](../results/figures/study1_conditional_indirect_effects.png)

The indirect effects through self-efficacy and usefulness roughly tripled from low to high digital leadership. Johnson-Neyman analysis showed that the effect of collaboration on self-efficacy was significant whenever DL was above {f(jn['AISE']['significant_region_z'][0], 2)} SD and on usefulness whenever DL was above {f(jn['PAU']['significant_region_z'][0], 2)} SD, so for employees with very weak digital leadership, collaborating with AI was not reliably linked to feeling more capable or seeing AI as more useful.

Robustness. (a) CB-SEM gave the same pattern of standardised paths (for example EAC -> AISE {f(cb['hypothesised']['paths_std']['EAC->AISE']['beta'])}, AISE -> AIC {f(cb['hypothesised']['paths_std']['AISE->AIC']['beta'])}). (b) Adding gender, age, education and tenure as controls left all paths to job crafting significant. (c) MICOM established compositional invariance and equal means and variances for all six constructs across gender (n = {mic['n_group'][0]} and {mic['n_group'][1]}), and no path differed between groups (smallest permutation p = {f(mga_min_p)}). (d) PLSpredict gave positive Q²predict for all job-crafting items ({f(min(q2))} to {f(max(q2))}), and PLS predicted better than the linear benchmark on {r1['plspredict']['n_items_pls_beats_lm']} of {r1['plspredict']['n_items']} items. (e) A model in which digital leadership precedes collaboration had slightly lower information criteria in CB-SEM (BIC {f(cb['dl_as_antecedent']['bic'], 1)} vs {f(cb['hypothesised']['bic'], 1)} in semopy's units) despite a higher χ². Survey data of this kind cannot settle which ordering is causal.

# 5. Study 2 results: would employees accept an AI manager?

Measurement. With all five items per construct, effort expectancy (AVE {f(r2['measurement_refinement']['initial_reliability']['EE']['ave'])}) and social influence (AVE {f(r2['measurement_refinement']['initial_reliability']['SI']['ave'])}) failed the 0.50 threshold. Dropping {', '.join(d['item'] for d in drop)} (loadings {', '.join(f(d['loading'], 2) for d in drop)}) brought every AVE to at least {f(min(ave2))}, with composite reliability from {f(min(cr2))} to {f(max(cr2))}. Discriminant validity between performance and effort expectancy was not supported: HTMT was {f(r2['htmt_max'])} with a bootstrap 95% interval of [{f(rob2['htmt_bootstrap_ci']['EE|PE'][0])}, {f(rob2['htmt_bootstrap_ci']['EE|PE'][1])}], which includes 1. In this sample, respondents did not distinguish expected performance benefits of an AI manager from its expected ease of use. I therefore re-estimated the model with a single merged expectancy construct: its path to intention was {f(rob2['merged_PE_EE']['paths']['PEE->BI'])} and no other path changed by more than {f(max_change_merge)}, so the substantive conclusions do not depend on how this problem is handled, but the separate PE and EE estimates should not be interpreted on their own.

Structural model. The predictors explained {f(r2['r2']['BI'] * 100, 1)}% of intention to accept an AI manager and, with intention, {f(r2['r2']['UB'] * 100, 1)}% of reported use.

| Path | Estimate | 95% bootstrap CI | p |
|---|---|---|---|
{path_row2('path_HAB_BI', 'Habit -> intention')}
{path_row2('path_HM_BI', 'Hedonic motivation -> intention')}
{path_row2('path_FC_BI', 'Facilitating conditions -> intention')}
{path_row2('path_PE_BI', 'Performance expectancy -> intention')}
{path_row2('path_EE_BI', 'Effort expectancy -> intention')}
{path_row2('path_PV_BI', 'Price value -> intention')}
{path_row2('path_SI_BI', 'Social influence -> intention')}
{path_row2('path_BI_UB', 'Intention -> use')}
{path_row2('path_HAB_UB', 'Habit -> use')}
{path_row2('path_FC_UB', 'Facilitating conditions -> use')}

![Figure 2. Predictors of intention to accept an AI manager (PLS-SEM path coefficients, 95% bootstrap CIs).](../results/figures/study2_paths_BI.png)

Social influence was the clearest null result: what important others think did not shift intention to accept an AI manager. PLSpredict was positive for every intention and use item; PLS beat the linear benchmark on {pp2['BI']['n_items_pls_beats_lm']} of {pp2['BI']['n_items']} intention items and {pp2['UB']['n_items_pls_beats_lm']} of {pp2['UB']['n_items']} use items. Excluding the straight-lining respondent changed no path by more than {f(max_change_sl)}, and adding age, gender and work experience as controls left the same four predictors of intention significant (OLS on construct scores).

Configurations (fsQCA). No single condition was necessary for high intention (highest necessity consistency {f(fs['max_necessity'][0]['consistency'])}, for {fs['max_necessity'][0]['condition']}). Of {fs['rows_observed']} truth-table rows meeting the frequency threshold, only {fs['rows_positive']} was consistently sufficient: the configuration in which all seven conditions are high (consistency {f(fs_pos['raw_consistency'])}, coverage {f(fs_pos['raw_coverage'])}). Even with logical remainders, it did not simplify. Low intention behaved very differently: {fsn['rows_positive']} rows were sufficient, and the parsimonious solution reduced to two simple recipes, {fs_pars_neg} (solution consistency {f(fsn['parsimonious_solution']['solution_consistency'])}, coverage {f(fsn['parsimonious_solution']['solution_coverage'])}). The complex solution for low intention:

| Configuration | Core conditions | Consistency | Raw coverage | Unique coverage |
|---|---|---|---|---|
{fs_terms_neg}

Acceptance of an AI manager is therefore conjunctive and fragile: it needs everything to be in place, while rejection follows from either finding the AI manager effortful and unenjoyable, or lacking support and value for money.

# 6. Discussion

For leadership research, Study 1 suggests that digital leaders do not simply add to the benefits of employee-AI collaboration; they condition whether collaboration builds the "can do" and "reason to" motivation that leads employees to reshape their own work. Where digital leadership is weak, these indirect effects fall to about a third of their size at high digital leadership, and the first-stage links stop being significant below roughly -1.5 SD. Study 2 suggests a boundary condition for AI in the leader role itself: employees' acceptance does not rest on any single argument, so leaders introducing AI-supported management need to secure ease, enjoyment, support, value and performance together, while social pressure does little.

Limitations. Both studies use self-reports, so common method variance cannot be ruled out despite the diagnostics. The analyses are correlational; Study 1's three-wave timing is described in the dataset documentation but the data file does not identify waves, and an alternative causal ordering fitted comparably. Both samples come from single countries and settings (enterprises in China; bank employees surveyed by a team at a Turkish university, with the country of the sample not stated), so cross-cultural generalisation is untested, which is a natural next step for research on global and virtual teams. In Study 2, performance and effort expectancy were not empirically distinct. The fsQCA calibration used sample percentiles, which makes memberships relative to these samples. Finally, this is a secondary analysis by an independent researcher; the original authors' choices may differ.

Next steps that follow directly: a multi-country replication of Study 1 that measures digital leadership at the team level and models it as a team property; experiments that manipulate leader framing of AI collaboration; and a study of AI-manager acceptance in global virtual teams, where social influence may operate differently across cultures.

# Data and code availability

Data: Mendeley Data DOIs 10.17632/kc6jv7y589.1 and 10.17632/2kvrmjppc5.1 (CC BY 4.0), redistributed unchanged in `data/raw/`. Code (MIT): this repository. `python run_all.py` reproduces every number; `pytest` runs the software checks.

# References

Dijkstra, T. K., & Henseler, J. (2015). Consistent partial least squares path modeling. *MIS Quarterly, 39*(2), 297-316.

Fiss, P. C. (2011). Building better causal theories: A fuzzy set approach to typologies in organization research. *Academy of Management Journal, 54*(2), 393-420.

Fornell, C., & Larcker, D. F. (1981). Evaluating structural equation models with unobservable variables and measurement error. *Journal of Marketing Research, 18*(1), 39-50.

Hair, J. F., Hult, G. T. M., Ringle, C. M., & Sarstedt, M. (2022). *A primer on partial least squares structural equation modeling (PLS-SEM)* (3rd ed.). Sage.

Hayes, A. F. (2015). An index and test of linear moderated mediation. *Multivariate Behavioral Research, 50*(1), 1-22.

Henseler, J., Ringle, C. M., & Sarstedt, M. (2015). A new criterion for assessing discriminant validity in variance-based structural equation modeling. *Journal of the Academy of Marketing Science, 43*(1), 115-135.

Henseler, J., Ringle, C. M., & Sarstedt, M. (2016). Testing measurement invariance of composites using partial least squares. *International Marketing Review, 33*(3), 405-431.

Igolkina, A. A., & Meshcheryakov, G. (2020). semopy: A Python package for structural equation modeling. *Structural Equation Modeling: A Multidisciplinary Journal, 27*(6), 952-963.

Kock, N. (2015). Common method bias in PLS-SEM: A full collinearity assessment approach. *International Journal of e-Collaboration, 11*(4), 1-10.

Parker, S. K., Bindl, U. K., & Strauss, K. (2010). Making things happen: A model of proactive motivation. *Journal of Management, 36*(4), 827-856.

Podsakoff, P. M., MacKenzie, S. B., Lee, J.-Y., & Podsakoff, N. P. (2003). Common method biases in behavioral research. *Journal of Applied Psychology, 88*(5), 879-903.

Ragin, C. C. (2008). *Redesigning social inquiry: Fuzzy sets and beyond*. University of Chicago Press.

Shmueli, G., Sarstedt, M., Hair, J. F., Cheah, J.-H., Ting, H., Vaithilingam, S., & Ringle, C. M. (2019). Predictive model assessment in PLS-SEM: Guidelines for using PLSpredict. *European Journal of Marketing, 53*(11), 2322-2347.

Venkatesh, V., Thong, J. Y. L., & Xu, X. (2012). Consumer acceptance and use of information technology: Extending the unified theory of acceptance and use of technology. *MIS Quarterly, 36*(1), 157-178.

Dataset (Study 1): How Does Employee-AI Collaboration Foster Employee AI Job Crafting? A Proactive Motivation Model. Mendeley Data, V1, 2026. https://doi.org/10.17632/kc6jv7y589.1

Dataset (Study 2): White-Collar Workers' AI Manager Acceptance and Use Dataset. Mendeley Data, V1, 2026. https://doi.org/10.17632/2kvrmjppc5.1
"""
    return md


if __name__ == "__main__":
    out = ROOT / "manuscript/LEAD-AI_manuscript.md"
    out.write_text(build())
    print(f"wrote {out}")
