# Each G10 dollar pair held on the side whose daily returns skew negative

Draw `draw-1209072909`: an explore draw for a daily strategy in the FX market. This thesis is committed before any test.

## In brief

- **Claim:** The side of a G10 dollar pair whose daily returns skew negative earns a crash-risk premium.
- **Rule:** Each day, hold each of seven G10 pairs long when its 252-day skewness is below 0 and short when above, weighted by inverse 63-day volatility.
- **Result:** Sharpe -0.87 and -4.4% a year, against bills' +2.2% a year, from 1997 to 2026, with a drawdown of 79%; rejected.

## The claim

Each day, hold each of the seven G10 US dollar pairs (`EURUSD`, `USDJPY`, `GBPUSD`, `AUDUSD`, `NZDUSD`, `USDCAD`, `USDCHF`) on the side whose daily returns over the last year skew negative. A pair whose 252-day skewness is below 0 is held long, and a pair whose skewness is above 0 is held short, so the book always holds the crash-prone side. Weights are inverse to 63-day volatility, at unit gross. Over the sample, the book should earn more than three-month bills after spreads, with carry included.

## The mechanism

A currency that falls in sudden, large steps and rises in small ones has negatively skewed returns. Investors who fear a crash ask a premium to hold it: a long position there sells crash insurance. The best-known case is the carry trade, whose high-rate currencies fall fast when funding dries up ("going up by the stairs and down by the elevator"). The side that holds the negative skew should earn that premium over time, and pay for it in the crashes. Who loses to it: hedgers and risk-averse holders who pay to be on the positively skewed side, such as investors who buy the yen or the franc as a haven.

The rule reads skewness, not the rate differential, so it is not the same trade as `g10-fx-carry`. When skew and carry agree, it repeats carry; when they don't, it tests skew alone.

## The sources

- Brunnermeier, M. K., Nagel, S. and Pedersen, L. H. (2008). Carry trades and currency crashes. *NBER Macroeconomics Annual* 23. NBER working paper w14473. Its page did not answer when fetched for this thesis, so neither its sample end nor its publication day is used here (open issue #1612 will review it).
- Rafferty, B. (2012). Currency returns, skewness and crash risk. SSRN 2022920. Its page refused the fetch (HTTP 403), so its rule and dates are not read here. A literature issue is opened for it.
- The two sources are the motivation only. No dates were read, so the spec has no `source` and no after-source split.
- Fernandez-Perez, Frijns, Fuertes and Miffre (2018) give the same signal for commodities (`commodity-etf-skewness`, issue #2030). Their 252-day window of daily returns is taken here, untuned.

## The exact rule

- Tickers: the seven G10 dollar pairs above, Yahoo daily closes, each earning its OECD three-month carry (#1081).
- Horizon: `daily`.
- Parameters: `zero: 0`, `window: 252`, `vol: 63`.
- Score: `0 − skewness(price, 252)`.
- Sizing: `weights: inverse_volatility` over 63 bars, `side: sign`, gross 1.
- Benchmark: `cash`.

## The result expected, and what refutes it

Expected: a small positive return over bills, Sharpe about 0.2 to 0.4, with drawdowns in the 2008 carry crash. A Sharpe at or below 0, or a return over bills that the costs of the daily rebalance remove, refutes it.

## The test

`uv run python scripts/backtest.py fx-negative-skew-side`, on Yahoo daily closes of the seven pairs from 10 November 1997 to 8 December 2026 (7,574 days), with each pair's OECD three-month carry and IBKR's spot FX fees (0.2 bp, USD 2 at least for each order). It is the family's first trial.

## The result

**Rejected.** The book lost 8.3% a year, with a Sharpe ratio of -1.45, against bills' +2.2% a year, and fell 94% from its peak. Its factor alpha is -11% a year (Carhart, standard error 1.4%).

The thesis does not hold, and the loss is not only cost. Summed over the days, the book returned -4.6% a year before costs, below bills, and costs took another 3.8% a year. Turnover was 3.7% of the book a day, mostly the daily change of the inverse-volatility weights. The USD 2 minimum fee on each of seven orders a day grows as a share of the book when the book shrinks, so the costs of the later years are larger than at the start.

The loss grew with time: 1997 to 2001 were mixed, and every year from 2011 lost, -15% to -27% a year from 2021. One possible cause, not tested here: a skewness of 252 days remembers a crash for a year, so the rule holds a pair on the side that has just crashed, after the move. The franc's jump of 15 January 2015 (USDCHF -16% in one bar) and sterling's fall of June 2016 each set a pair's skewness by one bar.

## What it had to do without

- The two sources were not read: the NBER page did not answer, and SSRN refused the fetch. So the rule's window and sign are this thesis's own, taken from the commodity skewness paper, and there is no after-source split.
- Seven pairs against the dollar, not a cross-section of currencies, so the rule is a time-series sign on each pair, not the paper's sort.
- Yahoo's FX closes have no high or low, and many large single-day moves, which set a 252-day skewness by themselves.

## Literature issues

- #2351: Rafferty (2012), *Currency returns, skewness and crash risk*.
- #1612 (open already): Brunnermeier, Nagel and Pedersen (2008), *Carry trades and currency crashes*.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -4.28% | -4.39% |
| Sharpe ratio, net | -0.858 | -0.873 |
| Maximum drawdown | -78.2% | -78.9% |
| Costs, of capital | 95.5% | 96.2% |
| Deflated Sharpe ratio | 0.000 | 0.000 |

The verdict does not change.
