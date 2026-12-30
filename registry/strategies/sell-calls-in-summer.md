# Sell calls on stocks from May to October, keep the upside from November to April

Draw `draw-1230013104`: an explore draw for a monthly strategy in the options market. This thesis is committed before any test.

## In brief

- **Claim:** Selling a call on the S&P 500 only from May to October, when stocks are said to drift less, beats selling it on half the position all year.
- **Rule:** Hold `CBOE-BXM` from May to October and `SPY` from November to April.
- **Result:** Sharpe +0.50 against +0.50 for the two held in equal shares, from 1993 to 2026, with a drawdown of 49.2% against 47.8%; candidate.

## Pre-test thesis

### Claim

The S&P 500 with a one-month at-the-money call sold on it (`CBOE-BXM`) from May to October, and the S&P 500 alone (`SPY`) from November to April, earns a higher Sharpe ratio after costs than the two held in equal shares all year.

### Mechanism

Bouman and Jacobsen (2002) report that stock returns are lower from May to October than from November to April in most of the countries that they study. They call it the Halloween indicator.

A covered call gives up the index's gains above the strike and gets the option's premium in return. That trade is good when stocks drift little, and poor when they rise strongly. If the option's price doesn't allow for the season, the call sold in the summer half is too dear for the drift that follows. The call sold in the winter half is too cheap.

The buyer of the summer call loses: they pay for a rise that comes less often in those months. The rule never leaves the stock market, so it doesn't give up the dividend or the whole equity premium, as "sell in May" does.

The weak points are known before the test:

- A covered call keeps almost all of a crash. Several large falls came from August to October, so the premium must pay for them.
- The seasonal has been public since 2002, so it may be gone.
- The season has only two switches a year, so there are few independent bets.

### Sources

- **Main source:** Sven Bouman and Ben Jacobsen (2002), "The Halloween Indicator, 'Sell in May and Go Away': Another Puzzle", *American Economic Review* 92(5). It tests stocks against bills, not options. **Published:** 2002. **Sample end:** not given here, because the paper's page could not be read in this run, and no date is guessed. So the split is at the publication year.
- **Covered calls:** [Covered Calls Uncovered](../../docs/literature/covered-calls-uncovered.md) splits a covered call's return into its equity part and its short-volatility part.

A web search on 2026-12-30 found no study that sells calls by this season.

### Dependency graph

The thesis uses no graph edge. `registry/graphs/suggested-edges.json` has no edge onto an option index, and neither `SPY` nor `CBOE-BXM` has a ticker report.

### Rule and parameters

- **Tickers:** `CBOE-BXM` and `SPY`. The benchmark is the default: the two held in equal shares.
- **Signal:** the weekdays left to NYSE's last session of the year (`macro-calendar`, `market.ahead`, field `year_end`), known in advance.
- **Decision:** at the first tick of each month, hold `CBOE-BXM` when that count is above `55` and at or below `185`. Hold `SPY` otherwise.
- **Why those numbers:** they only name the months. In the first five days of a month, from 1986 to 2027, the count is 192 to 196 in April, 170 to 175 in May, 61 to 65 in October and 40 to 44 in November. Any two numbers inside those gaps give the same months.
- The months are the source's. No other months are tried.

### Expected result and refutation

- **Expected:** a slightly higher Sharpe ratio than the benchmark, by less than 0.1, because both holdings have a high correlation. Volatility should be near the benchmark's.
- **Refuted if** the net Sharpe ratio is at or below the benchmark's, or if the gain is only in the years before 2002.

## Test and result

`uv run python scripts/backtest.py sell-calls-in-summer` ran from 2 February 1993 to 29 December 2026 (8,535 trading days, 407 months), after UK tax, roll costs and switch spreads. The benchmark is the two tickers in equal shares, reset each month. The verdict is **candidate**.

| Metric | `sell-calls-in-summer` (net) | Equal shares |
| --- | --- | --- |
| Total return | +1,902.0% | +1,771.5% |
| Return a year | +9.2% | +9.0% |
| Volatility | 16.9% | 16.4% |
| Sharpe ratio (over bills) | +0.504 | +0.501 |
| Maximum drawdown | -49.2% | -47.8% |

**The thesis did not hold.** The full-sample Sharpe ratios differ by 0.003. On monthly returns the rule's is 0.051 below the benchmark's (one-sided p = 0.95). After 2002 it is +0.69 against +0.70. The slightly higher return came with slightly more volatility.

The word "candidate" gives the rule little credit. The deflated Sharpe ratio passes (0.998 over 1 trial) because the rule holds US stocks at all times, and stocks rose. `StepM`, `excess after costs and tax` and `pool candidate` all fail. The alpha over five factors and momentum is -0.8% a year, with a standard error of 0.8%.

### The first nine years are not a test

`CBOE-BXM`'s free history starts on 22 March 2002. Before that day the rule held `SPY` in every month, and so did the benchmark. So the test of the claim has 25 summers, from 2002 to 2026, and not 34. The refutation test on "the years before 2002" can't be applied.

### The seasonal gap itself

This check was made after the backtest, on month-end closes with dividends and before costs, from April 2002 to December 2026. The gap is the mean monthly return of `CBOE-BXM` less that of `SPY`.

| Months | `SPY` a month | `CBOE-BXM` a month | Gap | t |
| --- | --- | --- | --- | --- |
| May to October (150) | +0.69% | +0.43% | -0.27% | -1.65 |
| November to April (147) | +1.05% | +0.66% | -0.40% | -2.04 |

- **The season has the right sign, and it is too small to tell from chance.** Selling the call cost 0.13 percentage points a month less in summer than in winter (t = 0.53). The difference was 0.19 points to 2014 and 0.07 points from 2015.
- **The summer call was not too dear.** It lost to `SPY` in summer as well. From 2015, `SPY` rose more in summer (+1.18% a month) than in winter (+1.06%), so the seasonal in stocks was absent in those years.
- **The right half beat the wrong half.** Before costs, the rule returned 8.3% a year. Its mirror, with calls sold in winter, returned 7.5%. But `SPY` alone returned 9.8%, with a higher ratio of return to volatility than either.

No other months were tried, and none should be picked from this table: that would be a split found after the test.

## What the unit had to do without

- **The source's sample end.** The paper's page could not be read in this run, so the split is at the end of 2002, the year of publication.
- **Nine summers of `CBOE-BXM`,** as above. The spec lists them under `wanted`.
- **The spread of each day.** The harness charges one mean spread and one mean roll cost for all years. The rule switches twice a year, so this matters little.

## Literature issues

- Issue #4936 tracks Bouman and Jacobsen (2002).
- `docs/literature/covered-calls-uncovered.md` already reviews the covered-call source.
