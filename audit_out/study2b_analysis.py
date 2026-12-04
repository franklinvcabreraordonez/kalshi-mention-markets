# CELL 57 - STUDY 2B CONFIRMATORY RUN (RUN ONCE). Reads the outcomes of the development contracts for the first time and runs the registered primary test P1B and the registered breakdowns, then saves everything.
# SAFEGUARDS: (1) STUDY2B_TOKEN must be the exact phrase below; (2) PLAN_DOI must be the DOI of the filed Study 2B plan; (3) CODE_DEPOSITED must be True or False (recorded in the result file); (4) REG_DEV_PRICES_SHA must be the
# SHA-256 of development_prices.csv that you stored outside the computer, and the file must still match it; (5) the Study 1 frozen sample files must still match their registered hashes; (6) a result file is written when the run
# finishes and the cell refuses to run again while it exists (a rerun after seeing results is a deviation and must be reported as one).
# Needs: list_all (Cell 17), the files saved by Cells 39, 48 (optional, for the incentive split) and 56.
import json, hashlib, sys
STUDY2B_TOKEN = ""            # to proceed, set to exactly:  RUN STUDY 2B ONCE
PLAN_DOI = ""                 # the DOI of the filed Study 2B plan, for example 10.5281/zenodo.1234567
CODE_DEPOSITED = None         # True if this code was deposited before this run, False if not (the result file records it)
REG_DEV_PRICES_SHA = ""       # the SHA-256 that Cell 56 printed and you stored outside the computer
EXPECTED_2B = "RUN STUDY 2B ONCE"
REG_EVENTS_SHA = "78ecfc8cdaf6ca808ba3104d44136bee45b1c7d0a9eb1f14e58e70a3ca0afa6c"
REG_CONTRACTS_SHA = "c254a78b9ef45479e8c849fbf05b8dd9f81c6776fc73580010e2a792d8367531"
SEED_2B, B_2B, MIN_EVENTS_P = 20261205, 9999, 20
OUT57 = OUT_DIR if "OUT_DIR" in globals() else Path("audit_out"); RES2B = OUT57 / "study2b_results.json"
sha57 = lambda p: hashlib.sha256((OUT57 / p).read_bytes()).hexdigest()

def _refuse():
    if STUDY2B_TOKEN != EXPECTED_2B: return "set STUDY2B_TOKEN to the exact phrase at the top of this cell to confirm that you want to run the registered Study 2B test now."
    if not PLAN_DOI.strip(): return "set PLAN_DOI to the DOI of the filed Study 2B plan; the plan must be filed before any outcome is read."
    if CODE_DEPOSITED is None: return "set CODE_DEPOSITED = True (this code was deposited before the run) or False (it was not; the result file will say so)."
    if not REG_DEV_PRICES_SHA.strip(): return "set REG_DEV_PRICES_SHA to the SHA-256 of development_prices.csv that Cell 56 printed and you stored outside the computer."
    if RES2B.exists(): return f"{RES2B.name} already exists, so the Study 2B run has been done. A rerun after seeing results is a deviation from the registered plan."
    if "list_all" not in globals(): return "list_all (Cell 17) is not defined; rerun that cell first."
    if not (OUT57 / "development_prices.csv").exists(): return "development_prices.csv does not exist; finish the download (Cell 43, development) and run Cell 56 first."
    if sha57("development_prices.csv") != REG_DEV_PRICES_SHA.strip().lower(): return "development_prices.csv no longer matches the SHA-256 you registered, so it has changed since you stored the hash."
    if sha57("sample_freeze_events.csv") != REG_EVENTS_SHA or sha57("sample_freeze_contracts.csv") != REG_CONTRACTS_SHA: return "the Study 1 frozen sample files do not match their registered SHA-256 hashes."
    return None

