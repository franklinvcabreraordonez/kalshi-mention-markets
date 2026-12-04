---
title: "Pre-analysis plan, version 5 (amendment): a prospective test of order size and tradability in Kalshi mention markets"
author: "Franklin Cabrera Ordonez, University of Pennsylvania (cabreraf@wharton.upenn.edu)"
date: "Version 5, November 23, 2026, adding pre-specified readings of the results to version 4 (doi:10.5281/zenodo.24450089); versions 1 to 4 remain public; all five are deposited before any prospective data exist"
geometry: margin=1in
fontsize: 11pt
---

## Amendment note (versions 2 to 5)

Version 1 of this plan was deposited on 2026-11-22 (doi:10.5281/zenodo.24443393). Version 2 (doi:10.5281/zenodo.24448264) amended it on the same day, before the quote logger had produced any prospective data and before any prospective event had reached its test time. This version 3 corrects the rationale in item 1 below, which version 2 gave from the held-out sample alone and now includes the pooled results; the hypotheses, sample, tests, capture test and power are identical to version 2. Version 4 (doi to be added by the version record) adds one eligibility rule, item 4 below, and changes nothing else. Version 5 (this version) adds only the pre-specified readings of the results in item 5 below and changes nothing else. Versions 1 to 4 stay public and unchanged. The amendments to version 1 are:

1. **The primary hypothesis (PH1) becomes the between-event order-size slope** with price-band fixed effects, estimated on contracts with at least three earlier orders. The within-event slope, which version 1 made primary, becomes secondary (PH1b). Reason: the between-event slope is the registered Study 1b estimate. In exploratory analyses of the earlier samples it was negative in every activity tercile of the held-out sample (-1.63, -3.77 and -2.56) with no significant gradient (interaction with the log of the number of earlier orders -0.32, -1.40 to +0.76). The within-event slope was smaller and, in the held-out sample, unsteady: it changed sign across terciles (-2.74, -1.00 and +3.67) and was near zero with at least three earlier orders (-0.73). Pooling both taker sides it stayed negative (-2.00, -3.75 to -0.26, with at least three earlier orders) and shrank with activity (Tables A10, A12 and A16 of the paper). The restriction to at least three earlier orders was chosen after seeing that the slope is near zero with one or two earlier orders (Table A12); it is a data-informed choice, and I state it as one.
2. **A logger capture test comes first** (Section 4). The sample window opens only after the logger has run live for a week and met stated criteria. Reason: the earlier logger collected none of its target contracts in nearly 9,000 cycles.
3. **The stopping rule and power are restated** for the new primary test (Section 6): the sample closes at 520 eligible events with a recorded scheduled start, or on 2027-09-30, whichever comes first.

4. **A start time must be public in time (added in version 4).** A test at T = S minus h hours uses an event only if S was recorded in the log, with its source, at least h hours before S (h = 1 for the primary test and h = 3 for the secondary test at S minus 3 hours; the recorded time of the log entry decides). Events whose start time became public later are excluded from that test and counted. Reason: in a pilot of six Trump events chosen by hand for the paper, four had a start time public the evening before or earlier and two only about an hour or less ahead, so a test at one hour before the start would otherwise use information a trader did not yet have for events like those.

5. **Pre-specified readings of the results (added in version 5).** These fix, before any prospective data exist, how the results will be read; they add no hypothesis and change no test, sample or test time.

   (a) *Non-Trump cut.* PH1 is also estimated among contracts outside the two Trump mention series (the same sample and model). Let b be that between-event slope and I its two-sided 90 percent event-clustered t-interval. If I lies entirely below 0, the association is reported as present outside the Trump series. Otherwise, if I lies entirely above -2.0, the data are reported as inconsistent with an effect of Trump-series size (about -2 cents per standard deviation) outside the Trump series. Otherwise (I includes both -2.0 and 0, or lies below -2.0 without reaching 0 on its upper side), the non-Trump cut is reported as uninformative.

   (b) *Within-event reading.* The association is described as a within-event relationship only if the secondary within-event test (PH1b) is also supported. If PH1 is supported and PH1b is not, it is described as a between-event association that may reflect differences between events.

   (c) *Series-level scope.* The plan aims for at least eight series with at least 20 eligible events each. Events within a series are not independent draws of the series effect, so 520 events are not 520 independent observations for generalizing across series. A simulation from the 11 held-out series estimates (all-earlier-orders precision, illustrative) gives series-level power of about 45 to 65 percent at a true mean slope of -2.0 and about 14 to 19 percent at -0.8, with or without the two Trump series, depending on the assumed heterogeneity. If fewer than eight series qualify, the series-level analysis is reported as descriptive.

