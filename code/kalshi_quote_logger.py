#!/usr/bin/env python3
"""
kalshi_quote_logger.py - records top-of-book quotes (and, optionally, the top of the order book) for Kalshi MENTION markets, using Kalshi's PUBLIC market-data endpoints.

WHY: Kalshi's history has trades but no quotes. Quotes are needed to measure spreads and the return a trader could actually get (selling YES at the bid), which trade prices cannot give.
BLIND BY DESIGN: it polls only OPEN markets and never stores the `result` field, so running it reveals no outcomes.
HOW: python kalshi_quote_logger.py            (runs until you press Ctrl+C)
     python kalshi_quote_logger.py --minutes 30   (a 30-minute pilot)
OUTPUT (folder quote_log/): quotes_YYYYMMDD.csv (one row per CHANGE or per heartbeat), markets_meta.csv (one row per market, once), cycles.csv (one row per request, for gap analysis),
     books_YYYYMMDD.csv (only with --book), schedule_changes.csv (every change of close time / occurrence time / expiration / status), sample_market.json (the fields of the first market seen, minus `result`), logger.log.
"""
import argparse, csv, json, sys, time
from datetime import datetime, timezone
from pathlib import Path
import requests

BASE_URL = "https://external-api.kalshi.com/trade-api/v2"
DEFAULT_SERIES = ["KXBERNIEMENTION", "KXFOXNEWSMENTION", "KXHEARINGMENTION", "KXMAMDANIMENTION", "KXMENTION", "KXMLBMENTION", "KXNFLMENTION", "KXPOLITICSMENTION",
                  "KXSECPRESSMENTION", "KXTRUMPMENTION", "KXTRUMPMENTIONB", "KXVANCEMENTION", "KXWCMENTION"]
QUOTE_FIELDS = ["ts_utc", "ticker", "event", "yes_bid", "yes_ask", "yes_bid_size", "yes_ask_size", "last", "volume", "status", "kind"]
META_FIELDS = ["first_seen_utc", "ticker", "event", "series", "word", "open_time", "close_time"]
CYCLE_FIELDS = ["ts_utc", "series", "http_status", "n_markets", "seconds", "note"]
BOOK_FIELDS = ["ts_utc", "ticker", "yes_bids_top5", "no_bids_top5", "kind"]
SCHED_FIELDS = ["close_time", "occurrence_datetime", "expected_expiration_time", "status"]
SCHED_ROW = ["ts_utc", "ticker", "field", "old", "new"]
EXPECTED = ["yes_bid_dollars", "yes_ask_dollars", "yes_bid_size_fp", "yes_ask_size_fp", "volume_fp", "status", "event_ticker", "close_time"]

class DailyCsv:
    """Appends rows to <prefix>_YYYYMMDD.csv, rotating at 00:00 UTC; writes the header once per file."""
    def __init__(self, folder, prefix, fields):
        self.folder, self.prefix, self.fields, self.day, self.fh, self.w = Path(folder), prefix, fields, None, None, None
    def write(self, ts, row):
        day = ts.strftime("%Y%m%d")
        if day != self.day:
            self.close(); self.day = day; path = self.folder / f"{self.prefix}_{day}.csv"; new = not path.exists()
            self.fh = open(path, "a", newline="", encoding="utf-8"); self.w = csv.DictWriter(self.fh, fieldnames=self.fields)
            if new: self.w.writeheader()
        self.w.writerow(row)
    def flush(self):
        if self.fh: self.fh.flush()
    def close(self):
        if self.fh: self.fh.close(); self.fh = None

