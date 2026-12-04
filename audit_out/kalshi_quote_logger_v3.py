#!/usr/bin/env python3
"""
Quote logger v3 for the prospective test (pre-analysis plan, Zenodo doi:10.5281/zenodo.24443393).

What it does
  1. Every DISCOVER_EVERY seconds it lists Kalshi series whose ticker contains MENTION, then each series' open events with their markets, and writes
     the first time it sees each market, together with the market's scheduled-time fields at that moment (open_time, close_time, expected_expiration_time,
     latest_expiration_time), to events_registry.jsonl. These fields are recorded for description only; the plan anchors the test time on public schedules.
  2. Every INTERVAL seconds it requests the order books of all open eligible markets in batches and appends the RAW JSON responses, with a UTC timestamp,
     to one gzip file per UTC day (quotes_YYYY-MM-DD.jsonl.gz). Raw responses are kept so that nothing depends on a parsing guess made here.
  3. When the UTC day changes it writes the SHA-256 of the closed day's file to hashes.csv. Commit hashes.csv to a public repository at least weekly.

It only reads Kalshi's public API (no key). It never crashes on a failed request: it backs off and logs to logger.log.
The data it writes are Kalshi API data: keep them local; do not publish them without Kalshi's written authorization.

Use
  python kalshi_quote_logger_v3.py --dry-run 5        # 5 minutes, at most 10 markets; prints what it saw (do this first)
  python kalshi_quote_logger_v3.py --out quote_log_v3 # runs until Ctrl+C
Status: written and tested against a simulated API only. Run the dry run on the live API and read its output before relying on it.
"""
import argparse, gzip, hashlib, json, random, sys, time
from datetime import datetime, timezone
from pathlib import Path
import requests

BASE = "https://api.elections.kalshi.com/trade-api/v2"
HEADERS = {"User-Agent": "academic-research (cabreraf@wharton.upenn.edu)"}
FIELDS = ("open_time", "close_time", "expected_expiration_time", "latest_expiration_time", "status", "title", "yes_sub_title")
now = lambda: datetime.now(timezone.utc)
iso = lambda t: t.strftime("%Y-%m-%dT%H:%M:%S.%fZ")

class Client:
    def __init__(self, base=BASE): self.base = base; self.s = requests.Session(); self.s.headers.update(HEADERS)
    def get(self, path, params=None, tries=6):
        for k in range(tries):
            try:
                r = self.s.get(self.base + path, params=params, timeout=30)
                if r.status_code == 200: return r.json()
                if r.status_code in (400, 404): return {"_status": r.status_code}
            except Exception: pass
            time.sleep(min(60, 2 ** k) + random.random())
        return None

def log(out, msg):
    with open(out / "logger.log", "a", encoding="utf-8") as f: f.write(f"{iso(now())} {msg}\n")

def list_series(cl, out):
    found, cur = [], None
    for _ in range(20):
        p = {"limit": 1000}
        if cur: p["cursor"] = cur
        j = cl.get("/series", p)
        if not j or "_status" in j: log(out, f"series listing failed: {j}"); break
        found += [s.get("ticker") for s in j.get("series", []) if s.get("ticker") and "MENTION" in s["ticker"].upper()]
        cur = j.get("cursor")
        if not cur: break
    return sorted(set(found))

def open_markets(cl, series, out):
    res, cur = [], None
    for _ in range(20):
        p = {"series_ticker": series, "status": "open", "with_nested_markets": "true", "limit": 200}
        if cur: p["cursor"] = cur
        j = cl.get("/events", p)
        if not j or "_status" in j: log(out, f"events listing failed for {series}: {j}"); break
        for e in j.get("events", []):
            for m in (e.get("markets") or []): res.append((e.get("event_ticker"), series, m))
        cur = j.get("cursor")
        if not cur: break
    return res

def day_path(out, t): return out / f"quotes_{t.strftime('%Y-%m-%d')}.jsonl.gz"

def seal(out, day):
    p = out / f"quotes_{day}.jsonl.gz"
    if not p.exists(): return
    h = hashlib.sha256(p.read_bytes()).hexdigest(); new = not (out / "hashes.csv").exists()
    with open(out / "hashes.csv", "a", encoding="utf-8") as f:
        if new: f.write("date,file,sha256,bytes\n")
        f.write(f"{day},{p.name},{h},{p.stat().st_size}\n")
    log(out, f"sealed {p.name} {h}")

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default="quote_log_v3"); ap.add_argument("--interval", type=int, default=60); ap.add_argument("--batch", type=int, default=40)
    ap.add_argument("--discover-every", type=int, default=600); ap.add_argument("--dry-run", type=float, default=0, help="minutes; limits to 10 markets and prints a summary"); ap.add_argument("--base", default=BASE); a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True); cl = Client(a.base); seen, markets, last_disc, cur_day = set(), {}, 0.0, now().strftime("%Y-%m-%d"); t_end = time.time() + a.dry_run * 60 if a.dry_run else None; n_snap = n_lines = 0; sample_keys = None
    log(out, f"start; interval {a.interval}s; dry_run {a.dry_run}")
    try:
        while True:
            t0 = time.time()
            if t0 - last_disc >= a.discover_every or not markets:
                last_disc = t0; ser = list_series(cl, out); markets = {}
                for s in ser:
                    for ev, se, m in open_markets(cl, s, out):
                        tk = m.get("ticker")
                        if not tk: continue
                        markets[tk] = ev
                        if tk not in seen:
                            seen.add(tk)
                            with open(out / "events_registry.jsonl", "a", encoding="utf-8") as f: f.write(json.dumps({"first_seen_utc": iso(now()), "event_ticker": ev, "series": se, "ticker": tk, **{k: m.get(k) for k in FIELDS}}) + "\n")
                    if a.dry_run and len(markets) >= 10: break
                if a.dry_run: markets = dict(list(markets.items())[:10])
                log(out, f"discovered {len(ser)} series, {len(markets)} open markets")
            tks = list(markets); today = now().strftime("%Y-%m-%d")
            if today != cur_day: seal(out, cur_day); cur_day = today
            for i in range(0, len(tks), a.batch):
                b = tks[i:i + a.batch]; j = cl.get("/markets/orderbooks", {"tickers": ",".join(b)})
                if not j or "_status" in j: j = {"fallback": {tk: cl.get(f"/markets/{tk}/orderbook") for tk in b}}
                with gzip.open(day_path(out, now()), "at", encoding="utf-8") as f: f.write(json.dumps({"t": iso(now()), "tickers": b, "raw": j}) + "\n")
                n_lines += 1; sample_keys = sample_keys or (list(j.keys()) if isinstance(j, dict) else type(j).__name__)
            n_snap += 1
            if t_end and time.time() >= t_end: break
            time.sleep(max(0.0, a.interval - (time.time() - t0)))
    except KeyboardInterrupt: pass
    seal(out, cur_day)
    print(f"\nSnapshots: {n_snap}; lines written: {n_lines}; open markets tracked: {len(markets)}; markets registered: {len(seen)}; top-level keys of a response: {sample_keys}")
    print(f"Files in {out}: " + ", ".join(sorted(p.name for p in out.iterdir())))
    if a.dry_run: print("Dry run done. Open one quotes file with gzip and read a line to confirm the order-book fields look right before starting the real run.")

if __name__ == "__main__": main()
