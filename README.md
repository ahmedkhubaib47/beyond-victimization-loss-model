# Beyond Victimization Loss Model

**What scams cost older victims beyond the money sent — and where prevention
buys the most harm reduction per false positive.**

Author: Ahmed Khubaib — MS in Quantitative Risk Analysis and
Management, Georgia State University (expected May 2027); BSc (Hons)
Management Science, LUMS · [LinkedIn](https://www.linkedin.com/in/ahmed-khubaib47)

Status: **research in progress, public-data v1.** A runnable scenario model
built on cited public aggregates, with every assumption labeled as an
assumption. It is not empirically validated on bank or agency partner data,
and it does not claim to be.

## Abstract

Scam losses among older adults are heavy-tailed and only partly
recoverable, and the harm extends beyond the amount sent. This
repository implements a scenario model that (i) represents loss severity
with spliced body/tail distributions and reports disagreement across
families, (ii) converts reported losses into underreporting intervals
rather than point totals, (iii) accounts separately for unrecovered
transfer, repeat extraction, downstream financial costs, family time,
and response costs, with health effects kept non-monetized by default,
and (iv) ranks prevention interventions by expected harm averted per
false positive. All public inputs are provenance-tracked; all
channel-recovery, downstream, repeat, and efficacy parameters are
labeled scenario assumptions pending partner data. The model is a
research and policy-design tool, not an empirically validated predictor.

## Contributions

1. A severity-first formulation of elder-scam harm: quantiles, expected
   shortfall, and dollar shares above $10k/$50k/$100k, with model-choice
   disagreement treated as a primary output because published aggregates
   do not identify a single distribution.
2. Reporting-bias intervals in place of single-point national totals,
   following the structure of the FTC underreporting method.
3. Separate beyond-money-sent harm accounting (unrecovered, repeat,
   downstream, time, response; health non-monetized by default), with
   transfers distinguished from real resource costs.
4. A prevention-targeting layer that ranks warnings, verification,
   trusted-contact escalation, holds, branch escalation, and
   reimbursement by expected net benefit and break-even scam probability.
5. A provenance-tracked input set and one-command, seeded reproduction
   of every table and figure.

**Non-claims.** This project does not claim to be the first estimate of
total elder-fraud cost, does not produce a single national total, does
not estimate causal health or mortality effects, does not sum
overlapping FTC/IC3/SAR systems, and does not apply bank-side cost
multipliers to victim losses. It is not validated for individual
customer scoring or operational thresholds without partner data and
fairness/legal review.

## Why this exists

Elder-fraud measurement mostly counts victimization incidence and reported
dollars. But severity is heavy-tailed and recovery depends on the payment
rail: in FTC Consumer Sentinel data for 2024, reports of losses over
$100,000 were about 5% of older adults' (60+) loss reports yet 68% of
reported dollars, against a median reported loss of $900. The harm of a
scam payment also does not stop at the amount sent — unrecovered savings,
debt and fees, repeat extraction by the same script, family time, agency
and bank response costs, and health/well-being effects all follow, and
they scale with the victim's balance-sheet fragility, not just the amount.

Existing work covers the components separately: the FTC estimates
underreporting-adjusted totals ($10.1–$81.5 billion for 60+ in 2024,
depending on the high-loss reporting assumption), AARP/NORC estimates
$28.3 billion/year of elder financial exploitation, FINRA has surveyed
non-traditional costs, state APS studies have costed agency response, and
vendors such as Carefull sell monitoring and guardianship. GAO has found
that comprehensive data on total costs do not exist. What none of those
provides — and what this model builds — is a single decision tool that
converts a prospective payment (amount × channel × scam type × victim
fragility) into expected **unrecovered + downstream harm**, and ranks
interventions (warning, step-up verification, trusted-contact escalation,
transaction hold, branch escalation, reimbursement) by **expected harm
averted per false positive**, so agencies and financial institutions can
target prevention where it matters most.

## What it does

1. **Severity distribution** (`severity.py`) — spliced body/tail models
   (lognormal/gamma/Weibull body + Pareto/generalized-Pareto tail) with
   quantiles, exceedance probabilities, expected shortfall and dollar
   shares above $10k/$50k/$100k, wealth-capped expectations, bootstrap
   intervals, and a model-choice comparison table. Disagreement across
   families is reported, not hidden: published aggregates do not identify
   one true distribution, and a Pareto index backed out of a single tail
   mean is an algebraic transform, not an estimate — the code says so.
2. **Reporting bias** (`reporting.py`) — band-specific reporting-rate
   scenarios producing FTC-style low/high intervals, a logistic
   reporting-propensity scenario, and capped inverse-probability
   reweighting with effective sample size. National totals are always
   intervals, never single points.
3. **Beyond-money-sent harm** (`harm.py`) — separate low/base/high ranges
   for unrecovered transfer by channel, downstream financial costs,
   repeat-extraction expected value, family/time, and agency/bank
   response costs; retirement-shortfall translation (years of income,
   share of liquid wealth); health/well-being as a non-monetized risk
   band by default, monetized only as an explicit caller-supplied
   sensitivity. Transfers and real resource costs are distinguished.
4. **Prevention targeting** (`interventions.py`) — expected net benefit,
   harm averted per false-positive dollar, and break-even scam
   probability per intervention; a targeting grid over amount × channel.
5. **Cited inputs** (`data/beyond_inputs.json`) — every public figure with
   source, definition, population, URL, and access date. FTC, IC3, and
   SAR figures overlap and are never summed; bank-side cost multipliers
   are never applied to victim losses.
6. **CLI + report bundle** (`cli.py`, `report.py`) — `assess`, `rank`,
   `grid`, `sensitivity` (one-at-a-time tornado over the assumption
   register), `inputs`, and `report` commands producing CSV/JSON tables and
   a markdown/HTML summary with caveats inline.

## Worked example (actual output, scenario assumptions)

`results/report/` comes from the report command below. For a $50,000 bank
transfer flagged as a possible investment scam (default profile: age 72,
$150k liquid wealth, $45k income):

- Expected total harm if scam: **$51,415 / $68,147 / $81,349**
  (low/base/high) — unrecovered transfer $45,000 base, plus
  repeat-extraction expected value $20,250, downstream $1,622,
  family/time $375, response $900; health band **high** (non-monetized);
  retirement translation 1.00 years of income, 30% of liquid wealth.
- At an assumed 5% scam probability, intervention ranking by expected
  net benefit: reimbursement guarantee ($2,832) > branch escalation
  ($2,446) > 24h hold ($2,231) > trusted-contact escalation ($1,811) >
  step-up verification ($1,175) > warning banner ($509), with break-even
  scam probabilities from 0.02% to 0.53%.

These are scenario calculations under the labeled assumption ranges in
`harm.py`/`interventions.py`, not measured effect sizes. The
`sensitivity` command shows which assumptions drive that total: for the
worked example, channel recovery rate (swing $20,805) and repeat factor
($20,250) dominate; debt/fee share, response cost, and family time move
the total far less. That ordering is the data-collection priority list.

## Related work

| Source | What it establishes | What it does not provide |
|---|---|---|
| FTC, *Protecting Older Consumers 2024–2025* [1] | Reported 60+ losses ($2.4B, 2024), median $900, tail concentration (about 5% of loss reports over $100k = 68% of dollars), underreporting interval $10.1–$81.5B | Downstream costs; channel recovery; fitted severity distribution; targeting thresholds |
| AARP BankSafe/NORC (2023) [2] | $28.3B/year elder financial exploitation estimate, including known perpetrators; beyond-money costs narrated | Monetized downstream costs; severity tail; channel model |
| FINRA Foundation (2015) [3] | Non-traditional costs are common (65% serious non-financial cost, age 25+, n=600) | Older-specific, severity- or channel-conditional dose-response |
| CFPB SAR study (2019) [4] | Institution-detected severity (average loss $41,800 over 70; 7% over $100k) | Population totals; recovery outcomes; downstream costs |
| FBI IC3 elder fraud (2024) [5] | Reported internet-crime losses, 60+ ($4.885B; 147,127 complaints) | Non-overlapping totals (overlaps FTC); downstream costs |
| UK Payment Systems Regulator [6] | Channel recovery under an APP reimbursement mandate (88% of claimed money returned, first nine months; £85,000 cap) | U.S. baseline; older-specific downstream costs |
| GAO-21-90 [7] | Comprehensive total-cost data do not exist; NAMRS collects no cost data | The missing measurement itself |
| LexisNexis True Cost of Fraud (2026) [8] | Bank-side firm cost ($5.47 per $1 of fraud) | Victim-side harm; must not be applied to victim losses |

State Adult Protective Services cost studies have costed agency and
public-benefit response for APS-selected cases, and cost-of-crime and
operational-risk loss-distribution methods supply the accounting and
frequency/severity antecedents adapted here; no figures from those
literatures are used as inputs, because their populations and estimands
differ. The contribution of this repository is the joint, decision-
oriented combination — severity tail, reporting intervals, separate
beyond-transfer accounting, and intervention ranking — not any single
component.

## Figures

All figures are generated from model outputs by
`scripts/reproduce.py` under the labeled scenario assumptions.

![Figure 1. Severity model-choice disagreement on the labeled synthetic demo sample.](results/figures/fig1_severity_model_choice.svg)

*Figure 1. Dollar shares above $10k and $100k disagree across spliced
families fitted to the same synthetic demo sample; that disagreement is
reported rather than resolved by assertion.*

![Figure 2. Harm decomposition for the worked example.](results/figures/fig2_harm_decomposition.svg)

*Figure 2. Low/base/high harm decomposition for a $50,000 bank-transfer
investment scam. Health effects are excluded (non-monetized band: high).*

![Figure 3. Sensitivity tornado.](results/figures/fig3_sensitivity_tornado.svg)

*Figure 3. One-at-a-time sensitivity of total harm. Channel recovery
and repeat factor dominate; swings are scenario ranges, not confidence
intervals. Table: `results/report/sensitivity_tornado.csv`.*

![Figure 4. Intervention ranking.](results/figures/fig4_intervention_ranking.svg)

*Figure 4. Expected net benefit per flagged payment at an assumed 5%
scam probability, with break-even probabilities. Efficacies and costs
are scenario assumptions.*

## Quickstart

```bash
python -m pip install -r requirements.txt
PYTHONPATH=src python -m beyond_victimization assess --amount 50000 --channel bank_transfer --scam-type investment
PYTHONPATH=src python -m beyond_victimization rank --amount 50000 --p-scam 0.05
PYTHONPATH=src python -m beyond_victimization grid
PYTHONPATH=src python -m beyond_victimization sensitivity --amount 50000
PYTHONPATH=src python -m beyond_victimization inputs
PYTHONPATH=src python -m beyond_victimization report --out results/report
PYTHONPATH=src python -m unittest discover -s tests -v
```

Reproduce every table and figure with one seeded command (Python 3.11/3.12; dependencies in `requirements.txt`):

```bash
PYTHONPATH=src python scripts/reproduce.py
```

Outputs are deterministic under seed 20261217; rerunning regenerates `results/report/` (including `sensitivity_tornado.csv`) and `results/figures/` identically.

Or install the package: `python -m pip install .` then
`beyond-victimization assess --amount 50000`.

Worked examples for agency and bank users are in `examples/`.

## Repository layout

- `src/beyond_victimization/` — severity, reporting, harm, interventions,
  inputs, report, CLI.
- `data/beyond_inputs.json` — provenance-tracked cited public figures.
- `docs/methodology.md` — estimands, equations, assumption register.
- `docs/data_provenance.md` — sources, definitions, what does not exist.
- `docs/model_risk_and_fairness.md` — validation status, limitations,
  fairness and model-risk notes for institutional users.
- `examples/` — agency targeting and bank friction-threshold examples.
- `results/report/` — generated worked-example bundle (CSV/JSON/md/html).
- `results/figures/` — deterministic SVG figures from model outputs.
- `scripts/reproduce.py` — one-command reproduction of all results.
- `CHANGELOG.md`, `CONTRIBUTING.md` — version history and contribution terms.
- `tests/` — unit, integration, property, and CLI end-to-end tests.

## Testing

52 tests (unittest) covering spliced-distribution math against analytic
values (CDF continuity at the splice, quantile/CDF inversion, density
integration, Pareto tail quantile), model-choice comparison, seeded
bootstrap reproducibility, reporting-interval ordering and reweighting,
harm-component ordering/monotonicity/channel and repeat-factor ordering,
intervention break-even sign flips, sensitivity ordering and bracketing,
input provenance validation, CLI end-to-end, report-bundle
generation/reproducibility, and deterministic figure generation
(byte-identical SVG output across reruns). All 52 pass locally, and GitHub Actions CI
(`.github/workflows/tests.yml`, Python 3.11/3.12) is enabled and
passing; `docs/ci-tests.yml` is a reference mirror of that workflow.

## Limitations (read before using any number)

- Channel recovery rates, downstream shares, repeat factors, and
  intervention efficacies are **scenario assumptions**, ordered by rail
  reversibility and qualitative evidence. No public U.S. recovery table
  by channel × age × scam type exists; partner transaction and outcome
  data is the decisive missing input.
- Complaint aggregates are self-selected; reporting rises with loss
  size, so apparent tail heaviness is partly reporting bias. Intervals
  and sensitivity ranges are the product, not decoration.
- Health/mortality effects are not monetized by default: associations
  with stress, anxiety, and depression are consistent, but causal
  dose-response by dollars lost is not established.
- Severity families fitted to the same aggregates disagree; the
  comparison table is the honest output.
- Age-based friction carries fairness, autonomy, and customer-harm
  risks; false-positive harm is modeled explicitly for that reason.

## How an agency or institution would use this

- **Agency / aging network:** run `grid` and `rank` over scam types and
  channels to see where expected harm concentrates, then aim education,
  hotline staffing, and APS triage at those cells — carrying the ranges,
  not point values, into any allocation decision.
- **Bank / credit union / brokerage:** run `assess` and `rank` at your
  own amount thresholds to compare warning, step-up, trusted-contact,
  hold, and reimbursement options by harm averted per false positive,
  then replace the assumption ranges with your measured recovery,
  repeat, and efficacy rates before setting any operational threshold.
- **What a partner would need to supply to validate it:** de-identified
  attempted/completed scam payments by channel and scam type, actions
  taken (warning/hold/trusted contact), recovery/reimbursement outcomes,
  repeat attempts, and downstream account outcomes; for agencies, case
  and public-benefit costs. No individual customer scoring is supported
  without that validation and fairness/legal review (see
  `docs/model_risk_and_fairness.md`).

## Roadmap to validation

1. Partner data: one bank/brokerage or payment firm (attempted/completed
   scam payments, channel, warnings/holds/trusted-contact actions,
   recovery, repeat attempts, downstream account outcomes) and one state
   APS/aging agency (case and public-benefit costs).
2. Victim follow-up survey (6/12 months): debt, housing, health, family
   time — replacing assumption ranges with measured distributions.
3. Out-of-sample tail calibration against later FTC/IC3 years;
   benchmarking against FTC/AARP/CFPB/SHED totals; fairness audit.
4. Pilot intervention efficacy measurement before any threshold is
   recommended operationally.

## Citation and copyright

Citation metadata is in `CITATION.cff`. If you use this model, please
cite it as:

```bibtex
@software{khubaib_beyond_victimization_2026,
  author  = {Khubaib, Ahmed},
  title   = {Beyond Victimization Loss Model},
  version = {0.2.0},
  year    = {2026},
  url     = {https://github.com/ahmedkhubaib47/beyond-victimization-loss-model},
  note    = {Research in progress, public-data v1; scenario assumptions
             are labeled and are not empirical estimates}
}
```

Copyright © 2026 Ahmed Khubaib. All rights reserved; no license is
granted at this time (see `CONTRIBUTING.md`). Cited public figures
remain the property of their respective publishers.

## References

[1] Federal Trade Commission. *Protecting Older Consumers 2024–2025.*
December 1, 2025.
https://www.govinfo.gov/content/pkg/CMR-FT1-00197928/pdf/CMR-FT1-00197928.pdf

[2] AARP BankSafe and NORC at the University of Chicago. *The Scope of
Elder Financial Exploitation: What It Costs Victims.* 2023.
https://www.aarp.org/content/dam/aarp/money/scams-and-fraud/2023/true-cost-elder-financial-exploitation.doi.10.26419-2Fppi.00194.001.pdf

[3] FINRA Investor Education Foundation. *Non-Traditional Costs of
Financial Fraud.* 2015.
https://finrafoundation.org/sites/finrafoundation/files/non-traditional-costs-financial-fraud_0_0.pdf

[4] Consumer Financial Protection Bureau. Elder financial exploitation
suspicious activity report study. 2019.
https://www.consumerfinance.gov/archive/blog/financial-institutions-report-widespread-elder-financial-abuse/

[5] Federal Bureau of Investigation, Internet Crime Complaint Center.
Elder fraud reporting, 2024 (via AARP summary of the IC3 release).
https://www.aarp.org/money/scams-fraud/fbi-report-fraud-2024/

[6] UK Payment Systems Regulator. One-year update on APP scam
reimbursement. https://www.psr.org.uk/news-and-updates/latest-news/news/one-year-on-impact-of-app-reimbursement-on-victims/

[7] U.S. Government Accountability Office. *Elder Justice* (GAO-21-90).
https://www.gao.gov/products/gao-21-90

[8] LexisNexis Risk Solutions. *True Cost of Fraud.* 2026.
https://lexisnexisrisk.com/en-us/business-services/press-room/2026/tcof-ai-assisted-attacks

All web sources accessed December 17, 2026. Exact figure definitions,
populations, and notes are in `data/beyond_inputs.json` and
`docs/data_provenance.md`.
