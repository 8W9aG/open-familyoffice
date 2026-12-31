# Currency value as a dollar-neutral sort: the cheapest two G10 currencies against the dearest two

Draw `draw-1211035304`: a revise draw for a quarterly strategy in the fx market, on `fx-five-year-value`. This unit is a new trial in the family `fx-five-year-value`, whose seven members are all rejected. This thesis was written before any test.

## In brief

- **Claim:** The G10 currencies that fell most against the dollar over five years beat those that rose most over the next quarter.
- **Rule:** Each quarter, hold the two of seven dollar-quoted G10 currencies with the largest five-year fall long and the two with the largest rise short.
- **Result:** Sharpe +0.32 and +2.9% a year, against bills' +1.5% a year, from 2008 to 2026, with a drawdown of 10%; rejected.

## The claim

Across seven G10 currencies, each quoted in US dollars, the two whose dollar price fell most over five years beat the two whose price rose most over the next quarter. So at the start of each quarter, hold the two cheapest long and the two dearest short. This dollar-neutral book earns more than bills after costs and carry.

## What failed before, and what this changes

Every earlier member makes a time-series bet on each pair: long or short on the sign of the pair's own five-year change, with or without a band, a carry filter, a momentum filter or CPI deflation (`fx-five-year-value`, `fx-g10-value-band`, `fx-g10-value-carry-agree`, and the four EURUSD members). Such a book holds a net dollar position most of the time. When the dollar rose for years, as it did from 2011 to 2022, the book stayed short the dollar against currencies that kept falling. So the dollar's trend, not relative value, set most of the result.

Asness, Moskowitz and Pedersen's currency value is a cross-sectional factor. It ranks currencies against each other, and holds the cheap ones long and the dear ones short with zero net weight. This unit uses that form. Each currency is quoted in dollars (EURUSD, GBPUSD, AUDUSD, NZDUSD, JPYUSD, CADUSD, CHFUSD), so a rank compares currencies, and two long legs and two short legs of equal weight cancel the dollar. The related `fx-g10-value-momentum` (not in this family) ranked pairs in mixed quotes, with USDJPY, USDCAD and USDCHF beside EURUSD, so its rank compared the dollar against some currencies and the currencies against the dollar. It also mixed in momentum. A pure value sort in one quote has not been tried.

## The mechanism

Over years, real exchange rates revert toward purchasing power parity. A currency that buys too little abroad draws exports and capital, which lift it, and the reverse. A sort keeps that relative pull and removes the dollar's own trend, which no relative-value force sets. AMP find that currency value correlates with value in other classes and loads negatively on funding liquidity, so part of its return may be pay for a shared risk that appears in a liquidity crisis. The ones who lose are those who chase a currency's long trend past its fair value, and hedgers who must hold a currency whatever its price.

## The sources

- Asness, C. S., Moskowitz, T. J. and Pedersen, L. H. (2013). Value and momentum everywhere. *Journal of Finance* 68(3), 929–985. Reviewed in `docs/literature/value-momentum-everywhere.md`. Their currency value is the five-year change in purchasing power parity on 10 currencies from 1979. Their Table I gives the currency value factor a Sharpe ratio of 0.44, gross of costs. The sample ends in July 2011 (sample end 2011-07-31), and the paper was published in 2013, as the review gives them.

## What the dependency graph says

None of the seven tickers has a research report in `docs/tickers/`, and the graph's edges are not in this checkout. The rule uses no edge from the graph.

## The exact rule

- Tickers: EURUSD, GBPUSD, AUDUSD, NZDUSD, JPYUSD, CADUSD and CHFUSD, each the price of one currency in dollars. Each earns or pays its two currencies' short-rate gap as carry (#1081, #1415).
- Horizon: quarterly.
- Score: `difference(value(zero), return(price, window))`, minus the five-year spot return, with `window: 1260` daily bars and `zero: 0`. The cheapest currency has the highest score.
- Sizing: `weights: equal`, `side: long_short`, `top: holdings` with `holdings: 2`. The two highest scores are held long and the two lowest short, at equal weights.
- Benchmark: cash, three-month bills.

It uses the nominal change, not AMP's real one, because a rule can't read a CPI bound to each ticker. Low-inflation currencies (the yen and the franc) look dearer in nominal terms than in real terms, so the book leans short of them. Those are also the low-rate currencies, so the nominal sort leans toward carry. The write-up reports the carry earned.

## The result expected, and what refutes it

Expected: a small positive excess return over bills after costs, with a Sharpe ratio well below the paper's 0.44: seven currencies are fewer than ten, the change is nominal, and the span after 2011 is out of sample.

Refuted if the mean return after costs is at or below the bill rate, or the deflated Sharpe ratio is below the harness's level.

## The result

The test: `scripts/backtest.py fx-g10-value-sort`, on Yahoo's daily FX, with each pair's OECD three-month short-rate gap as carry (#1081, #1415), quoted spreads of 1 bp, idle cash at the three-month bill rate, and UK tax. The score needs five years of prices for all seven currencies, so the book trades from 2008-10-02 to 2026-12-10 (4,738 periods).

**Verdict label: rejected.** The deflated Sharpe ratio is 0.561 against the level 0.95, over the family's 8 trials. StepM does not reject a zero alpha at a family-wise error of 10%.

| Metric | Strategy, net | Bills |
| --- | --- | --- |
| Total | +67.9% | +30.1% |
| A year | +2.9% | +1.5% |
| Volatility | 5.7% | 0.1% |
| Sharpe ratio | +0.28 | — |
| Max drawdown | −9.5% | 0.0% |

Mean gross exposure was 99.6%, and costs came to 1.6% of capital, 2% of the Sharpe ratio before costs. Its beta to the stock market is 0.01, and the Fama–French five factors with momentum explain 1% of its variance. The dollar-neutral form did what it was meant to do. The book's drawdown is a quarter of `fx-five-year-value`'s, and it has the highest Sharpe ratio of the family's eight trials.

**After the source.** In the 737 periods to AMP's sample end, 2011-07-31, the mean excess over bills was about 0.027% a period, near 7% a year. In the 4,001 periods after it, the mean excess was about 0.002% a period, near 0.6% a year. So most of the excess came in the three years before the paper's sample end, and little of the edge held after it.

**The thesis did not hold.** The mean return after costs is above the bill rate, but the deflated Sharpe ratio is under the level, a stated refutation. Which currencies the legs held most, and how much of the return was carry and how much spot, were not measured. The nominal sort's lean against the yen and the franc, the low-rate currencies, makes part of the return carry.

The family rerun gave each earlier member's record 8 trials. No member's verdict changed.

## What it did without

- **The real exchange rate.** It uses the nominal five-year change. A rule can't read a CPI bound to each ticker, so the rank can't deflate by each currency's inflation. This is the main gap against AMP's measure. It is recorded under `wanted`.
- **Three of the ten currencies.** It has seven G10 currencies, not the paper's ten. SEK, NOK and DKK are not registered.
- **The years before 2008.** Five years of prices for all seven currencies are needed first.

## Literature issues opened

None. Its source is reviewed already (`docs/literature/value-momentum-everywhere.md`).

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +2.94% | +2.93% |
| Sharpe ratio, net | +0.330 | +0.328 |
| Maximum drawdown | -9.5% | -9.5% |
| Costs, of capital | 1.7% | 1.9% |
| Deflated Sharpe ratio | 0.518 | 0.515 |

The verdict does not change.
