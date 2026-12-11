---
title: "LEAD-AI: Human-AI collaboration and leadership. Two robustness-first secondary analyses of open survey data"
author: "Sohum Vivek Dhole (Independent Researcher, Dublin, Ireland; dholesohum@gmail.com)"
date: "December 2026. Preprint, not peer reviewed. Code: github.com/sohumdhole/LEAD-AI"
---

# Abstract

Artificial intelligence is changing both how employees work and who, or what, leads them. This preprint re-analyses two openly licensed (CC BY 4.0) survey datasets with a robustness-first design. Study 1 (N = 372 employees) asks when digital leadership turns employee-AI collaboration into AI job crafting. Using PLS-SEM with 5,000 bootstrap resamples, employee-AI collaboration was related to AI job crafting directly (0.235, 95% CI [0.129, 0.338]) and indirectly through AI self-efficacy, perceived AI usefulness and activated positive affect (total indirect 0.347, [0.276, 0.426]). Digital leadership strengthened the self-efficacy and usefulness pathways (indices of moderated mediation 0.099 and 0.073, both CIs excluding zero) but not the affect pathway (0.000, [-0.013, 0.016]). Results held in covariance-based SEM, with demographic controls, and across gender after measurement invariance was established; the model out-predicted a linear benchmark on all 6 job-crafting items. Study 2 (N = 555 bank employees) asks whether employees would accept an AI manager. Habit, hedonic motivation, performance expectancy and facilitating conditions predicted intention (R² = 0.471), while social influence did not. Fuzzy-set QCA showed a strong asymmetry: high intention required all seven conditions together (consistency 0.915, coverage 0.423), whereas low intention arose from either of two simple deficits. Discriminant validity between performance and effort expectancy was not supported, and I report this rather than hide it. Together the studies suggest that leaders shape whether working with AI becomes proactive change, and that acceptance of AI in a leadership role is fragile.

# 1. Introduction

Two questions sit at the centre of research on AI and leadership. First, when employees collaborate with AI, what turns that collaboration into proactive change in their own work, and what is the leader's role? Second, would employees accept AI performing managerial functions at all? Both questions are usually studied with cross-sectional surveys analysed once, by the team that collected the data. Re-analysing open data with different estimators and stricter checks is a cheap way to learn which findings are robust and which depend on analytic choices.

This project does that for two recent open datasets. It makes three contributions. (1) For Study 1, it tests a moderated mediation model in which digital leadership conditions the motivational pathways of the proactive motivation model ("can do", "reason to", "energized to"; Parker, Bindl & Strauss, 2010), and it checks the result with a second estimator (CB-SEM), alternative causal orderings, measurement invariance across gender and out-of-sample prediction. (2) For Study 2, it combines a symmetric method (PLS-SEM) with an asymmetric one (fsQCA; Ragin, 2008; Fiss, 2011) to ask not only which factors matter on average but which combinations are sufficient for accepting, or rejecting, an AI manager. (3) It reports where the evidence is weak, including a discriminant validity failure and the limits of cross-sectional data for causal ordering.

# 2. Data and ethics

Both datasets were downloaded from Mendeley Data and are licensed CC BY 4.0. Study 1 uses *How Does Employee-AI Collaboration Foster Employee AI Job Crafting? A Proactive Motivation Model* (DOI 10.17632/kc6jv7y589.1): 372 employees from multiple enterprises in China, collected in three waves according to the dataset description, with 29 five-point items measuring employee-AI collaboration (EAC, 5 items), AI self-efficacy (AISE, 4), perceived AI usefulness (PAU, 5), activated positive affect (APA, 3), AI job crafting (AIC, 6) and digital leadership (DL, 6). Study 2 uses the *White-Collar Workers' AI Manager Acceptance and Use Dataset* (DOI 10.17632/2kvrmjppc5.1): 555 bank employees answering 45 five-point UTAUT2 items (Venkatesh, Thong & Xu, 2012) on accepting AI in managerial roles. Both are anonymised; this is a secondary analysis and no new data were collected. The original articles were not cited on the dataset pages and could not be located, so this work is an independent analysis rather than a replication of published estimates.

Data audit. Study 1 had 0 missing values, no duplicate IDs and no straight-lining respondents; the composite scores shipped with the file matched item means (maximum deviation below 1e-9). Study 2 had 0 missing values; 1 respondent gave identical answers to every predictor item and was excluded in a robustness check.

# 3. Methods

PLS-SEM was estimated with a purpose-built, unit-tested implementation of the PLS path modelling algorithm (Mode A, path weighting scheme; Hair et al., 2022). Reflective measurement was assessed with loadings, Cronbach's alpha, rho_A (Dijkstra & Henseler, 2015), composite reliability, average variance extracted (AVE) and the heterotrait-monotrait ratio (HTMT; Henseler, Ringle & Sarstedt, 2015). Common method variance was checked with Harman's single-factor test and full collinearity VIFs (Kock, 2015), recognising that both are weak diagnostics (Podsakoff et al., 2003). Path coefficients, indirect effects and their differences used 5,000 percentile bootstrap resamples, re-estimating the whole model each time.

