# Gold while Treasuries fail to hedge stocks

Draw `draw-0101083806`: an explore draw for a daily strategy in the commodities market. The draw first gave futures options, and drew again because no registered dataset prices them. It suggested AAAU, DBA, DBE, USO and DBB, with Yahoo Finance prices. This thesis was written before any test.

## In brief

- **Claim:** GLD earns more per unit of risk while stocks and Treasuries move together, because investors then need another hedge.
- **Rule:** Each day, hold GLD while the 63-day correlation of SPY and TLT is above zero, else bills.
- **Result:** Sharpe +0.09 against GLD's +0.50 from 2005 to 2026, with a drawdown of 35% against 46%; rejected.

## The claim

Hold GLD only while the daily returns of SPY and TLT have moved together over the last 63 trading days, and hold bills otherwise. A positive correlation means that Treasuries don't hedge stocks. Investors who want a hedge must then look elsewhere, and gold is the largest other one. The rule should earn a higher Sharpe ratio than GLD bought and held, with a smaller drawdown.

## The mechanism

Most balanced portfolios hold Treasuries to offset a fall in stocks. That works while growth news moves yields. When inflation, policy or fiscal news moves them, stocks and bonds fall together, and the hedge is gone. Gold has no issuer and no coupon, and it has had almost no correlation with stocks. So some of the money that hedges should move from Treasuries to gold. Large funds change their weights slowly, through committees and yearly reviews, so the buying should last for months after the correlation changes sign.

The traders who lose to the rule are the slow ones. They keep a fixed share of bonds, and buy gold only after its price has risen.

There are two reasons for doubt:

- **Real yields.** News that lifts real yields makes the correlation positive, and it also hurts gold, as in 2022. The rule then holds gold at a bad time.
- **The price may already show it.** Anyone can measure the correlation, so gold may jump at once and leave nothing for the rule.

## The sources

