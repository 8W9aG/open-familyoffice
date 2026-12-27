# Currency value: hold the currency that has fallen most over five years

Draw `draw-1202034516`: an explore draw for a quarterly strategy in the fx market. This thesis was written before any test.

## In brief

- **Claim:** A currency that has fallen a long way over five years tends to recover, and one that has risen a long way gives some back.
- **Rule:** Each quarter, hold EURUSD and USDJPY long if the base currency fell over five years, else short.
- **Result:** Sharpe -0.18 against buy and hold's +0.21 from 2001 to 2026, with a drawdown of 34% against 22%; rejected.

## The claim

A currency that has fallen a long way over five years tends to recover over the next quarters, and one that has risen a long way tends to give some back. So at the start of each quarter, hold EURUSD and USDJPY each long if its base currency fell against its quote over the last five years, and short if it rose. The book earns a positive return after costs and carry.

## The mechanism

Over years, exchange rates revert toward purchasing power parity: a currency that buys too little abroad draws exports and capital, which lift it, and the reverse. Asness, Moskowitz and Pedersen find a value premium in currencies that correlates with value in other asset classes, so part of it may be pay for a shared risk. The ones who lose are those who chase a currency's long trend past its fair value.

## The sources

- Asness, C. S., Moskowitz, T. J. and Pedersen, L. H. (2013). Value and momentum everywhere. *Journal of Finance* 68(3), 929–985. Reviewed in `docs/literature/value-momentum-everywhere.md`. Their currency value is the five-year spot change less the change in relative CPI, "the 5-year change in purchasing power parity", on 10 currencies from 1979. Their Table I gives it a Sharpe ratio of 0.44, gross of costs.

## The exact rule

- Tickers: EURUSD and USDJPY, the only tradable FX pairs in the registry. Each earns its two currencies' short-rate gap as carry (#1081).
- Horizon: quarterly.
- Score: `difference(value(zero), return(price, window))`, minus the five-year return, with `window: 1260` daily bars and `zero: 0`. Long when it is above zero and short when below (`side: sign`), in equal shares, gross 1.
- Benchmark: the default, 1/N of the two held long.

This uses the nominal change, not AMP's real one. Each ticker's score reads only its own price and shared series, so it can't subtract its own pair's two CPIs (#1188). How much the inflation gaps would change the signal wasn't measured. Japan's inflation has run below the US's for most of the sample, so the nominal change overstates how much the yen gained in real terms.

## The result expected, and what refutes it

Expected: a small positive return after costs, with a Sharpe ratio below the paper's 0.44, since two pairs are far fewer than ten.

Refuted if the mean return after costs is at or below zero, or the deflated Sharpe ratio is below the harness's level.

## The result

The test: `scripts/backtest.py fx-five-year-value`, on Yahoo's daily FX from 1996-11-01 to 2026-12-02 (7,803 periods), with idle cash at the three-month bill rate, each pair's carry from FRED (#1081, #1130), and UK tax. The score needs five years of prices, so the book trades from about 2001.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.744 against the level 0.95. These figures are from a rerun after #1198 gave EURUSD and USDJPY quoted spreads of 1 bp. The first run, on estimated spreads, gave a DSR of 0.740 and costs of 14.2% of capital.

| Metric | Strategy, net | Buy and hold of the two, with carry |
| --- | --- | --- |
| Total | +22.4% | +208.0% |
| A year | +0.7% | +3.8% |
| Volatility | 9.1% | 7.5% |
| Sharpe ratio | +0.12 | +0.54 |
| Max drawdown | −39.6% | −23.5% |

Mean gross exposure was 83.5%. Costs came to 13.6% of capital, within the trading-speed limit of a third of the Sharpe ratio. Most of that is likely the stock venue's per-share fee, which the harness charges on FX fills too (#1189). USDJPY had no carry in 181 of its 6,533 held periods, before the yen rate's data starts in 2002.

**The thesis did not hold.** The mean return after costs is positive, +0.7% a year, but below the bill rate, and the deflated Sharpe ratio is under the level, a stated refutation. Holding both pairs long, and earning their carry, did much better. Which pair and side lost most wasn't measured.

## What it did without

- **The real exchange rate.** It uses the nominal five-year change. A rule can't read its own pair's two CPIs (#1188).
- **A cross-section.** Two pairs, against the paper's ten currencies.
- **Yen carry before 2002.** The yen rate's data start in April 2002.

## Literature issues opened

None. Its source is reviewed already (`docs/literature/value-momentum-everywhere.md`).

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +0.03% | +0.03% |
| Sharpe ratio, net | -0.177 | -0.177 |
| Maximum drawdown | -33.8% | -33.9% |
| Costs, of capital | 2.6% | 2.6% |
| Deflated Sharpe ratio | 0.014 | 0.014 |

The verdict does not change.
