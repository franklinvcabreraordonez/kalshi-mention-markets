\# Kalshi mention markets: salience, calibration and taker returns



Code, specifications and saved results for the working paper "Salience, Calibration, and Taker Returns in Kalshi's Mention Markets" (SSRN 7746178, https://papers.ssrn.com/sol3/papers.cfm?abstract\_id=7746178). Independent work; not peer reviewed; not affiliated with Kalshi, the Wharton School or the University of Pennsylvania.



\## What this tests

Whether word-level salience (Wikipedia page views) predicts the gap between executed prices and realized frequencies in Kalshi mention markets, and whether selling YES earns a positive return after fees. Tests were pre-specified and deposited before each run.



\## Contents

\- `code/`: the analysis notebook and the Study 1b and Study 2B scripts

\- `audit\_out/`: saved result tables, figures, printouts and paper-support files

\- `RUN\_ORDER.csv`: the order in which cells were run

\- `MANIFEST.csv`: SHA-256 hashes of the files in Zenodo package v9

\- `OMITTED\_FILES.csv`: hashes of the row-level Kalshi files that are not shared

\- `REGISTERED\_IDENTIFIERS.txt`: registration and deposit identifiers

\- `ENVIRONMENT.txt`: software versions

\- `README\_package.md`: the original package README

\- `logger/`: quote logger v3.2 for the prospective study



This repository is Zenodo package v9 plus the logger and this README. It omits `audit\_out/paper/manuscript.md` (the paper's text, licensed CC BY-NC-ND on SSRN), so `MANIFEST.csv` lists that one file that is not here.



\## Data policy

Row-level Kalshi data are not included: Kalshi's Developer Agreement restricts sharing API data without written authorization, which I do not have. The saved result tables let every reported number be checked; re-collecting the data requires your own access to Kalshi's public API.



\## Registrations and deposits

Replication package v9: https://doi.org/10.5281/zenodo.24466393 | Prospective plan v5: https://doi.org/10.5281/zenodo.24452633 | Logger v3.2: https://doi.org/10.5281/zenodo.24451715



\## AI use

AI tools were used in this work; see Appendix B.2 of the paper.



\## License

MIT for code (see LICENSE.txt). The paper is licensed CC BY-NC-ND on SSRN.

