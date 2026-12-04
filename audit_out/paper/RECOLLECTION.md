# Re-collecting the data

This package leaves out the row-level Kalshi files because Kalshi's Developer Agreement restricts sharing API data. This file says how to rebuild them. Kalshi's API output can change, so a re-collection may differ from the original; the SHA-256 values in OMITTED_FILES.csv and REGISTERED_IDENTIFIERS.txt are the reference.

## The frozen sample (sample_freeze_events.csv, sample_freeze_contracts.csv)
- SHA-256 of sample_freeze_events.csv: 78ecfc8cdaf6ca808ba3104d44136bee45b1c7d0a9eb1f14e58e70a3ca0afa6c
- SHA-256 of sample_freeze_contracts.csv: c254a78b9ef45479e8c849fbf05b8dd9f81c6776fc73580010e2a792d8367531
- Events: 1171 ({'development': 845, 'confirmation': 326}); contracts: 24093 ({'development': 16691, 'confirmation': 7402}); series: 13.
- Development: events opened before 2026-07-01. Confirmation: events opened on or after 2026-07-01. Sample frozen 2026-11-18 22:07:29 UTC.
- Test time T is 1, 3 or 6 hours before the event's last close, fixed per series (hours before close):

  - KXBERNIEMENTION: 1
  - KXFOXNEWSMENTION: 1
  - KXHEARINGMENTION: 6
  - KXMAMDANIMENTION: 3
  - KXMENTION: 3
  - KXMLBMENTION: 6
  - KXNFLMENTION: 6
  - KXPOLITICSMENTION: 3
  - KXSECPRESSMENTION: 6
  - KXTRUMPMENTION: 3
  - KXTRUMPMENTIONB: 6
  - KXVANCEMENTION: 3
  - KXWCMENTION: 6

## Settings in the Configuration cell (Cell 02)

```python
BASE_URL = "https://external-api.kalshi.com/trade-api/v2"
OUT_DIR = Path("audit_out")
CACHE_DIR = OUT_DIR / "raw_cache"
SERIES_FED = "KXFED"
EVENTS = [
RELEASE_ET = {"FOMC": (14, 0), "CPI": (8, 30)}   # statement / data release time, Eastern
RECOMMEND_SHARE = 0.80           # my judgment, not from a paper: share of bins that must contain a trade
MIN_STRIKES = 3                  # my judgment: strikes trading in a 5-min bin to refresh an implied rate
CLOSE_PAD_DAYS = 3               # market-discovery window after the release date
```

## Notebook cells that use the Kalshi API paths or another web source

Notebook: kalshi_event_window_audit.ipynb (outputs removed). Run the cells in the order given in RUN_ORDER.csv. Cells marked 'probe or side check' tested whether a source was usable and are not part of the pipeline behind the paper's results. The raw trade cache is written as one JSON file per market, named <ticker>_<start timestamp>_<end timestamp>.json, with keys 'source' and 'rows'; each row has count_fp, created_time, taker_side, yes_price_dollars and trade_id.

