# Costs First: A Locked-Rule Test of 179 Publicly Circulated Short-Horizon Trading Rules

**Citation.** Shulamit Serfaty (independent). "Costs First: A Locked-Rule Test of 179 Publicly Circulated Short-Horizon Trading Rules". Draft of 30 November 2026, 6 pages. SSRN [7773300](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7773300), which the research digest gives as posted on 10 December 2026. Preprint, no venue given.

The paper gives no link to its code, its list of 478 ideas or its rules. It says that the code marks each approximated rule, but the code is not public. The author received no funding. "The analysis code and this text were prepared with the assistance of an AI system".

**Status.** **Planned.** The paper's data source, Dukascopy's free minute bars, would give the repo's hourly rules a long history. Today most of them have only Yahoo's 730 days. #3287 adds that source. Two of the paper's four survivors are already in the registry, and the repo rejected both.

**Read.** Read on 16 December 2026 from the PDF that the maintainer attached to the issue, with `pdftotext -layout`. I have the whole text in the source's own words: sections 1 to 7, Tables 1 to 4, the disclosure and the references. I did not see Figures 1 and 2, which the text layer does not hold. The paper has no appendices. No model summarised the paper for me.

## Summary

**Claim.** Trading rules from books, forums, vendors and blogs seldom survive costs. Of 706 tests of 179 rules, each rule fixed before its batch ran, 34% had a positive mean return after costs. Four passed the author's bar, and each of the four failed a later check.

**Method.**

- **The ideas.** A list of 478 ideas from public sources in twelve languages, "a convenience sample, not a census". The author examined 279 in some form. The core counts use only the rules that one price-and-volume trade engine could run.
- **The data.** One-minute CFD bars from Dukascopy for the S&P 500, Nasdaq-100, DAX, Dow Jones, gold and light crude. Some rules use more currency, commodity and index series. The samples start between 2010 and 2019 and end in November 2026. "CFD prices are not exchange futures prices", and the volume is the broker's own.
- **The engine.** A signal at a minute's close fills at the next minute's open. Breakouts use stop orders. When a stop and a target touch in one minute, the stop fills first. A position with no stop or target closes at the end of its window.
- **The costs.** Round trips in basis points, which "are assumptions, not measured execution costs":

  | Market | Round trip (bp) |
  | --- | --- |
  | Nasdaq-100 | 0.65 |
  | Dow Jones | 1.0 |
  | S&P 500 | 1.1 |
  | DAX | 1.25 |
  | Gold | 1.5 |
  | Light crude, Brent, WTI | 4 |
  | Major currencies | 1.0 to 1.3 |
  | Other index series | 0.65 to 2 |
  | Silver | 5 |
  | Natural gas | 12 |
  | Bitcoin | 10 |

- **The bar.** A pass needs a profit factor of at least 1.15 after costs and a t-statistic of daily net returns of at least 3.3. It also needs a net profit in both halves and from 2023. A borderline test needs 1.08 and t of 2, with the same stability conditions. Each batch script's header held its rules and the bar before the batch ran. They "were not registered with a third party".
- **Later checks on the survivors.** A related market, a longer daily history, higher costs, neighbouring parameters and the recent years.

**Findings, as the source reports them.**

| Setting | Measure | Value |
| --- | --- | --- |
| Core sample | rule-market tests / rule labels | 706 / 179 |
| Core sample | positive mean after costs | 34% |
| Core sample | median t-statistic | −0.62 |
| Core sample | t ≥ 2 / t ≤ −2 | 29 / 159 |
| Core sample | t ≥ 3.3 / t ≤ −3.3 | 4 / 72 |
| Core sample | pass / borderline | 4 / 18 |
| Core sample | t above the Bonferroni threshold of 3.81 (5%, one-sided) | 2 |
| 706 independent null tests with no costs | expected count with t above 3.3 | about 0.3 |
| Index and commodity tests | positive before costs / after costs | 70% / 34% |
| 661 index and commodity tests | median mean a trade, before / after costs | +0.69 / −0.70 bp, against a median cost of 1.25 bp |
| Nasdaq-100, 129 tests | median gross / net a trade | +1.01 / +0.36 bp |
| Nasdaq-100, 129 tests | passes | 2 |
| S&P 500, 130 tests | median gross / net | +0.62 / −0.48 bp |
| DAX, 120 tests | median gross / net | +0.80 / −0.45 bp |
| Dow Jones, 53 tests | median gross / net | +0.21 / −0.79 bp |
| Gold, 117 tests | median gross / net | +0.61 / −0.89 bp |
| Light crude, 112 tests | median gross / net | +0.98 / −3.02 bp |