- **De Pessemier (2025)**, "You asked, we answered: Gold's optimal portfolio weight in a higher correlated environment?", [World Gold Council](https://www.gold.org/goldhub/gold-focus/2025/05/you-asked-we-answered-golds-optimal-portfolio-weight-higher-correlated), published on 23 May 2025. Its monthly data run from 31 January 1973 to 30 April 2025. It finds that when stocks and bonds move together, "a larger allocation to gold is required to retain the initial level of portfolio risk."
- **That is a claim about weight, not return.** The article says nothing on what gold earns in each state. The step from a larger weight to a higher return is this thesis's own. The publisher is the gold industry's trade body, which gains when people buy gold.
- [Campbell, Sunderam and Viceira](../../docs/literature/campbell-sunderam-viceira-bonds.md) show that the covariance of Treasuries with stocks changes sign over time. They test no trading rule.
- [Baur and Lucey (2010)](../../docs/literature/gold-hedge-or-safe-haven.md) find that gold hedges stocks on average.

**Hindsight.** Gold rose 26.7% in 2024 and 63.7% in 2025 (`docs/tickers/GLD.md`, `data_through` 2026-12-10). `ief-stock-bond-hedge` reported that its one-year correlation was positive from late 2022 to mid-2025. I had read both before I wrote this. So part of the good result, if there is one, was known in advance. The result before 2022 is the fairer test.

## What the dependency graph says

The latest build has no usable edge into `GLD` (`docs/tickers/GLD.md`, section 4), and the draw suggested none. This thesis uses no edge.

## The exact rule

- **Ticker:** GLD. The rule reads SPY and TLT and never trades them. The benchmark is GLD bought and held.
- **When it acts:** each trading day, at the close.
- **Signal:** the grammar has no correlation operator. The volatility of SPY × TLT is larger than that of SPY ÷ TLT when the covariance of their daily changes is above zero. SPY × TLT is written as `ratio(SPY, ratio(1, TLT))`, as in `ief-stock-bond-hedge`.
- **Position:** all of the book in GLD while the signal holds, and bills otherwise.
- **Window:** 63 trading days, about a quarter. `ief-stock-bond-hedge` used 252 and turned about a year late. `vnq-tlt-while-treasuries-hedge` used 63. I chose it before the test and try no other value.

This is the first trial of a new family.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above GLD's own from 2005 to 2026, and a smaller largest fall. The rule should miss most of gold's fall from 2011 to 2015, when Treasuries mostly hedged stocks. It should also miss much of the rise from 2008 to 2011, and that is the main risk to it.

Refuted if any of these holds:

- The net Sharpe ratio is not above that of GLD bought and held.
- The largest fall is not smaller.
- GLD's mean daily return while the signal holds is not above its mean on the other days.
- The harness's verdict is `rejected`.

## The test

`uv run python scripts/backtest.py gold-while-bonds-fail-to-hedge`, on 2027-01-01. It ran on daily bars from 2005-02-23 to 2026-12-31 (5,499 days), as the first trial of a new family.

## The result

**Verdict: `rejected`.** The deflated Sharpe ratio is 0.667 over 1 trial, below the level of 0.95. StepM does not reject a zero alpha. The excess over GLD after costs and tax also failed.

| | The rule, net | GLD bought and held |
| --- | --- | --- |
| Return a year | +2.3% | +9.7% |
| Volatility | 9.7% | 18.4% |
| Sharpe ratio | +0.09 | +0.50 |
| Max drawdown | −34.9% | −45.6% |

The rule held gold on 24% of the days, in 38 spells, and half of the spells lasted 9 days or fewer. Costs took 12.0% of capital in total. That is 17% of its Sharpe ratio before costs, so costs aren't the reason that it failed.

**The signal did not choose better days.** This table gives GLD's return over bills, before costs, on the days when the rule held it and on the other days. The ± is one standard error.

| Days | Held: mean a day | Not held: mean a day | Share held |
| --- | --- | --- | --- |
| All | +0.023% ± 0.034% | +0.040% ± 0.018% | 24% |
| Before 2022 | −0.015% ± 0.051% | +0.041% ± 0.019% | 12% |
| From 2022 | +0.046% ± 0.045% | +0.038% ± 0.055% | 67% |

No gap between the two columns is large next to its error. So gold earned about the same in both states, and the rule gave up three quarters of it. Against random choices of the same share of days, the rule was at the 17th percentile (p = 0.83).

**Did the thesis hold?** No. Three of its four tests refute it:

- The Sharpe ratio is below GLD's.
- GLD's mean return was lower on the days held, not higher.
- The verdict is `rejected`.
- The largest fall was smaller, as expected. But the rule was in bills for three quarters of the time, so that says little.

**Where it went wrong:**

- **It missed the rise of 2008 to 2012.** The correlation stayed below zero for those five years, and gold rose in each of them. The thesis named this as the main risk.
- **It held gold in part of each fall.** In 2013 it held gold on 20% of the days and lost 7.9%. In 2026 it held gold on 86% of the days and lost 20.6%, against GLD's loss of 17.5%.
- **It did well only from 2023 to 2025.** It earned 17.6%, 24.3% and 43.7%. I knew of that rise before the test, and GLD itself earned more in two of those three years.

**After the source.** In the 420 days after De Pessemier's data end, the Sharpe ratio was −0.01 against GLD's +0.32. So the rule did not work after the source either, although that span is short.

**What it means.** De Pessemier's claim is about the weight that keeps a portfolio's risk level, and this test does not contradict it. The step that failed is this thesis's own: that the need for a hedge raises gold's return afterwards. One possible reason, which this test does not check, is the cause of the correlation. News of higher real yields makes stocks and bonds fall together, and it may hurt gold too.

## What it had to do without

- **A long history.** GLD starts in November 2004, and the correlation was mostly below zero until 2021. The long positive spell before 2000 is not in the sample. The London gold price from 1968 would add it, and it is under `wanted`.
- **A correlation operator.** The rule reads only the sign of the correlation, not its size.
- **The cause of the correlation.** The rule can't tell inflation news from news of real yields.

A revision could ask for a falling real yield too. That would be a second trial in this family, and `gold-real-yield` already tests the real yield alone.

## Literature issues

- #5197: De Pessemier (2025), *Gold's optimal portfolio weight in a higher correlated environment?*