Moderation (Study 1) followed the two-stage approach: the product of standardised EAC and DL construct scores predicted each mediator together with both main effects. The index of moderated mediation (Hayes, 2015) is the product-term coefficient, per standard deviation of DL, multiplied by the mediator's path to AIC; conditional indirect effects are reported at DL = -1 SD, mean and +1 SD, with Johnson-Neyman regions from OLS on construct scores. Measurement invariance across gender used MICOM steps 2 and 3 with 1,000 permutations (Henseler, Ringle & Sarstedt, 2016), followed by permutation tests of path differences. Out-of-sample predictive power used PLSpredict (Shmueli et al., 2019) with 10-fold cross-validation repeated 10 times, benchmarked against a linear model. As a second estimator, Study 1 was re-estimated with maximum-likelihood CB-SEM in semopy (Igolkina & Meshcheryakov, 2020), including a full-mediation model and a model in which DL precedes EAC.

In Study 2, indicators were dropped one at a time, weakest first, from any construct with AVE below 0.50 when the loading was below 0.708, keeping at least three indicators. fsQCA used construct means calibrated with the direct method at the 95th, 50th and 5th percentiles (full membership, crossover, full non-membership), a frequency threshold of 5 cases, raw consistency of at least 0.80 and PRI of at least 0.70. Complex solutions use observed rows only; parsimonious solutions also use logical remainders. Core conditions are those that appear in both.

# 4. Study 1 results: digital leadership and employee-AI collaboration

Measurement. All loadings exceeded 0.768; Cronbach's alpha ranged from 0.837 to 0.909, composite reliability from 0.902 to 0.930 and AVE from 0.639 to 0.755. The largest HTMT was 0.725, below 0.85, and every item loaded highest on its own construct. In CB-SEM the six-factor CFA fitted well (χ² = 392.7, df = 362, CFI = 0.995, TLI = 0.994, RMSEA = 0.015; smallest standardised loading 0.712). The first unrotated component explained 34.3% of variance and the largest full collinearity VIF was 2.28, so a single method factor is unlikely to dominate.

Structural model. The model explained 56.0% of the variance in AI job crafting, 32.9% in AI self-efficacy, 33.5% in perceived usefulness and only 3.2% in positive affect.

| Path | Estimate | 95% bootstrap CI | p |
|---|---|---|---|
| EAC -> AI self-efficacy | 0.521 | [0.446, 0.595] | p < 0.001 |
| EAC -> perceived AI usefulness | 0.531 | [0.448, 0.609] | p < 0.001 |
| EAC -> activated positive affect | 0.161 | [0.054, 0.264] | p = 0.004 |
| AI self-efficacy -> AI job crafting | 0.353 | [0.266, 0.439] | p < 0.001 |
| Perceived AI usefulness -> AI job crafting | 0.267 | [0.179, 0.357] | p < 0.001 |
| Activated positive affect -> AI job crafting | 0.132 | [0.060, 0.206] | p < 0.001 |
| EAC -> AI job crafting (direct) | 0.235 | [0.129, 0.338] | p < 0.001 |
| Indirect via AI self-efficacy | 0.184 | [0.132, 0.242] | p < 0.001 |
| Indirect via perceived AI usefulness | 0.142 | [0.093, 0.199] | p < 0.001 |
| Indirect via activated positive affect | 0.021 | [0.006, 0.042] | p = 0.004 |
| Total indirect effect | 0.347 | [0.276, 0.426] | p < 0.001 |

The self-efficacy and usefulness pathways did not differ significantly from each other (difference 0.042, [-0.037, 0.121]), but both were larger than the affect pathway. Mediation was partial: the CB-SEM full-mediation model fitted significantly worse than the hypothesised model (Δχ² = 8.86, Δdf = 1, p = 0.003).

Moderated mediation. Digital leadership strengthened the first stage of two pathways.

| Pathway | Index of moderated mediation | 95% CI | Indirect at DL -1 SD | at +1 SD |
|---|---|---|---|---|
| AI self-efficacy | 0.099 | [0.066, 0.136] | 0.092 [0.048, 0.144] | 0.291 [0.215, 0.370] |
| Perceived AI usefulness | 0.073 | [0.044, 0.105] | 0.074 [0.038, 0.121] | 0.220 [0.147, 0.299] |
| Activated positive affect | 0.000 | [-0.013, 0.016] | 0.021 [0.001, 0.046] | 0.022 [0.003, 0.049] |

![Figure 1. Conditional indirect effects of employee-AI collaboration on AI job crafting at low, mean and high digital leadership (95% bootstrap CIs).](../results/figures/study1_conditional_indirect_effects.png)

