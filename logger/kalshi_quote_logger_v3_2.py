#!/usr/bin/env python3
"""
Quote logger v3.2 for the prospective test (pre-analysis plan, Zenodo doi:10.5281/zenodo.24443393). Supersedes v3.1 (v3.2 samples series at random under the event cap, adds --always for series that bypass the cap, and waits the full discovery interval when it finds no markets).

What it does
  1. Every --discover-every seconds it lists Kalshi series whose ticker contains MENTION, then each series' open events with their markets. The first time it sees a
     market it writes the market's scheduled-time fields (open_time, close_time, expected_expiration_time, latest_expiration_time) to events_registry.jsonl
     (description only: the plan anchors the test time on public schedules). Only events whose earliest market opened on or after --after are logged, and at most
     --max-events events are ever logged (the plan closes at 450 eligible events; the default leaves a margin).
  2. Every --interval seconds it fetches the order books of the logged open markets and appends ONE COMPACT RECORD per market to one gzip file per UTC day
     (quotes_YYYY-MM-DD.jsonl.gz): {"t": time, "k": ticker, "y": [[price, size], ...top 5 YES bids, best first], "n": [[price, size], ...top 5 NO bids, best first]}.
     The best YES ask is 1 minus the best NO bid. If an order book has an unrecognized layout, its raw response is stored instead ("raw") so nothing is lost.
  3. At each UTC day change it writes the SHA-256 of the closed day's file to hashes.csv. Commit hashes.csv to a public repository at least weekly.

It reads only Kalshi's public API (no key). It never crashes on a failed request: it backs off and logs, including the API's error text, to logger.log.
The files it writes are Kalshi API data: keep them local; do not publish them without Kalshi's written authorization.

Use
  py kalshi_quote_logger_v3_2.py --dry-run 5 --out quote_log_dryrun   # 5 minutes, at most 10 markets; prints a summary (do this first)
  .\run_logger.ps1                                                     # capture week: all open events, capped, study series always included
  .\run_logger.ps1 -After 2026-12-03T00:00:00Z -Out quote_log_sample -MaxEvents 600   # sample window, after the capture test passes
Status: tested against a simulated API; v3 and v3.1 were dry-run on the live API. Read the dry-run summary of v3.2 before relying on it.
"""
import argparse, gzip, hashlib, json, random, time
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
                if r.status_code in (400, 404, 422): return {"_status": r.status_code, "_body": r.text[:300]}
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
            ms = e.get("markets") or []
            if ms: res.append((e.get("event_ticker"), series, ms))
        cur = j.get("cursor")
        if not cur: break
    return res

def book_of(x):
    ob = x.get("orderbook_fp") or x.get("orderbook") or x
    yes = ob.get("yes_dollars") if ob.get("yes_dollars") is not None else ob.get("yes"); no = ob.get("no_dollars") if ob.get("no_dollars") is not None else ob.get("no")
    if yes is None and no is None: raise ValueError("unrecognized order-book layout")
    return yes, no

def compact(yes, no, depth=5):
    def top(lv):
        pts = sorted(((float(p), float(s)) for p, s in lv), key=lambda z: -z[0])[:depth]
        return [[round(p, 4), s] for p, s in pts]
    return top(yes or []), top(no or [])

