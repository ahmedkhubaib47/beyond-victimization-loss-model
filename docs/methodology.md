# Methodology

## Estimands (kept separate, never collapsed silently)

1. Gross amount sent.
2. Unrecovered amount, by payment channel (recovery-rate scenarios).
3. Downstream financial costs (debt/fees; retirement-shortfall translation
   of the same dollars, reported alongside, never added).
4. Repeat-extraction expected value.
5. Family/victim time costs.
6. Agency/bank response costs.
7. Health/well-being: non-monetized risk band by default; monetized only
   as an explicit sensitivity.

Transfers vs resource costs: the unrecovered transfer is a victim loss
(and a U.S. welfare loss when the scammer is abroad) but partly a transfer
in global accounting. Downstream, time, and response costs are real
resource costs. `victim_harm`, `social_resource_cost`, and `total_harm`
are reported separately, each as low/base/high.

## Notation

- `A`: gross amount sent; `X`: random loss severity.
- `u`: splice threshold; `p_tail = P(X >= u)`; body family below `u`,
  Pareto/generalized-Pareto tail at or above `u`.
- `r`: channel recovery rate (range); unrecovered `U = A(1 - r)`.
- `k`: scam-type repeat-extraction factor; `f`: victim fragility index.
- `H`: expected total harm if scam (low/base/high); `p`: scam
  probability; `e`, `c`, `f_fp`: intervention efficacy, unit cost, and
  false-positive customer harm. Break-even `p* = (c + f_fp)/(eH + f_fp)`.

Identification assumptions: (i) severity families are compared, not
selected, because aggregates do not identify one family; (ii) reporting
propensity is scenario-specified by loss band, not estimated from
complaint data alone; (iii) recovery, repeat, downstream, and efficacy
parameters are assumption ranges ordered by qualitative evidence until
partner data identify them; (iv) health effects enter as a
non-monetized band because no identified dose-response is available.
Each assumption is listed with its sensitivity below.

## Severity model

Spliced distribution: truncated lognormal/gamma/Weibull body below
threshold `u`, Pareto or generalized-Pareto tail at or above `u`, splice
weight `p_tail = P(X >= u)`. Outputs: quantiles, `P(X > t)`,
`E[X | X > t]`, and dollar share above t for t in {$10k, $50k, $100k},
with expectations truncated at a wealth cap (default $2M) because real
losses are bounded by victim wealth.

Identification warning: published aggregates (a median, band shares, a
tail dollar share) do not identify a severity family; different families
fit the same aggregates and disagree on tail quantities. The model-choice
comparison table is therefore a primary output. Likewise
`alpha = tail_mean / (tail_mean - u)` is an identity, not an estimate; it
is exposed only for sensitivity display. Reporting bias (propensity
rising with loss size) further inflates apparent tail heaviness in
complaint data, in a known direction and unknown magnitude.

## Reporting-bias scenarios

Band-specific dollar reporting rates (under $1k / $1k–$10k / $10k+)
produce implied totals. The FTC method is one scenario family: 2.0%
reporting under $1,000 and 6.7% at $1,000+ (rates from nine enforcement
cases, none with average losses of $10,000+), with the conservative end
assuming 100% reporting at $10,000+. A logistic reporting-propensity
scenario and capped inverse-probability reweighting (with effective
sample size) are provided for microdata. All outputs are scenario
intervals, not confidence intervals.

## Harm accounting

For amount `A`, channel recovery range `r`, scam-type repeat factor `k`,
and victim fragility `f` (wealth, income, age):

- unrecovered = A × (1 − r), range-inverted (low harm = high recovery);
- downstream = unrecovered × debt/fee share × (0.5 + f);
- repeat expected = unrecovered × k;
- family/time = hours range × value per hour;
- response = unit-cost range;
- retirement translation: annuity-equivalent annual loss over the
  horizon at the discount rate, years of income, share of liquid wealth;
- health band from unrecovered share of liquid wealth
  (<2% low, <10% moderate, <35% high, otherwise severe).

## Intervention model

For scam probability `p`, expected harm `H`, efficacy `e`, unit cost
`c`, false-positive customer harm `f`:

- expected net benefit = p·e·H − c − (1−p)·f
- break-even p\* = (c + f) / (e·H + f)
- ranking metric: expected net benefit, with harm averted per
  false-positive dollar reported alongside.

## Assumption register (all values are scenarios, not estimates)

| Parameter | Location | Basis | Sensitivity (worked example) |
|---|---|---|---|
| Channel recovery ranges | `harm.DEFAULT_RECOVERY_RATES` | Ordered by rail reversibility; no public U.S. channel×age recovery table exists | Dominant: swing $20,805 |
| Repeat factors | `harm.DEFAULT_REPEAT_FACTORS` | Qualitative repeat-victimization evidence by script type | Dominant: swing $20,250 |
| Debt/fee share 1%/4%/12% | `HarmAssumptions` | Scenario range; FINRA indirect-cost incidence is not a dose-response | Second-order: swing $4,461 |
| Family hours 4/15/60 at $25/h | `HarmAssumptions` | Scenario range pending victim/caregiver survey | Second-order: swing $1,400 |
| Response cost $250/$900/$3,500 | `HarmAssumptions` | Scenario range; APS case-cost studies are state- and selection-specific | Second-order: swing $3,250 |
| Intervention efficacies/costs | `interventions.DEFAULT_INTERVENTIONS` | Scenario values pending pilot measurement | Ranking/break-even only; not in total harm |
| Reporting propensity defaults | `reporting.reporting_probability` | Illustrative, roughly matching FTC band rates | Scales national intervals; not in per-payment harm |

Replacing these ranges with partner-measured distributions is the
validation roadmap in the README. Until then, any use of outputs must
carry the ranges and labels with the numbers.

## Sensitivity and calibration protocol

`sensitivity_analysis` (CLI: `sensitivity`) moves each assumption to
its low and high register values one at a time and ranks parameters by
the swing in base total harm. For the $50,000 bank-transfer worked
example, channel recovery rate and repeat factor dominate the swing;
debt/fee share, response cost, and family time are second-order. That
ordering is a data-collection priority list, not an uncertainty
interval: no probabilities are assigned to assumption values.

Calibration/backtest protocol (not yet run; requires later-year or
partner data): (1) fit severity families to one FTC year and check
tail-share and quantile predictions against the next; (2) compare
implied totals with FTC/AARP/CFPB/SHED benchmarks without summing
overlapping systems; (3) replace recovery/repeat/efficacy ranges with
partner-measured distributions and re-rank interventions; (4) report
where assumption ranges failed to bracket measured values. Until those
checks exist, outputs are scenarios for research and policy design.
