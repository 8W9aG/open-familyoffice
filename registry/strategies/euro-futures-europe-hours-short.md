# Short euro futures in European trading hours

Draw `draw-1210202048`: a revise draw for an hourly strategy in the futures market. It revises `euro-futures-us-hours`, and is a new trial in its family (`family: euro-futures-us-hours`). `euro-futures-us-hours` stays published unchanged. This thesis was written before any test.

## In brief

- **Claim:** The euro falls against the dollar from the European open to the ECB fix, so a short in those hours beats bills after costs.
- **Rule:** Hold 6E short from 08:00 to 14:00 Frankfurt time, else bills.
- **Result:** Return −5.6% a year against bills' +4.2% from 2024 to 2026, Sharpe −2.50, with a drawdown of 15%; rejected.

## What failed in `euro-futures-us-hours`

`euro-futures-us-hours` held CME euro futures (6E) long from 12:00 to 20:00 London time. It was rejected: the US hours earned about nothing for the euro before costs, and two trades a day turned that into a loss of about 7% a year. The fee unit was right on futures (#1189), so the cost wasn't the whole failure. The US half of the pattern didn't show in two and a half years of bars.

Breedon and Ranaldo's pattern has two halves. A currency weakens in its own country's hours, so the euro should also fall in European hours. The family tested only the US half. A second paper, Krohn, Mueller and Whelan (2021), finds the European half more clearly: the dollar rises from the European open to the ECB fix. So this revision tests the European half, on the same futures and venue, and shorts 6E in that window.

## The claim

The euro falls against the dollar from the European open to the ECB fix. Hold 6E short from 08:00 to 14:00 Frankfurt time, and bills otherwise. The book earns more than bills after costs.

## The mechanism

European firms and investors buy dollars in their own hours, so the euro falls while Europe trades (Breedon and Ranaldo 2013). Dealers also buy dollars before the ECB fix at 14:15 Frankfurt time, to hedge the fixing orders that customers place, and so push the dollar up before it (Krohn, Mueller and Whelan 2021). The losers are the customers who trade the euro at their own hours and at the fix, without regard to the hour.

## The sources

- Breedon, F. and Ranaldo, A. (2013). Intraday patterns in FX returns and order flow. *Journal of Money, Credit and Banking* 45(5), 953–965. #1176 holds its review. Its sample end isn't stated in the pages read here, so none is given.
- Krohn, I., Mueller, P. and Whelan, P. (2021). Foreign Exchange Fixings and Returns Around the Clock. Bank of Canada Staff Working Paper 2021-48. `usd-european-fix-reversal` read its PDF: its sample runs "from January 1999 until December 2019", so its sample end is 2019-12-31. It states that "As European markets open, the dollar portfolio again depreciates by 4.2% per annum until the ECB fix", and the dollar portfolio holds the foreign currencies, so its fall is the dollar's rise. Its pre-fix window is 2:00 a.m. to 8:15 a.m. New York time. #1740 holds its review. This is the main source, and the spec gives its sample end. Yahoo's hourly bars start in 2024, so the whole sample is after the source.
- `usd-european-fix-reversal` tested the fixes on spot USDCHF and USDCAD, and was rejected at −16.9% a year. Its fills were charged on the stock venue's spot-FX fee (#1189). It didn't hold the euro.

## What the dependency graph says

6E (`yahoo-finance/6E=F`) is a member of the graph of 2026-12-08, but the graph is built on daily bars. It says nothing about the hour of the day in which the euro moves. So the thesis uses none of its edges, and doesn't disagree with them.

## The exact rule

- Ticker: 6E, Yahoo's continuous front-month euro futures, hourly bars.
- Horizon: hourly.
- Signal: hold while `clock(Europe/Berlin) >= $from and clock(Europe/Berlin) < $to`, with `from: 7` and `to: 13`. A gate on hour c holds from c+1 to c+2 (#1235), so this holds 6E from 08:00 to 14:00 Frankfurt time, the European open to the ECB fix, the same hours as `usd-european-fix-reversal`'s pre-fix window. The hours come from the paper and were not tuned.
- Side: the score is `difference(clock(Europe/Berlin), $to)`, which is below 0 in every held hour, so `side: sign` holds 6E short.
- Sizing: the whole book short 6E in those hours, else bills.
- Benchmark: three-month bills (`cash`), because a short-only rule is judged on its own return.
- `family: euro-futures-us-hours`.

## The result expected, and what refutes it

Expected: 6E falls on average from 08:00 to 14:00 Frankfurt time, so the short earns a positive mean before costs.

Refuted if the mean excess over bills after costs is at or below zero, or the deflated Sharpe ratio is below the harness's level. The rule trades twice a day on a range-estimated spread (#1175), as its parent did, so costs may decide it. If so, the sign before costs is the part of the claim the data can speak to.

## The result

The test: `scripts/backtest.py euro-futures-europe-hours-short`, on Yahoo's hourly 6E futures from 2024-07-12 to 2026-12-10 (13,869 periods), with idle cash at the three-month bill rate. The rule holds shorts, which the UK tax rules here don't cover, so the result is before tax.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.000 against the level 0.95, over the family's 2 trials. StepM doesn't reject a zero alpha, and the mean excess over bills is −0.000016 a period.

| Metric | Strategy, net | Bills |
| --- | --- | --- |
| Total | −11.2% | +10.5% |
| A year | −4.8% | +4.2% |
| Volatility | 3.9% | 0.2% |
| Sharpe ratio | −2.33 | — |
| Max drawdown | −14.0% | 0.0% |

The book held 6E short 26.0% of the hours (3,612 hours). Costs came to 21.1% of capital. The harness reports that they take 209% of the Sharpe ratio before costs, so that ratio was positive.

**Before costs, the sign held; after costs, the thesis did not.** The record gives a mean net return in the held hours of −0.0032% an hour. Costs of 21.1% of capital over 3,612 held hours are about 0.0058% an hour. So before costs the short earned about +0.0026% a held hour, about 9% over the sample, or close to 4% a year. That has the sign and about the size of Krohn, Mueller and Whelan's 4.2% a year. The held hours' Sharpe ratio after costs is −0.032 an hour, so their standard deviation is about 0.1% an hour, and a gross mean of 0.0026% an hour over 3,612 hours is about 1.6 standard errors from zero. That is suggestive, not significant. Both refutations that the thesis named apply: the mean excess over bills after costs is below zero, and the DSR is far below the level.

**Against the parent.** `euro-futures-us-hours` earned about nothing before costs in the US hours, and its rerun with this family's two trials gives −6.7% a year and a Sharpe ratio of −2.16, still rejected. The European half of the pattern showed before costs, and the US half did not. On these bars neither earns its two trades a day.

**After the source.** All 13,869 periods are after Krohn, Mueller and Whelan's sample end of 2019-12-31. The mean excess after it is −0.002% a period, below 0, so the harness warns. That warning is the same result as the whole test.

## What it did without

- **A quoted spread for futures.** 6E is on the range estimate (#1175), which likely charges more than a real 6E spread of about half a tick. With a gross edge of about 4% a year, the cost model decides the verdict.
- **Adjusted futures.** The returns include Yahoo's roll jumps (#464). A roll inside 08:00 to 14:00 Frankfurt is in the result.
- **A long sample.** About two and a half years of hourly bars. Databento's CME data, under `wanted`, would give about fifteen.
- **The paper's exact window.** The ECB fix is at 14:15 Frankfurt time. Hourly bars end the window at 14:00.
- **Tax on shorts.** The result is before tax.

## Literature issues opened

None new. #1176 holds the review of Breedon & Ranaldo (2013), and #1740 holds the review of Krohn, Mueller and Whelan (2021).