| Cell | Title (first comment line) | Kind | API paths in the cell | Other URLs | Parameter names |
| --- | --- | --- | --- | --- | --- |
| 03 | API client (public GET requests with retry and cursor pagination) | pipeline | - | - | cursor, max_ts, status, timeout |
| 03p | (v2: retries for up to about 30 minutes, for overnight runs) - make the API client survive dropped connections | pipeline | - | - | timeout |
| 05 | Fetch functions | pipeline | /historical/markets; /historical/trades; /markets; /markets/trades | - | limit, min_ts, max_ts, series_ticker, event_ticker, status, ticker |
| 07 | Find the fed funds series (RUN) | pipeline | /series; /series/{tk} | - | ticker, tickers |
| 09 | Probe the raw trade format (RUN). This is the most important check. | probe or side check | /historical/trades; /markets/trades | - | limit, cursor, min_ts, max_ts, ticker |
| 15 | Completeness check: do the downloaded trades add up to each market's own reported volume? (RUN) | pipeline | /historical/trades; /markets/trades | - | limit, min_ts, max_ts, ticker |
| 16 | Hourly density across ALL meetings (RUN). Decides whether an hourly grid is feasible. | pipeline | /historical/markets; /markets | - | limit, series_ticker, event_ticker, ticker |
| 17 | Discover Fed press-conference "mention" markets (RUN). Probe only: no density numbers yet. | probe or side check | /historical/markets; /markets | - | limit, series_ticker, event_ticker, status, ticker |
| 22 | Download all 15 official transcripts and test whether Kalshi's YES/NO can be reproduced for every contract (RU | pipeline | - | https://www.federalreserve.gov/mediacenter/files/FOMCpresconf{ymd}.pdf | event_ticker, ticker, User-Agent, timeout, project |
| 27 | Read the fee fields of the mention-market series (RUN). Checks the fee multiplier and whether resting (maker)  | pipeline | /series/KXFEDMENTION | - | - |
| 29 | (revised again) - Mention-market census: how many series, events and contracts exist beyond FOMC? (RUN). No pr | pipeline | /series | - | event_ticker, ticker |
| 35 | Salience data-access probe (RUN). Tests whether two FREE sources can be queried for words in the development s | probe or side check | - | https://api.gdeltproject.org/api/v2/doc/doc; https://en.wikipedia.org/w/api.php; https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/ | status, User-Agent, timeout, access |
| 35a | GDELT re-probe with slower pacing and a 5-character rule (RUN). Cell 35's GDELT figures were mostly HTTP 429 ( | probe or side check | - | https://api.gdeltproject.org/api/v2/doc/doc | timeout, access |
| 38 | Build the Wikipedia mapping hand-check sheet (RUN). Samples development words, resolves each to a Wikipedia ar | pipeline | - | https://en.wikipedia.org/api/rest_v1/page/summary/; https://en.wikipedia.org/w/api.php; https://en.wikipedia.org/wiki/ | status, User-Agent, timeout, access |
| 40 | Build the Wikipedia attention data for ALL frozen words (RUN; RESUMABLE). Downloads page titles and daily page | pipeline | - | https://en.wikipedia.org/w/api.php; https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/ | status, User-Agent, timeout, access |
| 40a | Compute the salience index from the cached Wikipedia data (RUN; offline and quick). NO PRICES, NO OUTCOMES. | pipeline | - | - | status, ticker |
| 48 | DATA GATE for a possible new study: Kalshi's maker and volume incentive programs and schedules (RUN; public en | probe or side check | - | https://external-api.kalshi.com/trade-api/v2 | limit, cursor, status, timeout |
| 50 | (v2) - DATA GATE 3 (public API; reads NO outcomes; saves series_gate3.csv). Did programs start AFTER a series' | probe or side check | /historical/cutoff; /historical/markets; /markets | https://external-api.kalshi.com/trade-api/v2 | limit, cursor, series_ticker, ticker, timeout |
| (no header) | - | pipeline | /markets; /markets/orderbooks | https://external-api.kalshi.com/trade-api/v2 | limit, cursor, series_ticker, event_ticker, status, ticker, tickers, User-Agent, timeout |
| 52 | DATA GATE 4 (public API; reads NO outcomes; saves candle_gate.csv). Kalshi's candlestick endpoints return, per | probe or side check | /historical/markets/{tk}/candlesticks | https://external-api.kalshi.com/trade-api/v2 | start_ts, end_ts, period_interval, ticker, timeout |
| 53 | GROUND-TRUTH CHECK of Kalshi's minute candles against YOUR OWN live quote log (public API + your quote_log fol | probe or side check | /series/{ser}/events/{ev}/candlesticks | https://external-api.kalshi.com/trade-api/v2 | start_ts, end_ts, period_interval, ticker, timeout |
| 58 | SIDE CHECK (not part of either plan): how many MENTION events are open RIGHT NOW, inside and outside the 13 se | probe or side check | /events; /markets | https://external-api.kalshi.com/trade-api/v2 | limit, cursor, series_ticker, event_ticker, status, ticker, timeout |
| 61b | EXPLORATORY: does the salience measure move prices or outcomes at all? A validity ("first stage") check of the | pipeline | - | - | - |
| 102a | Find the hand-check ratings for the word-to-Wikipedia mapping (read-only; scans file names, columns and small  | pipeline | - | - | - |
| 103a | Score the 60-word hand check of the word-to-Wikipedia mapping (read-only; reads wiki_mapping_check.csv and sal | pipeline | - | - | status, project |

## Checks after re-collecting
- The number of events and contracts above should match; the freeze lists are the reference.
- Cell 60a recomputes the registered H2 and P1B tests and must print REPRODUCTION OK.
- Cell 108a validates the rebuilt last price against the stored price (99.9 percent matched in the original run).
