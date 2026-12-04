# STUDY 1b - HELD-OUT TEST OF THE ORDER-SIZE / PREMIUM RELATION (RUN ONCE). Reads the SETTLEMENT RESULTS of the held-out development contracts for the first time and runs the registered tests H1b (primary) and H2b (secondary, only if H1b is supported).
# Plan: Zenodo (DOI to be typed into PLAN_DOI below). SAFEGUARDS: (1) STUDY1B_TOKEN must be the exact phrase below; (2) PLAN_DOI must be the DOI of the filed Study 1b plan; (3) CODE_DEPOSITED must be True or False (recorded in the result file);
# (4) the frozen sample files, the development price file and the development order-flow feature file must match their registered SHA-256 hashes; (5) a result file is written when the run finishes and the cell refuses to run again while it exists.
# Needs: list_all (Cell 17) in this session, and audit_out with the files named below. Reads outcomes ONLY through list_all (settlement results). Nothing in this cell changes Study 1 or Study 2B.
import json, hashlib, sys
STUDY1B_TOKEN = ""            # to proceed, set to exactly:  RUN STUDY 1B ONCE
PLAN_DOI = ""                 # the DOI of the filed Study 1b plan, for example 10.5281/zenodo.1234567
CODE_DEPOSITED = None         # True if this code was deposited before this run, False if not (the result file records it)
EXPECTED_1B = "RUN STUDY 1B ONCE"
REG_1B = {"sample_freeze_events.csv": "78ecfc8cdaf6ca808ba3104d44136bee45b1c7d0a9eb1f14e58e70a3ca0afa6c",
          "sample_freeze_contracts.csv": "c254a78b9ef45479e8c849fbf05b8dd9f81c6776fc73580010e2a792d8367531",
          "development_prices.csv": "05dc4744c641f40e17b7e7aaa2c2d6bfac12cbaf4256fa27bfa4933e5a06b563",
          "exploratory/dev_flow_features.csv": "efd0c204fdb5697a0461afeed250f899113aaa58f4ef7d544dec0a0ef635c510"}
MU_1B, SD_1B, CUT1, CUT2 = 3.3440, 0.9539, 20.95, 42.46        # registered constants: mean and SD of ln(mean earlier order size) in the Study 1 sample; tercile cut-offs in contracts
SEED_H1, SEED_H2, B_1B = 20261215, 20261216, 9999
OUT1B = OUT_DIR if "OUT_DIR" in globals() else Path("audit_out"); RES1B = OUT1B / "study1b_results.json"
sha1b = lambda rel: hashlib.sha256((OUT1B / rel).read_bytes()).hexdigest()

def _refuse():
    if STUDY1B_TOKEN != EXPECTED_1B: return "set STUDY1B_TOKEN to the exact phrase at the top of this cell to confirm that you want to run the registered Study 1b test now."
    if not PLAN_DOI.strip() or " " in PLAN_DOI.strip() or not PLAN_DOI.strip().startswith("10.5281/zenodo."): return "set PLAN_DOI to the DOI of the filed Study 1b plan, in the form 10.5281/zenodo.NNNNNNN (check the spelling against the Zenodo page)."
    if CODE_DEPOSITED is None: return "set CODE_DEPOSITED = True (this code was deposited before the run) or False (it was not; the result file will say so)."
    if RES1B.exists(): return f"{RES1B.name} already exists, so the Study 1b run has been done. A rerun after seeing results is a deviation from the registered plan."
    if "list_all" not in globals(): return "list_all (Cell 17) is not defined; run that cell first."
    for rel in REG_1B:
        if not (OUT1B / rel).exists(): return f"{rel} does not exist in {OUT1B}."
        if sha1b(rel) != REG_1B[rel]: return f"{rel} no longer matches its registered SHA-256, so it has changed since the hash was recorded."
    return None

