# Quote logger v3.2 for the prospective test

Code deposited for the pre-analysis plan "A prospective test of order size and tradability in Kalshi mention markets" (Zenodo, doi:10.5281/zenodo.24443393). Author: Franklin Cabrera Ordonez, University of Pennsylvania. Licence: MIT.

## What it does
Reads Kalshi's public API (no key). It lists series whose ticker contains MENTION, then their open events and markets. For events whose earliest market opened on or after the registration date (`--after`), it records the market's scheduled-time fields when first seen (description only; the plan anchors the test time on public schedules), and every `--interval` seconds (default 60) appends one compact record per open market to a daily gzip file: the time, the ticker, and the top five YES bids and top five NO bids as [price, size]. The best YES ask is 1 minus the best NO bid. If an order book has an unrecognized layout, the raw response is stored. At each UTC day change it writes the SHA-256 of the closed day's file to `hashes.csv`. It logs failures, including the API's error text, to `logger.log`, and never stops on a failed request.

## Files
- `kalshi_quote_logger_v3_2.py`: the logger. Needs Python 3 and the `requests` package.
- `run_logger.ps1`: restarts the logger on Windows if it stops.
- `schedule_log_template.csv`: the log in which each event's public scheduled start time is recorded by hand before the event starts (event ticker, scheduled start in UTC, source URL, time recorded, recorder).

## Use
    py kalshi_quote_logger_v3_2.py --dry-run 5 --out quote_log_dryrun        # 5-minute test, at most 10 markets
    .\run_logger.ps1                                                          # the real run; stop with Ctrl+C

Options: `--after` (UTC time; log only events opened on or after it), `--max-events` (default 600; the plan closes at 450 eligible events), `--interval`, `--batch`, `--discover-every`, `--out`.

## Status and limits
Dry runs on the live API on 2026-11-22 returned order books for open earnings-call mention markets, and the batch request worked with a repeated `tickers` parameter. The logger has not yet run for days at scale. Kalshi may change its API or rate limits. Storage is about 340 MB per day before compression for 1,000 markets at 60 seconds. The data it writes are Kalshi API data: they are kept local and are not published without Kalshi's written authorization. The hashes in `hashes.csv` are to be committed to a public repository at least weekly, as the plan states.

## What this deposit does not change
Hypotheses, definitions, test times and the analysis are as in the registered plan. This deposit only supplies the data-collection code the plan promised before the first test time.

## Version note
v3.2 supersedes v3.1 (doi:10.5281/zenodo.24446207). Changes: the series list is shuffled with a fixed seed so that `--max-events` samples across series instead of taking alphabetical order; `--always` lets the study's series bypass the cap; and when no market qualifies the logger waits the full discovery interval instead of repeating the discovery every cycle (v3.1 did this in its first live start with `--after 2026-11-22`, which excluded every event). Data collection logic, record format and hashing are unchanged. `run_logger.ps1` now takes `-After`, `-Out` and `-MaxEvents`, and defaults to the capture week.
