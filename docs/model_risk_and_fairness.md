# Model risk, validation status, and fairness

## Validation status (honest)

- **Implemented and unit-tested**: distribution math, interval
  arithmetic, harm accounting, intervention ranking, one-at-a-time
  sensitivity over the assumption register, CLI/report generation (see README Testing section and CI status).
- **Not validated**: every behavioral/economic parameter (recovery,
  downstream, repeat, efficacy) is a labeled scenario assumption. No
  partner data, pilot, or out-of-sample test has been run. Outputs are
  decision-support scenarios for research and policy design, not
  operational thresholds.

## Model-risk notes for institutional users

- Purpose limitation: prevention targeting and policy scenario analysis.
  Not for denying reimbursement, closing accounts, or scoring individual
  customers without independent validation and legal review.
- Key model risks: reporting-bias distortion of severity; family-choice
  disagreement in the tail; assumption ranges that may not bracket
  partner-measured values; repeat-factor and efficacy guesses; wealth
  cap choice driving capped means.
- Required before operational use: validation on the institution's own
  transaction/outcome data, backtesting of break-even probabilities,
  monitoring
  for drift by channel and scam type, and documentation aligned with
  the institution's model-risk policy.
- Uncertainty communication: low/base/high ranges and caveats must
  travel with every number exported from this model.

## Fairness and customer harm

- Age-based friction can burden legitimate payments (housing, medical,
  family support) and raises autonomy and discrimination concerns;
  interagency elder-financial-exploitation guidance warns that policies
  must not result in impermissible age discrimination. That is why
  false-positive harm is a first-class term in every intervention
  calculation, and why break-even probabilities — not blanket holds —
  are the output.
- Fragility uses wealth, income, and age only as harm-severity inputs
  for scenario analysis. Any operational use needs fairness review
  across age, race, income, disability, and language groups, plus an
  appeals/human-review path.
- Trusted-contact escalation involves third-party disclosure; consent
  and privacy design are deployment requirements, not afterthoughts.