_why = _refuse()
if _why: print("NOT RUN: " + _why)
else:
    try:
        from scipy import stats as _st1b; _tq1b = lambda df: float(_st1b.t.ppf(0.975, df))
    except Exception: _tq1b = lambda df: 1.96
    def _prep(cluster):
        codes, _ = pd.factorize(np.asarray(cluster)); order = np.argsort(codes, kind="stable"); cs = codes[order]
        return codes, order, np.r_[0, np.flatnonzero(np.diff(cs)) + 1], int(codes.max()) + 1
    def _fit_t(X, Y, starts, G, j):                      # X: N x k, Y: N x B (rows sorted by cluster); CR1 variance of coefficient j for every column of Y
        N, k = X.shape; A = np.linalg.inv(X.T @ X); beta = A @ (X.T @ Y); U = Y - X @ beta; c = G / (G - 1) * (N - 1) / (N - k)
        S = np.stack([np.add.reduceat(X[:, [l]] * U, starts, axis=0) for l in range(k)], axis=1)       # G x k x B cluster scores
        v = np.einsum("l,glb->gb", A[j, :], S); se = np.sqrt(c * (v ** 2).sum(axis=0)); return beta[j], se, beta[j] / se
    def wild_test(y, Xf, Xr, cluster, j, B, seed, direction):
        codes, order, starts, G = _prep(cluster); y = np.asarray(y, float)[order]; Xf = np.asarray(Xf, float)[order]; Xr = np.asarray(Xr, float)[order]; gi = codes[order]
        b_obs, se_obs, t_obs = _fit_t(Xf, y[:, None], starts, G, j); fit = Xr @ np.linalg.lstsq(Xr, y, rcond=None)[0]; res = y - fit
        W = np.random.default_rng(seed).choice(np.array([-1.0, 1.0]), size=(G, B)); tstar = np.empty(B)
        for s in range(0, B, 500): tstar[s:s + 500] = _fit_t(Xf, fit[:, None] + res[:, None] * W[:, s:s + 500][gi], starts, G, j)[2]
        cnt = np.sum(tstar <= t_obs[0]) if direction == "less" else np.sum(tstar >= t_obs[0]); h = _tq1b(G - 1)
        return {"n": int(len(y)), "clusters": int(G), "coef": float(b_obs[0]), "se": float(se_obs[0]), "t": float(t_obs[0]), "ci_lo": float(b_obs[0] - h * se_obs[0]), "ci_hi": float(b_obs[0] + h * se_obs[0]), "p_one_sided": float((1 + cnt) / (B + 1)), "bootstrap_draws": int(B), "seed": int(seed)}
    def cl_mean_1b(event, r):
        r = np.asarray(r, float); codes, _ = pd.factorize(np.asarray(event)); G = int(codes.max()) + 1; Sg = np.bincount(codes, weights=r); ng = np.bincount(codes).astype(float); N = len(r); m = Sg.sum() / N
        se = np.sqrt(G / (G - 1) * np.sum((Sg - ng * m) ** 2)) / N; h = _tq1b(G - 1); return {"n": int(N), "events": G, "mean": float(m), "ci_lo": float(m - h * se), "ci_hi": float(m + h * se)}
    ff = pd.read_csv(OUT1B / "exploratory" / "dev_flow_features.csv"); ff = ff[(ff["side"] == "yes") & ff["n_prior"].notna() & ff["p"].between(0.10, 0.90)].copy()
    planned = len(ff); pieces = []
    for ser in sorted(ff["series"].unique()):
        dd = pd.DataFrame(list_all(ser)); pieces.append(dd.loc[dd["ticker"].isin(set(ff["ticker"])), ["ticker", "result"]])
    out = pd.concat(pieces).drop_duplicates("ticker"); d = ff.merge(out, on="ticker", how="left"); n_noresult = int((~d["result"].isin(["yes", "no"])).sum())
    d = d[d["result"].isin(["yes", "no"])].copy(); d["y"] = (d["result"] == "yes").astype(float); d["premium_c"] = 100 * (d["p"] - d["y"])
    d["z"] = (np.log(d["mean_size"]) - MU_1B) / SD_1B; d["tercile"] = np.where(d["mean_size"] <= CUT1, "smallest", np.where(d["mean_size"] >= CUT2, "largest", "middle"))
    R = {"plan_doi": PLAN_DOI.strip(), "code_deposited": CODE_DEPOSITED, "registered_hashes_verified": True, "hashes": dict(REG_1B), "run_at_utc": str(pd.Timestamp.now(tz="UTC")), "python": sys.version.split()[0], "pandas": pd.__version__, "numpy": np.__version__,
         "constants": {"mu": MU_1B, "sd": SD_1B, "cut1": CUT1, "cut2": CUT2, "seed_h1": SEED_H1, "seed_h2": SEED_H2, "bootstrap_draws": B_1B},
         "counts": {"planned_heldout": int(planned), "without_result": n_noresult, "analyzed": int(len(d)), "events": int(d["event"].nunique()), "series": int(d["series"].nunique())}}
    one = np.ones(len(d)); Xf = np.column_stack([one, d["z"].to_numpy(), d["p"].to_numpy()]); Xr = np.column_stack([one, d["p"].to_numpy()])
    h1 = wild_test(d["premium_c"], Xf, Xr, d["event"], 1, B_1B, SEED_H1, "less"); h1["per_doubling_cents"] = h1["coef"] * np.log(2) / SD_1B; R["H1b"] = h1
    h1_ok = (h1["coef"] < 0) and (h1["p_one_sided"] < 0.05); R["H1b_supported"] = bool(h1_ok); h2 = None
    if h1_ok:
        t2 = d[d["tercile"].isin(["smallest", "largest"])]; s = (t2["tercile"] == "smallest").astype(float).to_numpy(); o2 = np.ones(len(t2))
        h2 = wild_test(t2["premium_c"], np.column_stack([o2, s]), o2[:, None], t2["event"], 1, B_1B, SEED_H2, "greater"); R["H2b"] = h2; R["H2b_supported"] = bool((h2["coef"] > 0) and (h2["p_one_sided"] < 0.05))
    else: R["H2b"] = None; R["H2b_supported"] = None
    terc = {k: cl_mean_1b(g["event"], g["premium_c"]) for k, g in d.groupby("tercile")}; R["tercile_means_cents"] = terc
    d[["ticker", "event", "series", "side", "p", "y", "premium_c", "z", "mean_size", "n_prior", "vol_prior", "tercile"]].to_csv(OUT1B / "study1b_analysis_table.csv", index=False)
    json.dump(R, open(RES1B, "w"), indent=1, default=lambda o: None if o is None else (float(o) if hasattr(o, "__float__") else str(o)))
    (OUT1B / "STUDY1B_RUN_DONE.txt").write_text(f"Study 1b run completed {R['run_at_utc']}; plan DOI {R['plan_doi']}; code_deposited={CODE_DEPOSITED}\n")
    c = R["counts"]
    print(f"STUDY 1b RUN COMPLETE ({R['run_at_utc'][:19]} UTC) | plan DOI {R['plan_doi']} | code deposited before the run: {CODE_DEPOSITED}")
    print(f"sample: planned {c['planned_heldout']} held-out contracts -> without a settlement result {c['without_result']} -> analyzed {c['analyzed']} in {c['events']} events and {c['series']} series")
    print(f"\nH1b (primary): coefficient on standardized ln(mean earlier order size) = {h1['coef']:+.2f} cents per SD | SE {h1['se']:.2f} | t = {h1['t']:.2f} | 95% CI [{h1['ci_lo']:+.2f}, {h1['ci_hi']:+.2f}] | one-sided bootstrap p = {h1['p_one_sided']:.4f} | per doubling of mean order size {h1['per_doubling_cents']:+.2f} cents")
    print(f"      registered rule (coefficient < 0 and p < 0.05): H1b {'SUPPORTED' if h1_ok else 'NOT SUPPORTED'}")
    if h2 is not None: print(f"H2b (secondary): premium in the smallest minus the largest tercile = {h2['coef']:+.2f} cents | SE {h2['se']:.2f} | 95% CI [{h2['ci_lo']:+.2f}, {h2['ci_hi']:+.2f}] | one-sided bootstrap p = {h2['p_one_sided']:.4f} | H2b {'SUPPORTED' if R['H2b_supported'] else 'NOT SUPPORTED'}")
    else: print("H2b was not evaluated because H1b was not supported (registered fixed sequence); the tercile means below are descriptive only.")
    print("\nMean premium (cents) by tercile of mean earlier order size (descriptive):")
    for k in ("smallest", "middle", "largest"): print(f"  {k:9s} n={terc[k]['n']:5d} events={terc[k]['events']:4d} mean {terc[k]['mean']:+.2f}  95% CI [{terc[k]['ci_lo']:+.2f}, {terc[k]['ci_hi']:+.2f}]")
    print(f"\nSaved: {RES1B.name}, study1b_analysis_table.csv, STUDY1B_RUN_DONE.txt. Further reruns are refused.")