def fetch_books(cl, tks, state, out):
    """Returns {ticker: raw book response}. Tries a batch request (repeated parameter, then comma-separated); falls back to one request per market."""
    got = {}
    if state["batch"] != "off":
        for mode in ([state["batch"]] if state["batch"] in ("repeat", "comma") else ["repeat", "comma"]):
            j = cl.get("/markets/orderbooks", {"tickers": tks if mode == "repeat" else ",".join(tks)})
            if j and "_status" not in j:
                items = j.get("orderbooks") if isinstance(j, dict) else None
                if isinstance(items, list):
                    for it in items:
                        if isinstance(it, dict) and it.get("ticker"): got[it["ticker"]] = it
                elif isinstance(j, dict) and all(isinstance(v, dict) for v in j.values()): got = {k: v for k, v in j.items()}
                if got:
                    if state["batch"] != mode: state["batch"] = mode; log(out, f"batch order books work with mode '{mode}'")
                    return got
            else: log(out, f"batch order books failed with mode '{mode}': {j}")
        state["fails"] += 1
        if state["fails"] >= 3: state["batch"] = "off"; log(out, "batch order books disabled; using one request per market")
    for tk in tks:
        j = cl.get(f"/markets/{tk}/orderbook")
        if j and "_status" not in j: got[tk] = j
        else: log(out, f"order book failed for {tk}: {j}")
        time.sleep(0.05)
    return got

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
    ap.add_argument("--discover-every", type=int, default=600); ap.add_argument("--after", default="", help="log only events whose earliest market opened on or after this UTC time, e.g. 2026-12-01T00:00:00Z")
    ap.add_argument("--max-events", type=int, default=600); ap.add_argument("--always", default="", help="comma-separated series prefixes that bypass --max-events"); ap.add_argument("--dry-run", type=float, default=0, help="minutes; limits to 10 markets and prints a summary"); ap.add_argument("--base", default=BASE); a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True); cl = Client(a.base); seen, events, markets = set(), set(), {}; always = tuple(x.strip() for x in a.always.split(",") if x.strip()); state = {"batch": "auto", "fails": 0}
    last_disc, cur_day = 0.0, now().strftime("%Y-%m-%d"); t_end = time.time() + a.dry_run * 60 if a.dry_run else None; n_snap = n_rec = n_raw = 0; sample = None; bytes_sample = []
    log(out, f"start; interval {a.interval}s; after '{a.after}'; max_events {a.max_events}; dry_run {a.dry_run}")
    try:
        while True:
            t0 = time.time()
            if t0 - last_disc >= a.discover_every:
                last_disc = t0; ser = list_series(cl, out); random.Random(20261122).shuffle(ser); markets = {}
                for s in ser:
                    for ev, se, ms in open_markets(cl, s, out):
                        opens = [m.get("open_time") for m in ms if m.get("open_time")]
                        if a.after and opens and min(opens) < a.after: continue
                        if ev not in events and len(events) >= a.max_events and not se.startswith(always): continue
                        events.add(ev)
                        for m in ms:
                            tk = m.get("ticker")
                            if not tk: continue
                            markets[tk] = ev
                            if tk not in seen:
                                seen.add(tk)
                                with open(out / "events_registry.jsonl", "a", encoding="utf-8") as f: f.write(json.dumps({"first_seen_utc": iso(now()), "event_ticker": ev, "series": se, "ticker": tk, **{k: m.get(k) for k in FIELDS}}) + "\n")
                    if a.dry_run and len(markets) >= 10: break
                if a.dry_run: markets = dict(list(markets.items())[:10])
                log(out, f"discovered {len(ser)} series, {len(events)} events, {len(markets)} open markets logged")
            tks = list(markets); today = now().strftime("%Y-%m-%d")
            if today != cur_day: seal(out, cur_day); cur_day = today
            lines = []
            for i in range(0, len(tks), a.batch):
                got = fetch_books(cl, tks[i:i + a.batch], state, out); ts = iso(now())
                for tk, raw in got.items():
                    try: y, n = book_of(raw); yb, nb = compact(y, n); rec = {"t": ts, "k": tk, "y": yb, "n": nb}
                    except Exception: rec = {"t": ts, "k": tk, "raw": raw}; n_raw += 1
                    lines.append(json.dumps(rec)); n_rec += 1; sample = sample or rec
            if lines:
                with gzip.open(out / f"quotes_{today}.jsonl.gz", "at", encoding="utf-8") as f: f.write("\n".join(lines) + "\n")
                bytes_sample.append(sum(len(x) for x in lines) / len(lines))
            n_snap += 1
            if t_end and time.time() >= t_end: break
            time.sleep(max(0.0, a.interval - (time.time() - t0)))
    except KeyboardInterrupt: pass
    seal(out, cur_day); avg = sum(bytes_sample) / len(bytes_sample) if bytes_sample else 0
    print(f"\nSnapshots: {n_snap}; market records written: {n_rec} (unrecognized layout, stored raw: {n_raw}); open markets logged: {len(markets)}; events: {len(events)}; batch mode: {state['batch']}")
    print(f"First record: {json.dumps(sample)[:300] if sample else None}")
    print(f"Average record size: {avg:.0f} bytes uncompressed; for 1,000 markets at {a.interval}s that is about {avg * 1000 * 86400 / a.interval / 1e6:.0f} MB per day before compression.")
    print(f"Files in {out}: " + ", ".join(sorted(p.name for p in out.iterdir())) + f". Read {out / 'logger.log'} for the reason of any failed request.")

if __name__ == "__main__": main()