Everything else in versions 1 to 4 (PH2, PH3, the test times, the data sources, the conduct rules) is unchanged.

## 1. Status and purpose

This plan is deposited before any data of the prospective sample exist. It specifies one primary and two secondary hypotheses, the sample, the test time, the data collection and the analysis, so that the order-size association reported in "Salience, Mispricing, and Tradability in Kalshi's Mention Markets: Pre-Specified Tests" can be tested on events that open after it was found. The hypotheses come from exploratory analyses of earlier samples, which the paper labels as such. Nothing here has been run on prospective data.

Related records (all by the same author): Study 1 code, doi:10.5281/zenodo.24377284; Study 2B plan and code, doi:10.5281/zenodo.24396719 and doi:10.5281/zenodo.24396948; Study 1b plan and code, doi:10.5281/zenodo.24410354 and doi:10.5281/zenodo.24410400; replication package, doi:10.5281/zenodo.24432211.

## 2. Sample

- **Source.** Kalshi's public API, plus a quote logger (Section 4).
- **Series.** Every Kalshi series whose ticker contains "MENTION" (for example political speeches, hearings, press briefings, sports broadcasts, Federal Reserve press conferences and earnings calls), whether or not it was among the thirteen series of the paper. Kalshi halted its Trump speech markets in mid-November 2026 after a CFTC order, according to public reporting. If those markets reopen, they are included and hypothesis PH2 becomes testable; if not, PH2 is not tested and PH1 and PH3 use the remaining series.
- **Events.** Events whose first market opens on or after the opening of the sample window. The sample window opens when the logger capture test in Section 4 has been passed (the first moment is recorded in a dated note added to this record), and it closes when 520 eligible events with a recorded scheduled start have passed their test time or on 2027-09-30, whichever comes first. The analysis is run once, at the close. There is no interim analysis.
- **Eligibility.** Same as Study 1: a contract is a binary any-mention contract with a YES or NO result, excluding count-format words and "event does not qualify" markets; an event is eligible if it has at least eight eligible contracts.

## 3. Test time and test price

