# Data provenance

All public figures live in `data/beyond_inputs.json`, each with source,
exact definition, population, URL, access date (2026-12-17), and notes.
The loader (`inputs.load_inputs`) rejects any figure missing provenance.

## What each source can and cannot support

- **FTC Protecting Older Consumers / Consumer Sentinel** — reported
  losses for the age-known subset of self-selected reports. Supports
  tail concentration and median severity among reports, and FTC-method
  underreporting intervals. Does not support incidence, downstream
  costs, or channel recovery rates.
- **FBI IC3 elder fraud** — voluntary internet-crime complaints, age
  where provided, sometimes filed on behalf of a business. Overlaps the
  FTC population; **never add FTC + IC3**.
- **AARP/NORC elder financial exploitation estimate** — triangulated
  headline including known-perpetrator exploitation; beyond-money costs
  narrated, not monetized. A benchmark to reconcile against, not an
  input to sum.
- **FINRA non-traditional costs survey** — self-reported victims age 25+;
  establishes that beyond-money costs are common (65% serious
  non-financial cost), not older-specific dose-response.
- **CFPB SAR study** — institution-detected suspicious activity;
  severity among detected cases, threshold- and filing-biased.
- **UK PSR APP reimbursement** — regulator-measured channel recovery
  under a reimbursement mandate (88% of claimed money returned, first
  nine months; cap £85,000; 49% of victims did not claim). Proves
  channel recovery is measurable and policy-responsive; not a U.S.
  baseline.
- **GAO-21-90** — comprehensive total-cost data do not exist; NAMRS
  collects no cost data (unchanged as of Jan 2025). The official gap
  this model is designed around.
- **LexisNexis True Cost of Fraud** — bank-side firm-cost multiplier
  ($5.47 per $1). Included only with its warning: never apply a
  firm-cost multiplier to victim losses.

## What does not exist publicly (the decisive gaps)

1. U.S. recovery/reimbursement rates by payment channel × age × scam type.
2. Causal dose-response from dollars lost (or share of wealth) to debt,
   bankruptcy, housing loss, health, or mortality for scam victims.
3. National family/caregiver time-cost series for older scam victims.
4. Per-case agency/bank response costs by channel and severity.
5. Legitimate-transfer denominators needed to price false-positive
   friction at scale.

Items 1, 4, and 5 require partner transaction data; items 2 and 3
require victim follow-up measurement. The synthetic severity sample in
`report.synthetic_demo_losses` is labeled synthetic wherever used and
supports no empirical claim.
