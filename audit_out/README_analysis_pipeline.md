# Analysis pipeline: salience and mispricing in Kalshi mention markets

Companion code for the pre-registration at https://osf.io/dtejk/ (embargoed until 2028-01-31). This code is archived in a separate repository because OSF stopped allowing new projects after the pre-registration was filed.

**Notebook:** `kalshi_event_window_audit.ipynb` (60 cells, unexecuted, no saved outputs)
**SHA-256 of the notebook:** `cc774a7b975731eaf367f9476faef167bba3edc20566b7040d3638d75931e829`

## Status at upload

- Archived on: ____________ (the publication date shown on the archive record for this file), **before** the confirmatory run.
- Cell 45 (the confirmatory run) had **not** been run at upload. It is the first step that reads confirmation outcomes.
- The estimation code (Cells 41, 42, 45a) and the confirmatory cell (Cell 45) were tested on simulated data only.
- This statement is attested by the author; the archive's publication date, its DOI and the hash above are the checkable parts.

## What the cells do (approximate map; some cells were run interactively and out of order)

| Cells | Purpose | Reads outcomes? |
| --- | --- | --- |
| 01-06 | Imports, configuration, Kalshi public API client, trade parsing and cached fetching | no |
| 07-16 | Fed funds series search and the intraday data audit (a closed design) | no |
| 17-23, 21a-22b | Discovery of Fed press-conference mention markets, contract rules, transcript reproduction | Fed only |
| 24-28 | Fed exploratory analyses (calibration, bid-ask bounce, spreads, tradability) | Fed only |
| 29-30 | Census of mention series; contract timing metadata | series-level YES shares only |
| 31-34 | Coverage probes at candidate test times; sample sizing | no (prices and order counts, development events) |
| 35-38 | Salience data-access probes; count-format audit and fix; Wikipedia mapping hand-check sheet | no |
| 39 | Sample freeze with SHA-256 hashes (sample_freeze_events.csv, sample_freeze_contracts.csv) | no |
| 40, 40a | Wikipedia page-view download and the salience index | no |
| 41 | H1 and H2 estimation functions (OLS with event fixed effects, CR1, wild cluster bootstrap) | no |
| 42 | Baseline word rates and the orthogonalization slope g | development only |
| 43 | Test-price download (trades only) | no |
| 44, 44a, 44b | Development debug assembly (shuffled outcomes), cross-check, confirmation sample counting | development, shuffled only |
| 45a | Conditional logit (robustness) | no |
| 45 | **The confirmatory run** (guarded: token, OSF answer, registered hashes, complete prices, result-file lock) | confirmation, first read |

## Registered settings used in the code

Test time: last close minus delta hours, with delta set per series from development coverage. Price band 0.10 to 0.90. One-sided wild cluster bootstrap-t, 9,999 draws, seed 20261119, CR1 standard errors by event. Taker fee 0.07 x p x (1 - p). The frozen sample hashes are in Cell 45.

## Dependencies

Python 3, pandas, numpy, scipy, requests. Data sources: Kalshi's public API (market metadata, trades, resolution results) and the Wikimedia APIs (page views, titles). Files written by the cells are in a folder named `audit_out`; the frozen sample files and hashes are in the registration.

## After the run

Cell 45 writes `confirmatory_results.json`, `confirmatory_robustness.csv`, `confirmatory_missingness_by_series.csv` and `confirmatory_analysis_table.csv`, and refuses to run again while the result file exists. Any rerun or change after the result has been seen is a deviation from the registered plan and will be reported as one.
