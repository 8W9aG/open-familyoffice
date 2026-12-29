# UK property companies while mortgage rates are not rising and their own trend is up

Draw `draw-1228013536`: an explore draw for a quarterly strategy in real estate. This thesis was written before any test.

## In brief

- **Claim:** UK property companies pay best while their own trend is up and banks do not charge more for a mortgage than six months ago.
- **Rule:** Each quarter, hold Land Securities and British Land, each only while its 252-day return is positive and the two-year mortgage rate has not risen, else bills.
- **Result:** Sharpe +0.01 against the benchmark's +0.18 from 1995 to 2026, with a drawdown of 61% against 86%; rejected.

## The claim

Hold a UK property company only while two things are true. Its price rose over the last 12 months, and UK banks do not charge more for a new mortgage than six months ago. Hold three-month Treasury bills otherwise. The rule earns a higher Sharpe ratio than the same companies held, with a much smaller drawdown.

## The mechanism

A property company borrows against its buildings, and the buildings are priced on what the next buyer can borrow. When lenders raise their rates, buyers offer less. Appraisers value the buildings only once or twice a year and lean on past sales, so the loss reaches the reported asset values over several quarters. The rate that banks quote for a two-year fixed mortgage holds both the market's path for Bank Rate and the bank's own margin. So it measures the supply of property credit better than a gilt yield does.

The rate alone is not enough. [Pierzak (2025)](../../docs/literature/reits-rising-falling-rates.md) finds that REITs did worst when yields fell in a recession. The rule needs a second signal for that state, and that page asks for a market-priced one. The share's own 12-month return is the simplest.

The ones who lose are holders who trust the reported asset value and sell late, and those who buy a falling share because rates were cut.

**The reasons for doubt.**

- The two rate rules on `VNQ` in this repository (`vnq-real-yield` and its relatives) were rejected. REITs often rise while rates rise, because growth is good. This rule sits in bills then.
- A mortgage to a household is not a loan to a company. The rate is a proxy.
- Each purchase pays the UK's stamp duty of 0.5%. A rule that trades often pays it often.

## The sources

- [Moskowitz, Ooi and Pedersen (2012)](../../docs/literature/time-series-momentum.md) is the main source: an asset's own 12-month return predicts its next month. The sample ends in 2009, and the paper was published in 2012. It tests futures, not shares, and holds for one month, not a quarter.
- [Pierzak (2025)](../../docs/literature/reits-rising-falling-rates.md): falling yields help REITs only outside recessions. It is a trade body's post on US REITs, with overlapping windows.
- [Banati et al. (2015)](../../docs/literature/reit-interest-rate-risk.md): US REITs have a positive bond beta beside a large equity beta. It tests the same month only, so it does not support a forecast.

The mechanism's step on appraisals is my own reasoning, and no source here tests it. I also know the broad history: UK property shares fell very far in 2007 to 2009, and again in 2022. So the backtest is not out of sample.

## What the dependency graph says

