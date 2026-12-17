# Beyond Victimization Loss Model

**What scams cost older victims beyond the money sent — and where prevention
buys the most harm reduction per false positive.**

Author: Ahmed Khubaib — MS in Quantitative Risk Analysis and
Management, Georgia State University (expected May 2027); BSc (Hons)
Management Science, LUMS.

Status: **research in progress, public-data v1.** A runnable scenario model
built on cited public aggregates, with every assumption labeled as an
assumption. It is not empirically validated on bank or agency partner data,
and it does not claim to be.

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
- `tests/` — unit, integration, property, and CLI end-to-end tests.

## Testing

50 tests (unittest) covering spliced-distribution math against analytic
values (CDF continuity at the splice, quantile/CDF inversion, density
integration, Pareto tail quantile), model-choice comparison, seeded
bootstrap reproducibility, reporting-interval ordering and reweighting,
harm-component ordering/monotonicity/channel and repeat-factor ordering,
intervention break-even sign flips, sensitivity ordering and bracketing,
input provenance validation, CLI end-to-end, and report-bundle
generation/reproducibility. All 50 pass locally, and GitHub Actions CI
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

Citation metadata is in `CITATION.cff`. Copyright © 2026 Ahmed Khubaib.
All rights reserved; no license is granted at this time. Cited public
figures remain the property of their respective publishers.