_why = _refuse()
if _why: print("NOT RUN: " + _why)
else:
    try:
        from scipy import stats as _st57; _t57 = lambda df: float(_st57.t.ppf(0.975, df))
    except Exception: _t57 = lambda df: 1.96
    def h2b(event, r, B=B_2B, seed=SEED_2B):          # identical to Study 1's tradability test: CR1 t by event, sign-flip wild cluster bootstrap imposing mean = 0
        event, r = np.asarray(event), np.asarray(r, float); ok = np.isfinite(r); event, r = event[ok], r[ok]
        codes, _ = pd.factorize(event); G = int(codes.max()) + 1; N = len(r); Sg = np.bincount(codes, weights=r); ng = np.bincount(codes).astype(float); c = G / (G - 1)
        mean = Sg.sum() / N; se = np.sqrt(c * np.sum((Sg - ng * mean) ** 2)) / N; t_obs = mean / se
        rng = np.random.default_rng(seed); Wm = rng.choice(np.array([-1.0, 1.0]), size=(G, B)); WS = Wm * Sg[:, None]; mb = WS.sum(axis=0) / N
        seb = np.sqrt(c * ((WS - ng[:, None] * mb) ** 2).sum(axis=0)) / N; tstar = mb / seb; p_one = (1 + np.sum(tstar >= t_obs)) / (B + 1); half = _t57(G - 1) * se
        return {"n": int(N), "clusters": int(G), "mean": float(mean), "se": float(se), "t": float(t_obs), "ci_lo": float(mean - half), "ci_hi": float(mean + half), "p_one_sided": float(p_one)}
    dev = pd.read_csv(OUT57 / "development_prices.csv"); dev["T"] = pd.to_datetime(dev["T_utc"], utc=True, format="ISO8601", errors="coerce")
    pieces = []
    for ser in sorted(dev["series"].unique()):
        dd = pd.DataFrame(list_all(ser)); pieces.append(dd.loc[dd["ticker"].isin(set(dev["ticker"])), ["ticker", "result"]])
    out = pd.concat(pieces).drop_duplicates("ticker"); d = dev.merge(out, on="ticker", how="left"); n_noresult = int((~d["result"].isin(["yes", "no"])).sum())
    d["y"] = np.where(d["result"] == "yes", 1.0, np.where(d["result"] == "no", 0.0, np.nan))
    d["priced"] = d["p"].notna(); d["in_band"] = d["p"].between(0.10, 0.90); d["bid_side"] = d["in_band"] & (d["side"] == "no")
    a = d[d["bid_side"] & d["y"].notna()].copy(); a["fee"] = 0.07 * a["p"] * (1 - a["p"]); a["gross"] = a["p"] - a["y"]; a["R"] = a["gross"] - a["fee"]
    a["incentivized"] = np.nan
    if (OUT57 / "incentive_programs_all.csv").exists():
        pr = pd.read_csv(OUT57 / "incentive_programs_all.csv", low_memory=False); pr["start"] = pd.to_datetime(pr["start_date"], utc=True, errors="coerce", format="ISO8601"); pr["end"] = pd.to_datetime(pr["end_date"], utc=True, errors="coerce", format="ISO8601")
        m = a[["ticker", "T"]].merge(pr[["market_ticker", "start", "end"]], left_on="ticker", right_on="market_ticker", how="left"); m["active"] = (m["start"] <= m["T"]) & (m["T"] < m["end"])
        act = m.groupby("ticker")["active"].any(); a["incentivized"] = a["ticker"].map(act).fillna(False).astype(bool)
    R = {"plan_doi": PLAN_DOI.strip(), "code_deposited": CODE_DEPOSITED, "dev_prices_sha256": REG_DEV_PRICES_SHA.strip().lower(), "registered_hashes_verified": True, "seed": SEED_2B, "run_at_utc": str(pd.Timestamp.now(tz="UTC")),
         "python": sys.version.split()[0], "pandas": pd.__version__, "numpy": np.__version__,
         "counts": {"development_contracts": int(len(d)), "priced": int(d["priced"].sum()), "in_band": int(d["in_band"].sum()), "bid_side_in_band": int(d["bid_side"].sum()), "without_result": n_noresult,
                    "analyzed": int(len(a)), "events": int(a["event"].nunique()), "series": int(a["series"].nunique())}}
    r1 = h2b(a["event"], a["R"]); R["P1B"] = r1; verdict = "SUPPORTED" if (r1["mean"] > 0 and r1["p_one_sided"] < 0.05) else "NOT SUPPORTED"
    R["gross_mean"], R["fee_mean"] = float(a["gross"].mean()), float(a["fee"].mean())
    rows = []
    def add(label, sub):
        if sub["event"].nunique() < 2: rows.append({"group": label, "contracts": len(sub), "events": int(sub["event"].nunique()), "mean_cents": np.nan, "ci_lo": np.nan, "ci_hi": np.nan, "p_one_sided": np.nan, "note": "not estimable"}); return
        r = h2b(sub["event"], sub["R"]); small = r["clusters"] < MIN_EVENTS_P
        rows.append({"group": label, "contracts": r["n"], "events": r["clusters"], "mean_cents": 100 * r["mean"], "ci_lo": 100 * r["ci_lo"], "ci_hi": 100 * r["ci_hi"], "p_one_sided": np.nan if small else r["p_one_sided"], "note": f"fewer than {MIN_EVENTS_P} events: no p-value" if small else ""})
    for s, g in a.groupby("series"):
        if len(g) >= 30: add(f"series: {s}", g)
    for dl, g in a.groupby("delta_h"): add(f"horizon {dl} h", g)
    if a["incentivized"].notna().any():
        add("with an incentive program at the test time", a[a["incentivized"] == True]); add("without a program", a[a["incentivized"] == False])
    B_ = pd.DataFrame(rows); B_.to_csv(OUT57 / "study2b_breakdowns.csv", index=False); R["breakdowns"] = json.loads(B_.to_json(orient="records"))
    miss = d.groupby("series").agg(contracts=("ticker", "size"), priced=("priced", "sum"), in_band=("in_band", "sum"), bid_side=("bid_side", "sum")); miss["analyzed"] = a.groupby("series").size().reindex(miss.index).fillna(0).astype(int); miss.to_csv(OUT57 / "study2b_funnel_by_series.csv")
    a.drop(columns=["result"]).to_csv(OUT57 / "study2b_analysis_table.csv", index=False)
    json.dump(R, open(RES2B, "w"), indent=1, default=lambda o: None if o is None else (float(o) if hasattr(o, "__float__") else str(o)))
    (OUT57 / "STUDY2B_RUN_DONE.txt").write_text(f"Study 2B run completed {R['run_at_utc']}; plan DOI {R['plan_doi']}; code_deposited={CODE_DEPOSITED}\n")
    c = R["counts"]
    print(f"STUDY 2B RUN COMPLETE ({R['run_at_utc'][:19]} UTC) | plan DOI {R['plan_doi']} | code deposited before the run: {CODE_DEPOSITED}")
    print(f"sample: {c['development_contracts']} development contracts -> priced {c['priced']} -> inside 0.10-0.90 {c['in_band']} -> last order a taker buying NO {c['bid_side_in_band']} -> analyzed (with a result) {c['analyzed']} in {c['events']} events and {c['series']} series")
    print(f"\nP1B (primary): mean net return of selling YES = {100 * r1['mean']:+.2f} cents per contract | SE {100 * r1['se']:.2f} | t = {r1['t']:.2f} | 95% CI [{100 * r1['ci_lo']:+.2f}, {100 * r1['ci_hi']:+.2f}] | one-sided p = {r1['p_one_sided']:.4f}")
    print(f"      registered rule (mean > 0 and p < 0.05): P1B {verdict}. Gross {100 * R['gross_mean']:+.2f} cents, mean fee {100 * R['fee_mean']:.2f} cents.")
    print("\nBreakdowns (cents per contract; no p-value where fewer than 20 events):"); display(B_.round(3))
    print("\nFunnel by series:"); display(miss)
    print(f"\nSaved: {RES2B.name}, study2b_breakdowns.csv, study2b_funnel_by_series.csv, study2b_analysis_table.csv. Further reruns are refused.")