`LAND.L` and `BLND.L` were registered on 2026-12-27 (#4569). They have no research report, and the draw suggests no edge. The rule uses no graph edge, so it names no `edges`.

## The exact rule

- **Tickers:** `LAND.L` (Land Securities) and `BLND.L` (British Land), the two diversified UK property companies with prices here from 1993. `SGRO.L` is left out because it is now a warehouse company whose rise is known. Both were chosen in 2026, so the set is survivor-biased. The benchmark holds the same two, so it has the same bias.
- **Horizon:** quarterly, on daily bars.
- **Signal series:** `IUMBV34` from the Bank of England, the quoted rate of a two-year fixed mortgage at 75% of the home's price. It is monthly from January 1995, and is read as known at each bar.
- **Condition, for each company:** `return(price, 252) > 0`, and the rate is at or below its value 6 months before.
- **Sizing:** equal shares of the companies that pass, long only. One company alone gets the whole book. With none, bills.
- **Benchmark:** the two companies in equal shares, bought and held, and `1/N`.

The lookbacks are 12 months, from the main source, and six months, chosen before the test. No other value is tried.

## The result expected, and what refutes it

Expected: invested a third to a half of the time, out for most of 2007 to 2009 and all of 2022 to 2023, and a drawdown under half of the benchmark's.

The thesis is refuted if one of these is true:

- The net Sharpe ratio is at or below that of the two companies held.
- The deflated Sharpe ratio is below the harness's level, or StepM does not reject zero alpha.
- Among the quarters after a positive 12-month return, the companies earn no more when the mortgage rate was not rising than when it was. The rate then adds nothing to the trend.

## The result

The harness says **rejected**. It ran on 1995-10-02 to 2026-12-24, 7,977 daily periods, as the first trial of its family. The figures are in US dollars, net of costs and before UK tax. The payouts are net of the 20% that a REIT withholds.

| Metric | Strategy, net | The two companies, held |
| --- | --- | --- |
| A year | +1.5% | +3.5% |
| Volatility | 14.4% | 29.1% |
| Sharpe ratio | +0.01 | +0.18 |
| Max drawdown | -61.0% | -85.5% |

Four deciding checks failed:

- **Deflated Sharpe ratio:** 0.526 over 1 trial, against the level of 0.95.
- **StepM:** it does not reject zero alpha at a family-wise error of 10%.
- **Excess after costs and tax:** its monthly Sharpe ratio over bills is 0.04 below the benchmark's.
- **Maximum drawdown:** 61.0%, over the cap of 50%.

### What the companies earned after each state

A scratch script put each quarter in one of four states, by the signals at its start. The figures are the return over bills in the quarter that followed, in pounds, with payouts and before costs. When both companies are in one state, the quarter counts once, as their mean. The error is one standard error.

| The company's year | The mortgage rate over six months | Quarters | Over bills, a quarter |
| --- | --- | --- | --- |
| rose | not higher (held) | 44 | +0.9% ± 1.8% |
| rose | higher | 32 | +1.3% ± 2.1% |
| fell | not higher | 36 | +3.2% ± 1.9% |
| fell | higher | 30 | -0.4% ± 2.5% |

- **The rate added nothing to the trend.** After a year of gains, the companies earned a little less when the rate had not risen. The gap is far smaller than its error.
- **The best state was one that the rule sits out:** a falling share while the rate did not rise. That is a recovery, such as the second half of 2009. I found this after the test, so it is a hypothesis for a new trial, and not a result. It is also less than two standard errors from zero.

### Where the money went

- **Early 2020.** The rule held the companies in the first quarter of 2020, after a good 2019 and with the mortgage rate no higher. It lost 51% in that year, and the benchmark lost 25%, because the rule then sat in bills for the rebound. A quarterly step can't leave in the middle of a crash.
- **It did avoid the two falls that the thesis names.** It held bills in all of 2007 to 2009, and in 2022 and 2023.
- **It also missed long rises.** It held bills in 2004, 2012 and most of 2003 and 2006, when the benchmark gained 62%, 35%, 46% and 74%.
- **The costs were 31.5% of the capital,** summed over the 15 spells in the market. About 35 times the capital changed hands, half of it in purchases, so the stamp duty of 0.5% is only about 9%. The rest is commission and the estimated spread.

### After the source

The backtest is split at the end of 2009, where the sample of Moskowitz, Ooi and Pedersen (2012) ends. These ratios do not subtract the bill return. Before the split, the ratio is +0.35 against +0.31 for the benchmark. After it, it is +0.09 against +0.21. The mean excess over the benchmark is -0.020% a day on both sides. So the edge did not hold after the source.

### Whether the thesis held

**The thesis is refuted**, by all three of its conditions:

- The Sharpe ratio is below that of the companies held.
- The deflated Sharpe ratio is below 0.95, and StepM does not reject zero alpha.
- After a year of gains, the companies earned no more when the mortgage rate was not rising.

Two expectations about the holdings were right: 35% of the time in the market, and out of the two large falls. The third was wrong. The drawdown is 71% of the benchmark's, and not under half.

## What it had to do without

- **A rate for property companies.** The mortgage rate is what a household pays. A rate for loans on commercial property is under `wanted`.
- **The asset values.** The mechanism says that reported values lag, but no registered dataset has them. So the test sees only the price.
- **A universe as it was then.** The two companies were chosen in 2026. The benchmark shares this bias.
- **Known release times.** To June 2026, the time at which each month's mortgage rate became public is an estimate, the 10th of the next month.
- **An out-of-sample span.** I knew the broad history of UK property shares before I wrote the rule.

## Literature issues

None was opened. Each source has a page in `docs/literature/`. This was an unattended run with no web search, so I looked for no paper on UK property companies or on the lag of appraisals.

## Later trials

**2026-12-29:** [`uk-reits-credit-squeeze-exit-vol-target`](uk-reits-credit-squeeze-exit-vol-target.md) is trial 2 of this family. It holds the companies unless both signals are bad, at 12% volatility. With two trials, this rule's deflated Sharpe ratio is 0.341. Its verdict is still `rejected`.

**2026-12-29:** [`uk-reits-strongest-squeeze-exit-vol-target`](uk-reits-strongest-squeeze-exit-vol-target.md) is trial 3. It holds the strongest of three companies, with Segro, and keeps the exit and the volatility target of trial 2. With three trials, this rule's deflated Sharpe ratio is 0.271. Its verdict is still `rejected`.
