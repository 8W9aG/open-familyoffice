# Gold when the real yield falls

Draw `draw-1201220519`: an explore draw for a weekly strategy in the commodities market. The draw suggested GLD, the one tradable commodity ticker that the registry has. This thesis was written before any test.

## In brief

- **Claim:** Gold gains when the real yield falls, and real yields move in long trends.
- **Rule:** Each week, hold GLD if the 10-year TIPS yield is below its level 20 days before, else bills.
- **Result:** Sharpe +0.45 against GLD's +0.49 from 2004 to 2026, with a drawdown of 39% against 46%; candidate.

## The claim

At the start of each week, hold GLD if the 10-year TIPS yield (FRED's `DFII10`) is lower than it was 20 daily bars before, which is about four weeks. Hold bills otherwise. This rule earns more after costs than holding GLD, with a smaller drawdown, because it is out of gold during the long rises in the real yield.

## The mechanism

Gold pays no coupon. So the real yield on a safe bond is the income that a holder of gold gives up. When the real yield rises, holding gold costs more, and its price falls. When the real yield falls, the price rises. Barsky, Epstein, Lafont-Mueller and Yoo (2021) find this inverse relation in annual levels, in quarterly surprises and in daily changes after 2001. They also find that it does not show up before 2001.

Their result is about the same period: gold falls in the period that the real yield rises. This thesis adds a claim that their letter doesn't make. Real yields move in long trends, because the Federal Reserve's policy moves in long cycles. So a real yield that fell over the last four weeks will probably go on falling over the next week. If so, the sign of the last four weeks' change forecasts the next week's gold return.

The traders who lose to the rule are the holders of gold who stay in it through a rise in rates, and buyers who come in late after a rate cycle has turned.

## The sources

- Barsky, R., Epstein, C., Lafont-Mueller, A. and Yoo, Y. (2021). What drives gold prices? *Chicago Fed Letter* No. 464. <https://doi.org/10.21033/cfl-2021-464>. Read in full through a web-fetch subagent. They find that a 1 percentage point rise in the long-term real rate lowers the real gold price by 13.1% in annual levels (1971–2019), and that a 1 point surprise in the 10-year real rate goes with a 3.4% fall each quarter (1971:Q1–2021:Q1). The daily regression of gold's change on the TIPS yield's change (2003–2021) has the same sign, with an R² of 0.012. The letter says that these are correlations, not proof of cause.
- Erb, C. B. and Harvey, C. R. (2013). The golden dilemma. *Financial Analysts Journal* 69(4), 10–42. NBER Working Paper 18706. Only its abstract was read. The abstract is about inflation hedging and the real price of gold, not about real rates, so this thesis doesn't rest on it.
- The 20-bar window and the weekly horizon are this thesis's own choices, and they were not tuned. The weekly horizon is the draw's.

## The exact rule

- Ticker: `GLD`, from Yahoo Finance.
- Series: `DFII10`, the market yield on 10-year Treasury inflation-indexed securities, from FRED, as known at each time (ALFRED's vintages). It starts in 2003.
- Horizon: weekly. The rule acts once each week.
- Signal: hold GLD when `DFII10 − lag(DFII10, lookback) < zero`, with `lookback: 20` and `zero: 0`.
- Sizing: GLD has the whole book when held. Otherwise the book is in bills.
- Benchmark: the default, GLD bought and held. The harness also compares GLD as the commodities market's competitor, which is the same series here.

## The result expected, and what refutes it

Expected: GLD is held about half of the weeks. The Sharpe ratio after costs is above GLD's, and the max drawdown is smaller than GLD's.

Refuted if its mean excess return over GLD after costs and tax is at or below zero, or if its deflated Sharpe ratio is below the harness's level. The relation in the letter is about the same period. So a refutation would mean that the past four weeks' change in the real yield doesn't forecast the next week. That would not mean that the relation in the letter is false.

## The result

The test: `scripts/backtest.py gold-real-yield`, on Yahoo Finance's daily bars of GLD from 2004-11-19 to 2026-12-01 (5,542 periods), trading once each week. FRED's `DFII10` was read as known at each time. Idle cash earned FRED's three-month bill rate, and UK tax applied.

**Verdict label: candidate.** The deflated Sharpe ratio is 0.997 against the level 0.95, over 1 trial. StepM doesn't reject a zero alpha at a family-wise error of 10%. The mean excess over GLD after costs and tax is −0.000268 a period.

| Metric | Strategy, net | GLD bought and held |
| --- | --- | --- |
| Total | +322.1% | +644.9% |
| A year | +6.8% | +9.5% |
| Volatility | 12.7% | 18.3% |
| Sharpe ratio | +0.58 | +0.59 |
| Max drawdown | −39.2% | −45.6% |

Mean gross exposure was 48.2%, near the half that the thesis expected. Turnover was 4.5% a rebalance. Costs, summed over the run as a share of capital, were 102.6%, and they take 39% of the Sharpe ratio before costs, over Carver's limit of a third.

**The thesis did not hold.** The rule's drawdown was smaller than GLD's, as expected. But its Sharpe ratio was not above GLD's (+0.58 against +0.59), and its mean excess over GLD after costs and tax was below zero, which is the refutation that the thesis stated. Out of gold for about half the weeks, it earned about half of gold's risk premium with about two thirds of its volatility. So the past four weeks' change in the real yield didn't pick the better weeks for gold. The same-period relation in Barsky et al. (2021) isn't tested here, and this result doesn't refute it.

## What it did without

- **Gold itself.** GLD is a fund that holds bullion, with a fee of 0.40% a year, not spot gold. Its prices start in November 2004, so the test misses 2003–2004, when `DFII10` already exists.
- **The letter's measure.** The letter's main real rate is the nominal yield minus a survey forecast of inflation. This rule uses the TIPS yield, which the letter uses only in its daily regression.
- **A survivor sample.** Yahoo Finance drops delisted funds. GLD is alive, so the warning applies in form more than in fact.
- **A search.** The 20-bar window was not tuned. A shorter or longer window, or a level of the real yield in place of its change, would each be a new trial in this family.

## Literature issues opened

- #1066: Barsky, Epstein, Lafont-Mueller & Yoo (2021), *Chicago Fed Letter* No. 464.
- Erb & Harvey (2013) has no issue: its abstract is about inflation hedging, and this thesis doesn't rest on it.

## Update, 2026-12-11: a third trial in the family

`gold-real-yield-shock-exit` (`draw-1211060659`) is the family's third trial. Over 3 trials, the DSR fell from 0.964 to 0.935, under the level 0.95. **The verdict changed from candidate to rejected.** The returns did not change. StepM and the excess after costs and tax failed before this change too.
