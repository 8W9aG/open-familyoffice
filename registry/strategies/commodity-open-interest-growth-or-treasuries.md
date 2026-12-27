# Commodity ETFs or Treasuries, by the growth of futures open interest

Draw `draw-1223230310`: revise `commodity-open-interest-growth`, commodities, quarterly.

## In brief

- **Claim:** Commodities earn more, and Treasuries less, after the open interest of commodity futures has grown faster than usual.
- **Rule:** Each quarter, hold DBA, DBE, DBB and SLV in equal shares while the 52-report growth of open interest in eight commodity futures is above its five-year mean, else IEF.
- **Result:** Sharpe +0.37 against the benchmark's +0.20 from 2004 to 2026, with a drawdown of 42% against 50%; candidate.

## Thesis

**Claim.** Commodities earn more, and Treasuries earn less, after the open interest of commodity futures has grown faster than usual. So a book that holds commodity ETFs while that growth is above its five-year mean, and 7–10 year Treasuries while it is not, earns a higher Sharpe ratio than the five funds in equal shares.

**What failed in the parent.** `commodity-open-interest-growth` held four commodity ETFs while the growth was high, and bills while it was not. Its Sharpe ratio was +0.36 against the benchmark's +0.30, but it was rejected for three reasons: a deflated Sharpe ratio just under 0.95, no significant alpha, and no excess over the benchmark. It was in the market only 44% of the time, so for more than half of the test the signal earned the bill rate. This revision keeps the predictor, its window, its history and the commodity funds unchanged. It changes only what the book holds when the predictor is low.

**Mechanism.** Hong and Yogo read a rise in open interest as news of more economic activity that prices have not yet taken in, because the speculators who would trade on it have limited capital. More activity means higher commodity prices, and also higher inflation and higher interest rates, which lower the price of a bond. When open interest grows slower than usual, the news is of less activity, lower inflation and lower rates, which raise the price of a bond. So the quarters in which the parent sat in bills should be the better quarters for Treasuries. The losers are the bond holders who sell too early in a slowdown, and the commodity holders who stay in it. The main risk is a rise in rates while open interest falls, as when a central bank tightens and hedgers cut their positions at the same time.

**Sources.**

