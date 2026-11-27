# Event Studies in Economics and Finance

**Citation.** A. Craig MacKinlay (The Wharton School, University of Pennsylvania). "Event Studies in Economics and Finance." *Journal of Economic Literature* 35(1), March 1997, pp. 13–39. [jstor.org/stable/2729691](https://www.jstor.org/stable/2729691). The Rodney L. White Center for Financial Research supported the work. The example uses Datastream announcement dates, Compustat earnings and I/B/E/S forecasts, none of which is free. No code.

**Status.** **Planned.** #8 holds the metrics with their errors, and #11 the tests. This paper is the standard method for measuring a price response around an event, which event-driven strategies depend on. No code in the repo uses it yet.

**Read.** Read on 2026-11-27. The AEA's copy is for members. The only open copy I found is a JSTOR printout that Boston University's economics department hosts ([bu.edu](https://www.bu.edu/econ/files/2011/01/MacKinlay-1996-Event-Studies-in-Economics-and-Finance.pdf)), 30 pages. Its pages are scans with no text layer, so a subagent read every article page as an image, and transcribed Tables 1 and 2. I recomputed Table 2 from its formula, and checked two sums in Table 1 and the numbers of Figure 4.

## Summary

**Claim.** An event study measures how an event changes a firm's value from its security prices. It compares the return around the event with a "normal" return, and tests whether the difference is zero across many events. With daily data and enough events, it detects small effects.

**Method.**

- **Windows.** An estimation window before the event fits the normal return. An event window around the event, such as its day and the day after, measures the response. The two don't overlap.
- **Normal return.** A constant mean, or the market model R_it = α_i + β_i R_mt + ε_it, fitted by OLS on the estimation window. Multifactor and economic models add little.
- **Abnormal return.** AR_iτ = R_iτ − α̂_i − β̂_i R_mτ. It is summed over the event window to a cumulative abnormal return (CAR), and averaged across events.
- **The test.** θ₁ = mean CAR / its standard deviation, asymptotically N(0, 1). It assumes the events don't overlap in time, so their abnormal returns are independent.
- **Problems and fixes.** Overlapping events: put them in an event-time portfolio. A higher variance around the event: estimate it from the cross-section of CARs. Non-normal returns: add a sign test or a rank test. Uncertain event dates: widen the window to two days.
- **The example.** 600 quarterly earnings announcements of the 30 Dow Jones Industrial firms, 1989–1993. Each is classed as good, no or bad news by actual earnings against the mean I/B/E/S forecast, with a ±2.5% band. Daily returns, a 41-day event window and a 250-day estimation window.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Announcements: good, no, bad news | count | 189, 173, 238 |
| Good news, day 0, market model | abnormal return (SE), θ₁ | 0.965% (0.104%), 9.28 |
| Bad news, day 0, market model | abnormal return (SE), θ₁ | −0.679% (0.098%), −6.93 |
| No news, day 0 | abnormal return (SE) | −0.091% (0.098%) |
| Good and bad news, day +1 | abnormal return | 0.251%, −0.204% |
| Good news, constant-mean model | standard error | 0.130% (against 0.104%) |
| Power, 0.5% effect, σ = 2%, 20 events (Table 2) | probability of detection | 0.20 |
| The same, 60 events | the same | 0.49 |
| Power, 1% effect, 50 events: daily, weekly, monthly data (Figure 4) | the same | 0.94, 0.35, 0.12 |

The day +1 response comes from announcements after the market closes on day 0. My recomputation of Table 2 agrees: the power is Φ(−1.96 − d) + 1 − Φ(1.96 − d), with d = effect × √N / σ.

## Where the claims go beyond the evidence

**The example assumes away clustering.** Thirty Dow firms report earnings in the same weeks of each quarter, so their event windows overlap. The paper's own condition for θ₁, no clustering, fails in its own example, and it applies no correction.

**The news classes use the answer.** Good and bad news are set by the actual earnings, known only on day 0. So the drift before day 0 and the day-0 return describe the market's response, not a return anyone could trade beforehand. The paper doesn't discuss this.

**"Statistically insignificant" drift isn't tested.** The paper calls a rise in bad-news firms over days 2 to 8 "statistically insignificant". Their abnormal returns in Table 1 sum to 0.61%. With the paper's own daily standard error of 0.098% and independent days, that is θ₁ ≈ 2.35.

**Errors in the text.**

- Figure 4's caption gives a daily standard deviation of "4 percent". Its numbers, 0.94, 0.35 and 0.12, match 2%: at 4%, Table 2 gives 0.42 for 50 events.
- In Table 1, the constant-mean good-news abnormal return for day +3 is printed as 0.088. The CAR falls by 0.089 that day, so the sign is wrong.
- The sign test says "for a test of size (1 − α)", where it means α.
- A cross-reference points to Section 6 for power, which is Section 7.

**Credit.** The author states that the normality assumption is "strong", and that small samples "can be heavily influenced by one or two firms". Power, the paper says, must be judged study by study. The paper warns that event studies fail when the date is unclear or the event is partly anticipated.

## Use in this repo

**An event-driven strategy needs an event study.** Take a strategy that trades earnings, mergers or scheduled news. The harness (#87) should report its abnormal return around each event against a stated normal-return model, with its CAR and θ₁. A raw return around the event mixes the market's move with the event's.

**Allow for overlapping events.** Earnings and scheduled news cluster in time. #11 should use an event-time portfolio, or the cross-sectional correlation correction of #81 (Kolari & Pynnönen), not θ₁ with independence.

**Know the event before it happens.** A tradable event study classes events only by what was known before them. The repo's point-in-time data, which records when each value was first seen, makes that possible. Classifying by the realised surprise, as the example does, is look-ahead.

**Size the test with Table 2.** At σ = 2%, detecting a 0.5% effect with probability 0.5 needs about 60 events. With a wider window or more volatile assets, σ doubles and the count rises about fourfold. RQ5 (#32) can use this to set how many events a forward test of an event strategy needs.

**Use daily data or finer.** Power falls from 0.94 with daily data to 0.12 with monthly data in the paper's example. The hourly tick gives the repo finer data than daily.

**A question for the maintainer.** Which normal-return model should the harness use by default for event-driven equity strategies: the market model, or a size- or industry-matched portfolio?
