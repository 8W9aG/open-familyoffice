# Sell calls on stocks from May to October, keep the upside from November to April

Draw `draw-1230013104`: an explore draw for a monthly strategy in the options market. This thesis is committed before any test.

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
- **Why those numbers:** they only name the months. The count is about 175 at the start of May and 197 at the start of April. It is about 44 at the start of November and 66 at the start of October. Any two numbers inside those gaps give the same months.
- The months are the source's. No other months are tried.

### Expected result and refutation

- **Expected:** a slightly higher Sharpe ratio than the benchmark, by less than 0.1, because both holdings have a high correlation. Volatility should be near the benchmark's.
- **Refuted if** the net Sharpe ratio is at or below the benchmark's, or if the gain is only in the years before 2002.