def run(series=None, out="quote_log", poll=10.0, minutes=None, book=False, book_every=60.0, heartbeat=300.0, max_cycles=None,
        session=None, sleep=time.sleep, now=lambda: datetime.now(timezone.utc), verbose=True):
    series = series or DEFAULT_SERIES; out = Path(out); out.mkdir(parents=True, exist_ok=True)
    session = session or requests.Session(); session.headers.update({"User-Agent": "mention-market-quote-research/0.3"})
    qcsv, bcsv = DailyCsv(out, "quotes", QUOTE_FIELDS), DailyCsv(out, "books", BOOK_FIELDS)
    meta_path, cyc_path, log_path = out / "markets_meta.csv", out / "cycles.csv", out / "logger.log"
    seen = set()
    if meta_path.exists():
        with open(meta_path, newline="", encoding="utf-8") as f: seen = {r["ticker"] for r in csv.DictReader(f)}
    meta_new = not meta_path.exists(); meta_fh = open(meta_path, "a", newline="", encoding="utf-8"); meta_w = csv.DictWriter(meta_fh, fieldnames=META_FIELDS)
    if meta_new: meta_w.writeheader()
    cyc_new = not cyc_path.exists(); cyc_fh = open(cyc_path, "a", newline="", encoding="utf-8"); cyc_w = csv.DictWriter(cyc_fh, fieldnames=CYCLE_FIELDS)
    if cyc_new: cyc_w.writeheader()
    sch_path = out / "schedule_changes.csv"; sch_new = not sch_path.exists(); sch_fh = open(sch_path, "a", newline="", encoding="utf-8"); sch_w = csv.DictWriter(sch_fh, fieldnames=SCHED_ROW)
    if sch_new: sch_w.writeheader()
    sched_state = {}
    log_fh = open(log_path, "a", encoding="utf-8")
    def log(msg):
        line = f"[{now():%Y-%m-%d %H:%M:%S}Z] {msg}"; log_fh.write(line + "\n"); log_fh.flush()
        if verbose: print(line, flush=True)
    state, last_write, book_state, book_write, sample_done, book_on = {}, {}, {}, {}, (out / "sample_market.json").exists(), book
    open_tickers, backoff, t_start, n_cycle, last_book, prev_c0, book_err = [], 5.0, now(), 0, None, None, 0
    log(f"logger started: {len(series)} series, poll {poll}s, book={'on' if book else 'off'}, output {out.resolve()}")

    def get(path, params):
        """GET with 429 backoff; returns (status, json-or-None)."""
        nonlocal backoff
        for attempt in range(6):
            try:
                r = session.get(BASE_URL + path, params=params, timeout=30)
            except Exception as e:
                log(f"network error on {path}: {type(e).__name__}"); sleep(min(backoff, 60)); continue
            if r.status_code == 429:
                log(f"HTTP 429 on {path}: waiting {backoff:.0f}s"); sleep(backoff); backoff = min(backoff * 2, 120); continue
            backoff = 5.0
            try: return r.status_code, (r.json() if r.status_code == 200 else None)
            except ValueError: log(f"non-JSON reply on {path} (HTTP {r.status_code})"); return r.status_code, None
        return 0, None

    def fetch_open(ser):
        markets, cursor, status = [], None, 0
        while True:
            params = {"series_ticker": ser, "status": "open", "limit": 1000}
            if cursor: params["cursor"] = cursor
            status, js = get("/markets", params)
            if js is None: return status, markets, False
            markets += js.get("markets", []); cursor = js.get("cursor")
            if not cursor: return status, markets, True

    try:
        while True:
            c0 = now(); rows = 0; n_cycle += 1; n_mk = 0; errs = 0; open_tickers = []
            if prev_c0 is not None and (c0 - prev_c0).total_seconds() > max(3 * poll, 60):
                gap = (c0 - prev_c0).total_seconds(); log(f"GAP: {gap:.0f} s since the previous cycle began (computer asleep or network down); quotes in this window were NOT recorded")
                cyc_w.writerow({"ts_utc": c0.isoformat(timespec="milliseconds"), "series": "*GAP*", "http_status": "", "n_markets": "", "seconds": round(gap, 1), "note": "no data recorded in this window"})
            prev_c0 = c0
            for ser in series:
                t0 = now(); status, mk, ok = fetch_open(ser); ts = now(); n_mk += len(mk); errs += (not ok)
                cyc_w.writerow({"ts_utc": ts.isoformat(timespec="milliseconds"), "series": ser, "http_status": status, "n_markets": len(mk), "seconds": round((ts - t0).total_seconds(), 2),
                                "note": "" if ok else "FAILED"})
                for m in mk:
                    tk = m.get("ticker"); open_tickers.append(tk)
                    if not sample_done:
                        keep = {k: v for k, v in m.items() if k != "result"}; (out / "sample_market.json").write_text(json.dumps(keep, indent=1), encoding="utf-8"); sample_done = True
                        miss = [k for k in EXPECTED if k not in m]
                        if miss: log(f"WARNING: expected fields missing from the market object: {miss}. Send the file sample_market.json to your assistant.")
                    if tk not in seen:
                        cs = m.get("custom_strike"); word = cs.get("Word") if isinstance(cs, dict) else m.get("yes_sub_title")
                        meta_w.writerow({"first_seen_utc": ts.isoformat(timespec="seconds"), "ticker": tk, "event": m.get("event_ticker"), "series": ser, "word": word,
                                         "open_time": m.get("open_time"), "close_time": m.get("close_time")}); seen.add(tk)
                    cur = {f: m.get(f) for f in SCHED_FIELDS}; prev = sched_state.get(tk)
                    if prev is None:
                        for f in SCHED_FIELDS: sch_w.writerow({"ts_utc": ts.isoformat(timespec="milliseconds"), "ticker": tk, "field": f, "old": "(first seen)", "new": cur[f]})
                    elif prev != cur:
                        for f in SCHED_FIELDS:
                            if prev[f] != cur[f]: sch_w.writerow({"ts_utc": ts.isoformat(timespec="milliseconds"), "ticker": tk, "field": f, "old": prev[f], "new": cur[f]})
                    sched_state[tk] = cur
                    q = (m.get("yes_bid_dollars"), m.get("yes_ask_dollars"), m.get("yes_bid_size_fp"), m.get("yes_ask_size_fp"), m.get("last_price_dollars"))
                    kind = "change" if state.get(tk) != q else ("heartbeat" if (ts - last_write.get(tk, ts)).total_seconds() >= heartbeat else None)
                    if kind:
                        qcsv.write(ts, {"ts_utc": ts.isoformat(timespec="milliseconds"), "ticker": tk, "event": m.get("event_ticker"), "yes_bid": q[0], "yes_ask": q[1], "yes_bid_size": q[2],
                                        "yes_ask_size": q[3], "last": q[4], "volume": m.get("volume_fp"), "status": m.get("status"), "kind": kind})
                        state[tk], last_write[tk] = q, ts; rows += 1
            # optional order-book depth, once per book_every seconds, in batches of 100 tickers
            if book_on and open_tickers and (last_book is None or (c0 - last_book).total_seconds() >= book_every):
                last_book = c0
                for i in range(0, len(open_tickers), 100):
                    status, js = get("/markets/orderbooks", {"tickers": open_tickers[i:i + 100]})
                    if status in (401, 403):
                        log("order-book endpoint needs authentication: depth logging switched OFF (top-of-book logging continues)"); book_on = False; break
                    if js is None:
                        book_err += 1
                        if book_err <= 5 or book_err % 50 == 0: log(f"order-book request returned HTTP {status}: depth NOT recorded this time (occurrence {book_err})")
                        continue
                    ts = now()
                    for ob in js.get("orderbooks", []):
                        fp = ob.get("orderbook_fp", {}); yes = fp.get("yes_dollars", [])[-5:][::-1]; no = fp.get("no_dollars", [])[-5:][::-1]
                        key = (json.dumps(yes), json.dumps(no)); tk = ob.get("ticker")
                        kind = "change" if book_state.get(tk) != key else ("heartbeat" if (ts - book_write.get(tk, ts)).total_seconds() >= 600 else None)
                        if kind:
                            bcsv.write(ts, {"ts_utc": ts.isoformat(timespec="milliseconds"), "ticker": tk, "yes_bids_top5": key[0], "no_bids_top5": key[1], "kind": kind}); book_state[tk], book_write[tk] = key, ts
            for f in (qcsv, bcsv): f.flush()
            meta_fh.flush(); cyc_fh.flush(); sch_fh.flush()
            if verbose and (n_cycle <= 3 or n_cycle % 6 == 0 or errs):
                log(f"cycle {n_cycle}: {n_mk} open markets in {len(series)} series | {rows} quote rows written | {errs} failed requests")
            if max_cycles and n_cycle >= max_cycles: break
            if minutes and (now() - t_start).total_seconds() >= minutes * 60: break
            sleep(max(1.0, poll - (now() - c0).total_seconds()))
    except KeyboardInterrupt:
        log("stopped by the user (Ctrl+C)")
    finally:
        qcsv.close(); bcsv.close(); meta_fh.close(); cyc_fh.close(); sch_fh.close()
        log(f"logger finished after {n_cycle} cycles"); log_fh.close()
    return n_cycle

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Log Kalshi MENTION-market quotes (public endpoints; never stores outcomes).")
    ap.add_argument("--out", default="quote_log"); ap.add_argument("--poll", type=float, default=10.0, help="seconds between cycles (default 10)")
    ap.add_argument("--minutes", type=float, default=None, help="stop after this many minutes (default: run until Ctrl+C)")
    ap.add_argument("--book", action="store_true", help="also log the top 5 order-book levels (needs the /markets/orderbooks endpoint to be public)")
    ap.add_argument("--book-every", type=float, default=60.0); ap.add_argument("--heartbeat", type=float, default=300.0)
    ap.add_argument("--series", default=None, help="comma-separated series tickers (default: the 13 frozen series)")
    a = ap.parse_args()
    run(series=a.series.split(",") if a.series else None, out=a.out, poll=a.poll, minutes=a.minutes, book=a.book, book_every=a.book_every, heartbeat=a.heartbeat)
