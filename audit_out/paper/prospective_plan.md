---
title: "Pre-analysis plan: a prospective test of order size and tradability in Kalshi mention markets"
author: "Franklin Cabrera Ordonez, University of Pennsylvania (cabreraf@wharton.upenn.edu)"
date: "Version 1, drafted November 22, 2026; the Zenodo record date is the registration date"
geometry: margin=1in
fontsize: 11pt
---

## 1. Status and purpose

This plan is deposited before any data of the prospective sample exist. It specifies one primary and two secondary hypotheses, the sample, the test time, the data collection and the analysis, so that the order-size association reported in "Salience, Mispricing, and Tradability in Kalshi's Mention Markets: Pre-Specified Tests" can be tested on events that open after it was found. The hypotheses come from exploratory analyses of earlier samples, which the paper labels as such. Nothing here has been run on prospective data.

Related records (all by the same author): Study 1 code, doi:10.5281/zenodo.24377284; Study 2B plan and code, doi:10.5281/zenodo.24396719 and doi:10.5281/zenodo.24396948; Study 1b plan and code, doi:10.5281/zenodo.24410354 and doi:10.5281/zenodo.24410400; replication package, doi:10.5281/zenodo.24432211.

## 2. Sample

- **Source.** Kalshi's public API, plus a quote logger (Section 4).
- **Series.** Every Kalshi series whose ticker contains "MENTION" (for example political speeches, hearings, press briefings, sports broadcasts, Federal Reserve press conferences and earnings calls), whether or not it was among the thirteen series of the paper. Kalshi halted its Trump speech markets in mid-November 2026 after a CFTC order, according to public reporting. If those markets reopen, they are included and hypothesis PH2 becomes testable; if not, PH2 is not tested and PH1 and PH3 use the remaining series.
- **Events.** Events whose first market opens on or after the registration date. The sample closes when 450 eligible events with a recorded scheduled start have passed their test time or on 2027-09-30, whichever comes first. The analysis is run once, at the close. There is no interim analysis.
- **Eligibility.** Same as Study 1: a contract is a binary any-mention contract with a YES or NO result, excluding count-format words and "event does not qualify" markets; an event is eligible if it has at least eight eligible contracts.

## 3. Test time and test price

The test time T is fixed from a scheduled start time S that was public before the event. For each event I record S from a public source (the published schedule of the speaker or organization, the congressional or league calendar, or the broadcaster's listing), with the source and the time of recording, in a log written before the event starts; the log is deposited with the data. Events with no public scheduled start are excluded from the primary analysis and counted.

- **Primary anchor:** T = S minus 1 hour.
- **Secondary anchors:** T = S minus 3 hours and T = S plus 1 hour, and, for comparison with the earlier studies, T = the event's realized last close minus the series' registered offset (1, 3 or 6 hours).

The exchange's own scheduled-time fields are not used as anchors. In a retrospective check on the 106 earlier events whose markets the live API still returns, the field expected expiration time lay a median of 13 to 17 days after the realized last close in every series, with none within an hour, and the close time as returned equals the realized close. The logger records those fields when each market first opens, for description only.

The test price p is the volume-weighted YES price of the last order in the five hours up to and including T, as in the earlier studies. The side of the last order is the taker side with the larger volume at that timestamp.

## 4. Data collection

The quote logger records, every 60 seconds from first open to last close, the best bid and ask and their sizes for every eligible market, and writes one file per day with its SHA-256 recorded in a public commit at least weekly. It also records the exchange's scheduled-time fields at each market's first open (description only). Trades are downloaded after each event from the public API. The logger's code (a new version of the earlier quote logger with these additions) will be deposited on Zenodo before the first test time, with its DOI added to this record as a version note. Adding that note changes no hypothesis, definition or analysis.

## 5. Hypotheses and tests

**PH1 (primary): the order-size slope is negative within events.** Sample: contracts whose last order is a taker-YES, with a test price between 0.10 and 0.90 and at least one earlier order. Model: Premium = event fixed effect + beta times z + price-band fixed effects + error, where Premium = 100 times (p minus y), y is 1 if the contract settled YES, and z = (ln m minus 3.3440) / 0.9539, with m the mean size in contracts of the orders earlier than the last one (the two constants are taken from the earlier sample and not re-estimated). Price bands: 0.10 to 0.25, 0.25 to 0.40, 0.40 to 0.60, 0.60 to 0.75, 0.75 to 0.90. Standard errors are clustered by event with the CR1 correction, and the test uses t with G minus 1 degrees of freedom. PH1 is supported if the one-sided test of beta below 0 gives p below 0.05. For reference, the earlier within-event estimates are -1.81 (-3.48 to -0.14) for held-out taker-YES contracts and -2.12 (-3.45 to -0.79) pooling both sides.

**PH2 (secondary): middle-sized YES order flow raises the premium in the Trump series.** Only if Trump mention markets trade in the sample. In the PH1 sample restricted to the Trump series, the coefficient on the standardized YES minus NO volume imbalance of earlier orders of 6 to 99 contracts is positive (one-sided, 0.05), with the imbalance of small (at most 5) and large (at least 100) orders and indicators for empty buckets as controls.

**PH3 (secondary): tradability at quoted prices.** Among contracts whose last order is a taker-NO, with a test price between 0.10 and 0.90, the mean net return of selling YES at the best quoted bid at T, after the exchange fee at the date of the event, is positive (one-sided, 0.05). I also report the interval and an equivalence test against the margin of plus or minus 2 cents per contract, which is pre-specified here (it was post hoc in the earlier studies).

PH2 and PH3 are adjusted together by the Holm method; PH1 is not adjusted. Results are reported for all three whatever they show.

**Descriptive, no test:** the size slope by number of earlier orders (1, 2, 3 to 5, 6 to 10, 11 or more), the gap between the anchor A and the realized last close, and the quoted spread at T.

## 6. Power

The retrospective within-event estimate has a standard error of about 0.85 cents per standard deviation in 470 events. With 450 events I expect a standard error near 0.87. If fewer than 450 events with a recorded scheduled start qualify by the end date, the analysis is run on those that do and the power is reported for that number. A one-sided 5 percent test then has about 67 percent power if the true slope is -1.81 and about 88 percent if it is -2.44. The test is therefore underpowered for the smaller of the earlier estimates. I register it anyway, state the power here, and will report the interval whatever the result.

## 7. Conduct

The analysis code will be deposited before the first test time and run once at the close. Any deviation will be listed with its reason in the paper or its appendix. All results, including nulls, will be reported. Zenodo is a time-stamp, not a registry, and a single author controls both the data and the deposits; the paper states this limit.

## 8. Declarations

I used Claude (Anthropic) to help draft this plan and the analysis code; I take full responsibility for the content. I have no funding for this work. The data come from Kalshi's public API and are subject to the Kalshi Developer Agreement; row-level data will be shared only if Kalshi authorizes it in writing, and otherwise the code, hashes and a re-collection guide will be shared.