The test time T is fixed from a scheduled start time S that was public before the event. For each event I record S from a public source (the published schedule of the speaker or organization, the congressional or league calendar, or the broadcaster's listing), with the source and the time of recording, in a log written before the event starts; the log is deposited with the data. Events with no public scheduled start, and events whose start time was recorded in the log less than h hours before S for a test at S minus h hours, are excluded from that test and counted.

- **Primary anchor:** T = S minus 1 hour.
- **Secondary anchors:** T = S minus 3 hours and T = S plus 1 hour, and, for comparison with the earlier studies, T = the event's realized last close minus the series' registered offset (1, 3 or 6 hours).

The exchange's own scheduled-time fields are not used as anchors. In a retrospective check on the 106 earlier events whose markets the live API still returns, the field expected expiration time lay a median of 13 to 17 days after the realized last close in every series, with none within an hour, and the close time as returned equals the realized close. The logger records those fields when each market first opens, for description only.

The test price p is the volume-weighted YES price of the last order in the five hours up to and including T, as in the earlier studies. The side of the last order is the taker side with the larger volume at that timestamp.

## 4. Data collection

The quote logger records, every 60 seconds from first open to last close, the best bid and ask and their sizes for every eligible market, and writes one file per day with its SHA-256 recorded in a public commit at least weekly. It also records the exchange's scheduled-time fields at each market's first open (description only). Trades are downloaded after each event from the public API. The logger's code (a new version of the earlier quote logger with these additions) will be deposited on Zenodo before the first test time, with its DOI added to this record as a version note. Adding that note changes no hypothesis, definition or analysis.

**Capture test.** Before the sample window opens, the logger runs live for at least seven consecutive days and a read-only script reports its coverage. The test is passed if (a) at least 95 percent of 60-second cycles have a record for at least 90 percent of the logged open markets; (b) among snapshots whose best YES bid is between 0.10 and 0.90, at least 60 percent also have a NO bid; and (c) no gap between cycles exceeds 15 minutes outside announced API outages. If it fails, the cause is fixed and the test repeats. The window opens at 00:00 UTC on the day after the first passing week, and a dated note on this record states that moment and the three measured values. Data from the capture week are used only to document capture. The logger's code is unchanged; only its `--after` argument is set to the opening of the window.

## 5. Hypotheses and tests

**PH1 (primary): the between-event order-size slope is negative.** Sample: contracts whose last order is a taker-YES, with a test price between 0.10 and 0.90 and at least three earlier orders. Model: Premium = constant + beta times z + price-band fixed effects + error, with no event effects, where Premium = 100 times (p minus y), y is 1 if the contract settled YES, and z = (ln m minus 3.3440) / 0.9539, with m the mean size in contracts of the orders earlier than the last one (the two constants are taken from the earlier sample and not re-estimated). Price bands: 0.10 to 0.25, 0.25 to 0.40, 0.40 to 0.60, 0.60 to 0.75, 0.75 to 0.90. Standard errors are clustered by event with the CR1 correction, and the test uses t with G minus 1 degrees of freedom. PH1 is supported if the one-sided test of beta below 0 gives p below 0.05. For reference, the earlier held-out estimates are -2.93 (-5.02 to -0.85) with at least three earlier orders and -2.48 (-4.03 to -0.93) for all contracts with an earlier order.

**PH1b (secondary): the within-event slope is negative.** The same sample and model with event fixed effects added, tested one-sided at 0.05, reported for contracts with at least three and with at least one earlier order. For reference, the earlier held-out within-event estimates are -0.73 (-2.91 to +1.45) with at least three earlier orders and -1.81 (-3.48 to -0.14) with at least one, and the pooled estimates for both taker sides are -2.00 (-3.75 to -0.26) and -2.17 (-3.51 to -0.82).

**PH2 (secondary): middle-sized YES order flow raises the premium in the Trump series.** Only if Trump mention markets trade in the sample. In the PH1 sample restricted to the Trump series, the coefficient on the standardized YES minus NO volume imbalance of earlier orders of 6 to 99 contracts is positive (one-sided, 0.05), with the imbalance of small (at most 5) and large (at least 100) orders and indicators for empty buckets as controls.

**PH3 (secondary): tradability at quoted prices.** Among contracts whose last order is a taker-NO, with a test price between 0.10 and 0.90, the mean net return of selling YES at the best quoted bid at T, after the exchange fee at the date of the event, is positive (one-sided, 0.05). I also report the interval and an equivalence test against the margin of plus or minus 2 cents per contract, which is pre-specified here (it was post hoc in the earlier studies).

PH1b, PH2 and PH3 are adjusted together by the Holm method; PH1 is not adjusted. Results are reported for all three whatever they show.

**Descriptive, no test:** the size slope by number of earlier orders (1, 2, 3 to 5, 6 to 10, 11 or more), the gap between the anchor A and the realized last close, and the quoted spread at T.

## 6. Power

The held-out between-event slope with at least three earlier orders has a standard error of about 1.06 cents per standard deviation in 442 events. With 450 events I expect about 1.05, and with 520 events about 0.98. A one-sided 5 percent test at 520 events then has about 91 percent power if the true slope is -2.93, about 80 percent if it is -2.44 (the registered held-out estimate) and about 66 percent if it is -2.0. About 520 events give 80 percent power at -2.44, and about 770 would be needed at -2.0. I register 520 events as the stopping rule, state that the test is underpowered for effects near -2.0, and will report the interval whatever the result. If fewer than 520 events with a recorded scheduled start qualify by the end date, the analysis is run on those that do and the power is reported for that number.

## 7. Conduct

The analysis code will be deposited before the first test time and run once at the close. Any deviation will be listed with its reason in the paper or its appendix. All results, including nulls, will be reported. Zenodo is a time-stamp, not a registry, and a single author controls both the data and the deposits; the paper states this limit.

## 8. Declarations

I used Claude (Anthropic) to help draft this plan and the analysis code; I take full responsibility for the content. I have no funding for this work. The data come from Kalshi's public API and are subject to the Kalshi Developer Agreement; row-level data will be shared only if Kalshi authorizes it in writing, and otherwise the code, hashes and a re-collection guide will be shared.
