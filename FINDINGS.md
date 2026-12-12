# Next Cohort: results and limits

The registered primary comparison does not establish improvement. At 10% capacity, calibrated ranking increases the average absolute two-group FPR gap by **1.0464 percentage points** relative to raw ranking. The paired block-bootstrap 95% interval is **−0.7483 to +2.8776 pp**. Six blocks worsen, two improve. Eight historical test blocks, correlated expanding training windows and one old dataset do not support a general policy claim.

## Same-capacity controls

Logistic model, 10% capacity, eight-block means:

| Policy | Absolute FPR gap | Precision | Recall | Mean absolute count error |
|---|---:|---:|---:|---:|
| Raw exact rank | 1.9298 pp | 29.8125% | 14.7336% | 0 |
| Calibrated exact rank | 2.9762 pp | 30.9375% | 15.6774% | 0 |
| Selection quota | 1.0430 pp | 29.9375% | 14.7961% | 0 |
| Released group thresholds | 3.7738 pp | Undefined in 2/8 blocks | 41.9015% | 631.375 records |

Selection quota is a strong conventional control, not a claim of demographic or ethical adequacy. It targets selection prevalence rather than FPR. Source thresholds do not hold test capacity constant, so their higher recall is not a same-budget advantage. Their full source module replay exactly matches the AST execution in all 144 conditions. This is behavior under this historical shift, not an accusation that the toolkit promises exact future-cohort capacity.

## Complete first run

All 16 predictor fits and 144 model/cohort/capacity cells completed. Four policies yield 576 aggregate evaluations; all source postprocessing fits completed. There are 125 calibrated cutoffs with multiple records. The largest attainable gap-range width is 73.6645 pp across the complete registered secondary grid. This is a descriptive maximum, not the primary result. It uses known test labels only to audit all feasible tied-cutoff alternatives, never to choose the saved hash ordering.

Independent saved-score checks reconstruct all policy confusion counts, calibration, exact capacities and 483,913 feasible negative-count pairs. The separate authored oracle exhaustively checks 1,575 eight-record fixtures. A scalar bootstrap/summary checker corroborates the primary and all 72 secondary summaries. These checks do not independently refit predictors or reproduce the entire Flow experiment framework. The source replay uses unchanged pinned modules with a logging import shim, and is implementation corroboration rather than an independent fairness algorithm.

## First failure, preserved

The initial summary script failed when averaging precision values that included None: a policy selecting no records has undefined precision. Original study/analyze.py remains frozen. study/analyze_v2.py preserves undefined means and reports the number of blocks with defined precision. First cells, scores, model run, warnings and original failure were preserved; no model rerun or retuning occurred.

## Scope

Data are historical bank term-deposit subscriptions, not social need or eligibility. Age slices are authored. Duration and age are omitted from predictor features. No individual applicant should be ranked or acted on with this application. The public browser projection contains aggregate evidence only. Chronological order does not supply exact individual dates or repeated-client identifiers. The study is an extension of an auditing workflow, not new general-purpose fairness methodology or a reproduction of every published benchmark. No outreach sent.