- Hong, H. and Yogo, M. (2012), "What does futures market interest tell us about the macroeconomy and asset prices?", *Journal of Financial Economics* 105(3), 473–490 (#1792). Its commodity sample ends on 31 December 2008, as the parent's write-up states, and it was published in 2012. The parent quotes its result on commodity returns.
- The paper's claim on bonds is from memory: its abstract says that commodity market interest also predicts bond returns and the short rate. This run was unattended and read no web page, so I did not check the wording, the sign or the size. The sign that this rule uses, low interest before high bond returns, follows from the mechanism above.

The backtest is split at 2008-12-31, the source's sample end.

**What was already known.** I read the parent's result before I wrote this, so its commodity leg is not a fresh test: only the Treasury leg is new. I also know that Treasuries did well in 2008, 2011, 2014 and 2019 and badly in 2022. I have not looked at which of those quarters the predictor puts in Treasuries. The family now has two trials, and the deflated Sharpe ratio counts both.

**The dependency graph.** The graph reads only series with a `value` field, so no Commitments of Traders report is in it (`docs/tickers/COT-CL.md`). The rule uses no edge. None of the five funds has a ticker report.

**Rule.** At the start of each quarter:

- Read the open interest, in contracts, of eight futures in the CFTC's legacy report (`cftc-cot`), each report only from its release. Take each one's growth over 52 reports. Average the growths inside metals (GC, SI, HG) and inside grains (ZC, ZW, ZS), and add the two averages to energy (CL) and livestock (LE).
- While that sum is above its mean of the last 260 reports, hold DBA, DBE, DBB and SLV in equal shares. Otherwise hold IEF with the full book.
- `year: 52`, `history: 260` and `three: 3` are the parent's. `one: 1` only names which fund a condition speaks of. No parameter was tuned.
- The benchmark is the five funds in equal shares.

**Expected result.** A net Sharpe ratio above the benchmark's and above the parent's +0.36, with a drawdown no larger than the parent's 32%.

**Refuted if** any of these holds:

- The net Sharpe ratio is not above the benchmark's, or not above the parent's over the same dates.
- IEF's mean excess over bills is no higher in the quarters when the predictor is low than in those when it is high. Then the Treasury leg earns only the usual premium of a bond, and the predictor says nothing about bonds.
- The mean excess over the benchmark after 31 December 2008 is not above 0.

## Result

`uv run python scripts/backtest.py commodity-open-interest-growth-or-treasuries --family` ran the spec over 2004-01-05 to 2026-12-22 (5,779 daily bars). The record is `backtests/commodity-open-interest-growth-or-treasuries.json`. The verdict is **candidate**, but the thesis did not hold.

| | Strategy, net | The five funds in equal shares, reset each quarter |
| --- | ---: | ---: |
| Return a year | +5.8% | +3.7% |
| Volatility | 12.2% | 14.0% |
| Sharpe ratio | +0.37 | +0.20 |
| Largest loss | −41.9% | −49.7% |

- The deflated Sharpe ratio is 0.959 over the family's two trials, just above the level of 0.95.
- Two checks stop it from being a paper trade. StepM does not reject a zero alpha. The excess after costs and tax is not above the benchmark's (one-sided p 0.50).
- Costs took 5% of the Sharpe ratio before costs.
- The parent was rerun in the same command, because its record now counts two trials. It stays rejected, with a deflated Sharpe ratio of 0.936.

**The first 30 months are bills.** The predictor was high at the start of each quarter from January 2004 to April 2006, and none of the four commodity funds was listed at those times. So the rule stood in bills until 5 July 2006, while the benchmark held mostly IEF.

**After the source.** Split at the source's sample end, 2008-12-31:

| | To December 2008 | After it |
| --- | ---: | ---: |
| Sharpe ratio, net | +0.78 | +0.43 |
| The benchmark's Sharpe ratio | +0.02 | +0.43 |
| Mean excess over the benchmark, a day | +0.041% | −0.002% |

The whole lead over the benchmark comes from before 2009.

**The three tests of the thesis.**

1. **The Sharpe ratio: passed.** It is above the benchmark's. From July 2006, over the parent's dates, it is +0.40 against the parent's +0.36. The largest loss did not meet the expected result: it is 42%, against the parent's 32%.
2. **Treasuries when the predictor is low: no evidence.** The next table shows it. The gap has the expected sign over the whole test, but it is a sixth of its standard error. After 2008 its sign is the wrong one. The letter of the test is met, and its purpose is not.
3. **The excess after 2008: failed.** It is not above 0, which refutes the thesis.

The table gives the mean return over bills in a quarter, before costs, from July 2006. The last column is the difference, with its standard error.

| | Predictor low | Predictor high | Difference |
| --- | ---: | ---: | ---: |
| IEF | +0.49% (46 quarters) | +0.37% (36 quarters) | +0.13 ± 0.82 points |
| IEF, from 2009 | −0.01% (40) | +0.39% (32) | −0.41 ± 0.85 points |
| Four commodity funds | −0.09% (46) | +2.73% (36) | −2.83 ± 2.17 points |
| Four commodity funds, from 2009 | +0.40% (40) | +2.59% (32) | −2.19 ± 2.18 points |

These numbers were worked out after the backtest, from the same prices and the parent's recorded spells. A separate count of the predictor from the reports agrees with the parent's gate in all 82 quarters.

**What it held.** The totals of the funds are before costs and tax.

| Held | From | To | Strategy, net | Four commodity funds | IEF |
| --- | --- | --- | ---: | ---: | ---: |
| Commodities | 2006-07 | 2007-06 | +18.0% | +19.2% | +5.8% |
| IEF | 2007-07 | 2009-12 | +19.0% | +13.0% | +21.4% |
| Commodities | 2010-01 | 2011-03 | +38.2% | +38.8% | +8.9% |
| IEF | 2011-04 | 2012-09 | +19.6% | −10.8% | +20.8% |
| Commodities | 2012-10 | 2013-03 | −10.9% | −10.6% | −0.2% |
| IEF | 2013-04 | 2015-12 | +2.9% | −42.2% | +4.0% |
| Commodities | 2016-01 | 2018-09 | +22.5% | +23.6% | +0.0% |
| IEF | 2018-10 | 2019-12 | +12.2% | −0.5% | +13.0% |
| Commodities | 2020-01 | 2020-03 | −26.9% | −27.0% | +10.4% |
| IEF | 2020-04 | 2021-03 | −7.1% | +60.6% | −6.1% |
| Commodities | 2021-04 | 2021-06 | +7.9% | +8.8% | +1.9% |
| IEF | 2021-07 | 2023-03 | −12.0% | +11.8% | −11.3% |
| Commodities | 2023-04 | 2026-03 | +85.7% | +89.3% | +6.3% |
| IEF | 2026-04 | 2026-12 | −2.8% | −11.7% | −2.2% |

- **The Treasury leg earned a bond's usual premium, not a reward for timing.** It paid well in 2007 to 2012 and in 2019, when rates fell, and lost in 2020 to 2023, when they rose. The predictor did not tell the two apart.
- **2020 to 2023 caused the largest loss.** The rule held commodities in the first quarter of 2020, when they fell 27%, and Treasuries in the year after, when commodities rose 61%. Then it held Treasuries for most of the rise in rates. The loss ran from September 2019 to October 2022.
- **One spell made about half of the growth.** The commodity spell from April 2023 to March 2026 gave 48% of the strategy's total log return.

The candidate label rests on a deflated Sharpe ratio that is 0.009 above its level. The rule is a mix of two assets that each earned a premium, and this test gives no evidence that the choice between them adds to it after 2008.

**Note (2026-12-26, #4282):** The old exposure null shifted an almost constant gross exposure, so it only said whether the rule beat its benchmark's mean (p = 0.001). Circular shifts of the weights put the rule's timing at the 86th percentile (p = 0.144). So the pool-candidate check changes from pass to fail. The verdict stays `candidate`.

## What it did without

- **Eight futures, not a broad cross-section,** and contracts, not dollars, as in the parent. Both datasets that would fix this are under `wanted`.
- **The source's own bond result.** The rule's sign for bonds comes from the mechanism, not from a checked passage of the paper. The review in #1792 should record that sign and its size.
- **Commodity funds before 2006.** The predictor was high from 2004 to 2006, and the test could not hold a commodity fund then.

**What a revision could try,** as a new trial in this family: hold commodity futures in place of the funds, to test the commodity leg from 2004. The Treasury leg gives no reason for another trial.

## Literature

Hong and Yogo (2012) is in issue #1792. This unattended run read no outside source, and no new literature issue was opened.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `DBA`, `DBB` and `DBE`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 they now pay 4 bp (`DBA`), 5 bp (`DBB`), 24 bp (`DBE`). Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | candidate | candidate |
| Return a year, net | +5.79% | +5.80% |
| Sharpe ratio, net | +0.368 | +0.370 |
| Maximum drawdown | -41.9% | -41.9% |
| Costs, of capital | 16.9% | 15.7% |
| Deflated Sharpe ratio | 0.959 | 0.959 |

The verdict does not change.
