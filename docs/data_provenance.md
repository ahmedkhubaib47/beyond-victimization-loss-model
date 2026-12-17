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

## Provenance table (generated from `data/beyond_inputs.json`)

| Figure | Value | Source | Population | Definition | Accessed |
|---|---:|---|---|---|---|
| `ftc_2024_reported_60plus` | 2.4e+09 USD | [FTC Protecting Older Consumers 2024-2025 (1 Dec 2025)](https://www.govinfo.gov/content/pkg/CMR-FT1-00197928/pdf/CMR-FT1-00197928.pdf) | consumers aged 60+ reporting to FTC Consumer Sentinel | Reported fraud losses, consumers 60+ reporting to Consumer Sentinel (age-known subset), 2024; publisher-rounded | 2026-12-17 |
| `ftc_2024_median_60plus` | 900 USD | [FTC Protecting Older Consumers 2024-2025 (1 Dec 2025)](https://www.govinfo.gov/content/pkg/CMR-FT1-00197928/pdf/CMR-FT1-00197928.pdf) | consumers aged 60+ reporting a loss to FTC Consumer Sentinel | Median reported loss among 60+ loss reports, 2024 (80+: $1,650) | 2026-12-17 |
| `ftc_2024_tail_share_reports` | 0.05 share | [FTC Protecting Older Consumers 2024-2025 (1 Dec 2025)](https://www.govinfo.gov/content/pkg/CMR-FT1-00197928/pdf/CMR-FT1-00197928.pdf) | consumers aged 60+ reporting a loss to FTC Consumer Sentinel | Share of 60+ loss reports over $100,000, 2024 | 2026-12-17 |
| `ftc_2024_tail_share_dollars` | 0.68 share | [FTC Protecting Older Consumers 2024-2025 (1 Dec 2025)](https://www.govinfo.gov/content/pkg/CMR-FT1-00197928/pdf/CMR-FT1-00197928.pdf) | consumers aged 60+ reporting a loss to FTC Consumer Sentinel | Share of aggregate reported 60+ losses in reports over $100,000, 2024 | 2026-12-17 |
| `ftc_2024_underreporting_low_60plus` | 1.01e+10 USD | [FTC Protecting Older Consumers 2024-2025 (1 Dec 2025)](https://www.govinfo.gov/content/pkg/CMR-FT1-00197928/pdf/CMR-FT1-00197928.pdf) | consumers aged 60+, estimated incl. unreported | FTC conservative underreporting-adjusted estimate, 60+, 2024 (assumes 100% reporting at $10,000+) | 2026-12-17 |
| `ftc_2024_underreporting_high_60plus` | 8.15e+10 USD | [FTC Protecting Older Consumers 2024-2025 (1 Dec 2025)](https://www.govinfo.gov/content/pkg/CMR-FT1-00197928/pdf/CMR-FT1-00197928.pdf) | consumers aged 60+, estimated incl. unreported | FTC high underreporting-adjusted estimate, 60+, 2024 (2.0% reporting under $1,000; 6.7% at $1,000+) | 2026-12-17 |
| `ic3_2024_reported_60plus` | 4.885e+09 USD | [FBI IC3 Elder Fraud reporting 2024, via AARP summary of IC3 release](https://www.aarp.org/money/scams-fraud/fbi-report-fraud-2024/) | FBI IC3 complainants aged 60+ (age provided) | Reported losses, IC3 complainants 60+, 2024 (147,127 complaints) | 2026-12-17 |
| `aarp_norc_2023_efe_total` | 2.83e+10 USD per year | [AARP BankSafe / NORC, Scope of Elder Financial Exploitation (2023)](https://www.aarp.org/content/dam/aarp/money/scams-and-fraud/2023/true-cost-elder-financial-exploitation.doi.10.26419-2Fppi.00194.001.pdf) | adults over 60, United States | Estimated elder financial exploitation stolen per year, age >60 (about $8bn strangers, $20.3bn known others) | 2026-12-17 |
| `finra_2015_nontraditional_cost_share` | 0.65 share | [FINRA Investor Education Foundation, Non-Traditional Costs of Financial Fraud (2015)](https://finrafoundation.org/sites/finrafoundation/files/non-traditional-costs-financial-fraud_0_0.pdf) | self-reported victims age 25+, n=600 (not older-specific) | Share of self-reported financial-fraud victims reporting at least one serious non-financial cost (stress 50%, depression 35%, indirect financial costs 47%) | 2026-12-17 |
| `cfpb_sar_average_loss_70plus` | 4.18e+04 USD | [CFPB elder financial exploitation SAR study (2019)](https://www.consumerfinance.gov/archive/blog/financial-institutions-report-widespread-elder-financial-abuse/) | victims over 70 in institution-filed EFE SARs who lost money | Average loss among over-70 victims in elder financial exploitation SARs, 2013-2017 (7% lost over $100,000) | 2026-12-17 |
| `uk_psr_app_reimbursement_share` | 0.88 share | [UK Payment Systems Regulator, one-year APP reimbursement update](https://www.psr.org.uk/news-and-updates/latest-news/news/one-year-on-impact-of-app-reimbursement-on-victims/) | UK Faster Payments/CHAPS APP scam claimants, all ages | Share of money lost to APP scams and claimed back that was returned, first nine months of UK reimbursement requirement (GBP 112m reimbursed; cap GBP 85,000) | 2026-12-17 |
| `gao_total_cost_gap` | — (qualitative finding) | [GAO-21-90, Elder Justice](https://www.gao.gov/products/gao-21-90) | United States elder financial exploitation | GAO finding: comprehensive data on total costs of elder financial exploitation do not exist; NAMRS does not collect cost data (status unchanged Jan 2025) | 2026-12-17 |
| `lexisnexis_bank_cost_multiplier` | 5.47 USD firm cost per USD 1 fraud | [LexisNexis Risk Solutions, True Cost of Fraud 2026](https://lexisnexisrisk.com/en-us/business-services/press-room/2026/tcof-ai-assisted-attacks) | U.S. financial-services firms (bank-side, all ages) | Vendor survey benchmark of financial-services firm cost per $1 of fraud, North America 2026 | 2026-12-17 |