The four survivors, and the check that each failed:

| Rule (market, sample) | Trades | Profit factor | t | Later check |
| --- | --- | --- | --- | --- |
| Open-range volatility breakout, after Larry Williams (Nasdaq-100, 2012-2026) | 2,720 | 1.24 | 4.0 | Dow: profit factor 0.97, t −0.60 |
| Long on Mondays, open to close (Nasdaq-100, 2012-2026) | 693 | 1.42 | 3.3 | Daily 1999-2011: profit factor 0.91 |
| Overnight to the Tokyo fix on days divisible by 5 (USD/JPY, 2013-2026) | 575 | 1.78 | 4.7 | 2025-26: profit factor 1.06, t 0.17 |
| Month-end rebalancing flow at the London fix (GBP/USD, 2013-2026) | 165 | 2.15 | 3.7 | EUR/USD: profit factor 1.10, t 0.45 |

More on the survivors, from section 5.3:

- **Breakout.** It buys or sells a move of half the previous day's range from the open, with a stop at the open. With 2 bp more cost, the profit factor is 1.15 (t 2.56). Multipliers from 0.3 to 0.7 give 1.15 to 1.22. QQQ from 2017 gives 1.27 (t 3.53), but it "is not independent evidence".
- **Monday.** On the Dow (t 1.83), the whole result comes from the second half.
- **Yen.** It averaged 6.0 bp after 1 bp of cost on those days, against −0.02 bp on other days. With 3 bp of cost, t is 3.14. But other days were also positive before 2013 (t 2.92).
- **Sterling.** The sign of the S&P 500's month-to-date return sets the side. Always long on the last day earned most of the effect: 5.5 against 7.5 bp, t 2.90.

A published rule ran apart from the core counts, with its own bar of t ≥ 2.4. It is the intraday "noise area" momentum rule of Zarattini, Aziz and Barbon (2024), with no leverage:

| Market | Profit factor | t | Annual return | From April 2024: profit factor (t) |
| --- | --- | --- | --- | --- |
| Nasdaq-100 | 1.22 | 3.58 | 7.5% | 1.26 (1.61) |
| QQQ, from 2017 | 1.34 | 4.16 | 12.0% | 1.26 (1.61) |
| S&P 500 | 1.09 | 1.60 | 2.7% | 0.95 (−0.38) |
| Dow Jones | 0.98 | −0.32 | – | – |

Its daily returns correlate with the breakout rule's at 0.59 on the Nasdaq-100. Forward tracking of five frozen rules began on 27 November 2026, and the paper reports no result from it.

## Where the claims go beyond the evidence

**The sample is a convenience sample.** The author chose the 478 ideas and which of them to run, and says so. A different list could give a different share. The 34% describes this collection, not "publicly circulated rules" as a whole.

**The author locked the rules, not a registry.** The bar and the rules sat in each script's header, with no third-party record. Later batches were designed after earlier results. The author states both, and treats the whole collection as one search.

**The costs are assumptions, and low ones.** The paper measured no cost on a fill. A Nasdaq-100 round trip of 0.65 bp is near one tick of the futures contract. It has no slippage on the stop orders that breakout rules use. With higher costs, fewer rules survive, so the 34% is an upper bound in that sense. The breakout's own check, at 2 bp more, already falls to t 2.56.

**The data are a broker's CFD quotes.** CFD prices and volume are Dukascopy's own, not the exchange's. Volume-profile rules are approximations. The author states this.

**The later checks were chosen after the survivors.** The author states that "the survivors were examined with checks chosen after they were found". So the failures are informative, but a set of checks chosen in advance could have failed different rules.

**Two rows of Table 4 are the same.** The Nasdaq-100 and QQQ give the same figures from April 2024: profit factor 1.26, t 1.61. Two data sources rarely agree to that many digits, so one row may be a copy of the other. The paper does not explain it.