The indirect effects through self-efficacy and usefulness roughly tripled from low to high digital leadership. Johnson-Neyman analysis showed that the effect of collaboration on self-efficacy was significant whenever DL was above -1.45 SD and on usefulness whenever DL was above -1.50 SD, so for employees with very weak digital leadership, collaborating with AI was not reliably linked to feeling more capable or seeing AI as more useful.

Robustness. (a) CB-SEM gave the same pattern of standardised paths (for example EAC -> AISE 0.604, AISE -> AIC 0.420). (b) Adding gender, age, education and tenure as controls left all paths to job crafting significant. (c) MICOM established compositional invariance and equal means and variances for all six constructs across gender (n = 184 and 188), and no path differed between groups (smallest permutation p = 0.136). (d) PLSpredict gave positive Q²predict for all job-crafting items (0.204 to 0.286), and PLS predicted better than the linear benchmark on 6 of 6 items. (e) A model in which digital leadership precedes collaboration had slightly lower information criteria in CB-SEM (BIC 388.3 vs 406.2 in semopy's units) despite a higher χ². Survey data of this kind cannot settle which ordering is causal.

# 5. Study 2 results: would employees accept an AI manager?

Measurement. With all five items per construct, effort expectancy (AVE 0.414) and social influence (AVE 0.475) failed the 0.50 threshold. Dropping EE4, SI1, EE3 (loadings 0.35, 0.59, 0.52) brought every AVE to at least 0.501, with composite reliability from 0.804 to 0.896. Discriminant validity between performance and effort expectancy was not supported: HTMT was 0.998 with a bootstrap 95% interval of [0.921, 1.077], which includes 1. In this sample, respondents did not distinguish expected performance benefits of an AI manager from its expected ease of use. I therefore re-estimated the model with a single merged expectancy construct: its path to intention was 0.215 and no other path changed by more than 0.004, so the substantive conclusions do not depend on how this problem is handled, but the separate PE and EE estimates should not be interpreted on their own.

Structural model. The predictors explained 47.1% of intention to accept an AI manager and, with intention, 57.1% of reported use.

| Path | Estimate | 95% bootstrap CI | p |
|---|---|---|---|
| Habit -> intention | 0.222 | [0.153, 0.294] | p < 0.001 |
| Hedonic motivation -> intention | 0.193 | [0.092, 0.300] | p < 0.001 |
| Facilitating conditions -> intention | 0.161 | [0.063, 0.254] | p = 0.001 |
| Performance expectancy -> intention | 0.159 | [0.073, 0.248] | p < 0.001 |
| Effort expectancy -> intention | 0.068 | [-0.027, 0.162] | p = 0.160 |
| Price value -> intention | 0.058 | [-0.019, 0.133] | p = 0.130 |
| Social influence -> intention | -0.006 | [-0.081, 0.074] | p = 0.923 |
| Intention -> use | 0.434 | [0.362, 0.507] | p < 0.001 |
| Habit -> use | 0.269 | [0.202, 0.334] | p < 0.001 |
| Facilitating conditions -> use | 0.203 | [0.129, 0.273] | p < 0.001 |

![Figure 2. Predictors of intention to accept an AI manager (PLS-SEM path coefficients, 95% bootstrap CIs).](../results/figures/study2_paths_BI.png)

Social influence was the clearest null result: what important others think did not shift intention to accept an AI manager. PLSpredict was positive for every intention and use item; PLS beat the linear benchmark on 5 of 5 intention items and 4 of 5 use items. Excluding the straight-lining respondent changed no path by more than 0.011, and adding age, gender and work experience as controls left the same four predictors of intention significant (OLS on construct scores).

Configurations (fsQCA). No single condition was necessary for high intention (highest necessity consistency 0.813, for PE). Of 28 truth-table rows meeting the frequency threshold, only 1 was consistently sufficient: the configuration in which all seven conditions are high (consistency 0.915, coverage 0.423). Even with logical remainders, it did not simplify. Low intention behaved very differently: 8 rows were sufficient, and the parsimonious solution reduced to two simple recipes, ~EE*~HM (consistency 0.871, coverage 0.726); ~FC*~PV (consistency 0.894, coverage 0.663) (solution consistency 0.845, coverage 0.791). The complex solution for low intention:

| Configuration | Core conditions | Consistency | Raw coverage | Unique coverage |
|---|---|---|---|---|
| ~EE*~FC*~HAB*~HM*~PV | ~EE, ~FC, ~HM, ~PV | 0.955 | 0.534 | 0.014 |
| PE*~FC*~HAB*~HM*~PV*~SI | ~FC, ~PV | 0.968 | 0.307 | 0.008 |
| SI*~EE*~FC*~HAB*~HM*~PE | ~EE, ~HM | 0.974 | 0.353 | 0.017 |
| ~EE*~FC*~HM*~PE*~PV*~SI | ~EE, ~FC, ~HM, ~PV | 0.962 | 0.481 | 0.037 |
| ~EE*~HAB*~HM*~PE*~PV*~SI | ~EE, ~HM | 0.962 | 0.458 | 0.013 |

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