**The rules and code are not released.** A reader can't check an approximated rule or rerun a test. The paper names only the four survivors and the noise-area rule.

**Credit.** The paper reports the whole distribution, not the best row, and puts its failures first. It counts every rule and market. It states that negative t-statistics "do not imply that reversing a rule would earn money". It says the dependence between tests makes the Bonferroni count inexact.

## Use in this repo

**The repo's costs are close to the paper's for currencies, and far above them for futures.** A currency pair pays its registry spread, 1 bp for USDJPY and GBPUSD (`registry/tickers/USDJPY.yaml`). It also pays IBKR's 0.2 bp a side (`costs.IBKR_FX_RATE`). That is about 1.4 bp a round trip, against the paper's 1.0 to 1.3. Futures such as NQ, ES, GC and CL have no quoted spread, so they pay the CHL range estimate (`spreads.py`). On hourly bars that estimate is mostly volatility: about 10 bp for GLD, where the quoted spread is 1 (`quotes.py`). The paper's 0.65 to 4 bp is closer to the true cost of a liquid futures contract. #1659 already has this problem, and the paper's cost table is one more reference for it.

**The base rate agrees in direction.** On 16 December 2026, 95 hourly strategies have a verdict label in their record. The verdict rejected 85, and made 7 candidates and 3 paper trades. The measures differ: the paper counts tests with a positive net mean, and the repo's verdict needs a DSR of 0.95 over the family's trials (`verdict.DSR_LEVEL`). Both say that few short-horizon rules survive costs and a search.

**Two of the four survivors are already rejected here.**

- `usdjpy-gotobi-tokyo-fix` holds USDJPY from 09:00 to 10:00 Tokyo time on gotobi days, after Ito and Yamada (2016). On Yahoo's 2024 to 2026 hours its Sharpe ratio is −2.19, and the verdict rejected it. That agrees with the paper's 2025-26 check, profit factor 1.06 and t 0.17.
- `fx-month-end-equity-hedge` trades four dollar pairs on the month's last weekday, after Melvin and Prins (2015). The side comes from SPY's return against EFA's. It uses daily closes at 00:00 UTC, not the London fix. From 2003 to 2026 its Sharpe ratio is −2.40, and the verdict rejected it. The paper's sterling rule is close but not the same. It holds one pair over the fix, with the S&P 500's month-to-date sign.

**The other two survivors need minute bars and stop orders.** The breakout enters on a stop at half the previous day's range. The harness fills at the next bar, so on hourly bars the rule would be a different rule. Yahoo's NQ hours cover about 730 days. The paper's own checks also reject both rules, so the repo gains little from a test now. The breakout result also bears on #2189, Zarattini and Aziz's opening-range breakout on QQQ.

**Dukascopy's data would lengthen many hourly tests.** Three prelive strategies already name Dukascopy in `wanted`: `usdjpy-gotobi-tokyo-fix`, `usd-european-fix-reversal` and `usd-fix-reversal-euro-pound`. The paper's samples start between 2010 and 2019 for six markets that the repo trades. #3287 adds the source, with the CFD caveat that prices and volume are the broker's.

**The design matches the repo's, with one gap.** The agent writes the draw's thesis before any test, as the paper's batch headers are. The harness writes every run to the trial ledger, which counts the whole search as the paper does. The window after the source's date (`out_of_sample.py`) reports the recent period apart, as the paper's fourth lesson asks. The gap is the paper's third lesson: test a survivor on a related market that played no part in choosing it. The repo has no such check.

**The comparison with three open reviews.** #1325 tests popular charting scripts under pre-registration. It is the same design, with a split into validation data. #786 asks how far down a ranked list of backtests to trust. This paper's 706-test distribution is a worked example of its question. #1269, Brock, Lakonishok and LeBaron (1992), tested moving-average and range-breakout rules on the Dow with no costs. The paper's Dow result, a median of +0.21 bp gross and −0.79 bp net, is a modern, cost-aware answer for short horizons.

**A question for the maintainer.** Should a candidate pass a test on a related market that played no part in its choice before paper trade? An example is NQ for a rule chosen on ES. The paper found that this check failed two of its four survivors. A new gate changes the decision rule, so it needs a `PROTOCOL_VERSION` bump (`docs/PROTOCOL.md` §6).
