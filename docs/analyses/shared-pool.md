# The shared pool against equal weights (#1427)

Run on 2026-12-03 by `scripts/shared_pool_study.py`, net of costs, at the IBKR US stocks venue. The returns are before UK tax, which only the verdict's check of the excess applies. The Sharpe ratio is over the bill rate, a year. `study-event-days` is the study's own portfolio of pre-fomc-drift, equity-turn-of-month, treasury-month-end-tlt, crypto-turn-of-month. It is not in the registry. Each run is a trial in the ledger.

Not run to the end yet: commodities-hourly-minvar, commodities-hourly-pair-overnight-equal.

| Portfolio | Run | total | a year | volatility | sharpe | max drawdown | capital efficiency | mean gross exposure | pool scaled down |
|---|---|---|---|---|---|---|---|---|---|
| commodities-daily-trend-vix-equal | equal | 73.2% | 2.5% | 8.1% | 0.12 | -29.5% | 3.1% | 32.1% | – |
| commodities-daily-trend-vix-equal | shared_pool | 105.0% | 3.3% | 13.7% | 0.17 | -47.0% | 4.1% | 57.7% | 13.1% |
| commodities-daily-trend-vix-equal | shared_pool cap 0.5 | 68.8% | 2.4% | 9.8% | 0.11 | -40.0% | 2.4% | 42.8% | 0.0% |
| crypto-signal-mix | equal | 399.8% | 14.1% | 50.7% | 0.47 | -89.3% | 34.4% | 69.8% | – |
| crypto-signal-mix | shared_pool | 93.3% | 5.5% | 68.8% | 0.40 | -95.6% | 27.4% | 99.6% | 75.9% |
| crypto-signal-mix | shared_pool cap 0.5 | 174.4% | 8.6% | 62.0% | 0.41 | -94.5% | 29.1% | 87.7% | 33.8% |
| equities-daily-four-rules-hrp | equal | 4282.6% | 6.0% | 6.2% | 0.25 | -22.6% | 8.0% | 19.3% | – |
| equities-daily-four-rules-hrp | shared_pool | 2205.8% | 5.0% | 13.8% | 0.09 | -57.0% | 3.1% | 42.6% | 24.3% |
| equities-daily-four-rules-hrp | shared_pool cap 0.5 | 4077.9% | 5.9% | 10.8% | 0.17 | -41.1% | 5.5% | 33.5% | 8.8% |
| equities-hourly-clock-hrp | equal | -100.0% | -96.6% | 15.2% | -22.14 | -100.0% | -2397.2% | 14.1% | – |
| equities-hourly-clock-hrp | shared_pool | -100.0% | -100.0% | 33.7% | -24.63 | -100.0% | -2939.1% | 28.2% | 14.0% |
| equities-hourly-clock-hrp | shared_pool cap 0.5 | -100.0% | -99.8% | 24.2% | -24.89 | -100.0% | -2852.1% | 21.1% | 0.0% |
| equities-quarterly-invvol | equal | 4109.6% | 5.9% | 4.7% | 0.30 | -20.6% | 8.5% | 16.2% | – |
| equities-quarterly-invvol | shared_pool | 9227.5% | 7.2% | 9.3% | 0.32 | -39.5% | 9.2% | 31.8% | 0.4% |
| equities-quarterly-invvol | shared_pool cap 0.5 | 4109.6% | 5.9% | 4.7% | 0.30 | -20.6% | 8.5% | 16.2% | 0.0% |
| futures-hourly-clock-hrp | equal | -14.8% | -6.5% | 5.1% | -2.11 | -16.8% | -27.8% | 38.4% | – |
| futures-hourly-clock-hrp | shared_pool | -41.2% | -19.9% | 12.6% | -2.03 | -44.0% | -26.4% | 96.5% | 18.3% |
| futures-hourly-clock-hrp | shared_pool cap 0.5 | -23.9% | -10.8% | 7.5% | -2.02 | -26.2% | -26.6% | 57.4% | 0.6% |
| futures-monthly-trend-sides-equal | equal | 404.1% | 4.9% | 7.4% | 0.34 | -16.3% | 3.4% | 73.5% | – |
| futures-monthly-trend-sides-equal | shared_pool | 603.4% | 5.9% | 11.3% | 0.34 | -20.6% | 4.0% | 97.5% | 78.0% |
| futures-monthly-trend-sides-equal | shared_pool cap 0.5 | 465.4% | 5.3% | 8.2% | 0.36 | -20.2% | 3.4% | 85.0% | 0.0% |
| fx-carry-value-momentum | equal | 93.1% | 2.2% | 3.0% | -0.02 | -14.4% | -0.1% | 42.7% | – |
| fx-carry-value-momentum | shared_pool | 122.7% | 2.7% | 6.2% | 0.09 | -15.3% | 0.9% | 62.6% | 79.8% |
| fx-carry-value-momentum | shared_pool cap 0.5 | 108.7% | 2.5% | 3.9% | 0.06 | -15.7% | 0.4% | 52.4% | 61.0% |
| hierarchical-risk-parity | equal | 528.1% | 5.6% | 8.5% | 0.38 | -30.0% | 5.8% | 55.9% | – |
| hierarchical-risk-parity | shared_pool | 1103.3% | 7.6% | 14.4% | 0.41 | -41.0% | 6.3% | 92.8% | 97.5% |
| hierarchical-risk-parity | shared_pool cap 0.5 | 1181.2% | 7.8% | 13.9% | 0.43 | -40.7% | 6.6% | 90.6% | 77.1% |
| inverse-volatility | equal | 528.1% | 5.6% | 8.5% | 0.38 | -30.0% | 5.8% | 55.9% | – |
| inverse-volatility | shared_pool | 1103.3% | 7.6% | 14.4% | 0.41 | -41.0% | 6.3% | 92.8% | 97.5% |
| inverse-volatility | shared_pool cap 0.5 | 1181.2% | 7.8% | 13.9% | 0.43 | -40.7% | 6.6% | 90.6% | 77.1% |
| shrunk-min-variance | equal | 528.1% | 5.6% | 8.5% | 0.38 | -30.0% | 5.8% | 55.9% | – |
| shrunk-min-variance | shared_pool | 1103.3% | 7.6% | 14.4% | 0.41 | -41.0% | 6.3% | 92.8% | 97.5% |
| shrunk-min-variance | shared_pool cap 0.5 | 1181.2% | 7.8% | 13.9% | 0.43 | -40.7% | 6.6% | 90.6% | 77.1% |
| study-event-days | equal | 97.3% | 2.0% | 4.4% | -0.10 | -29.1% | -4.6% | 9.5% | – |
| study-event-days | shared_pool | 103.4% | 2.1% | 8.3% | -0.01 | -51.0% | -0.4% | 20.6% | 11.9% |
| study-event-days | shared_pool cap 0.5 | 54.4% | 1.3% | 6.8% | -0.15 | -50.1% | -6.3% | 16.2% | 5.3% |

## Realised volatility a year, by the number of strategies active (target 10%)

- commodities-daily-trend-vix-equal, equal: 0: 0.1%, 1: 6.4%, 2: 15.0%
- commodities-daily-trend-vix-equal, shared_pool: 0: 0.1%, 1: 12.7%, 2: 20.6%
- commodities-daily-trend-vix-equal, shared_pool cap 0.5: 0: 0.1%, 1: 8.0%, 2: 17.5%
- crypto-signal-mix, equal: 0: 20.1%, 1: 24.6%, 2: 44.7%, 3: 65.8%
- crypto-signal-mix, shared_pool: 0: 60.2%, 1: 72.3%, 2: 67.8%, 3: 67.9%
- crypto-signal-mix, shared_pool cap 0.5: 0: 30.1%, 1: 37.0%, 2: 66.3%, 3: 67.8%
- equities-daily-four-rules-hrp, equal: 0: 0.3%, 1: 5.4%, 2: 9.6%, 3: 12.5%, 4: 13.8%
- equities-daily-four-rules-hrp, shared_pool: 0: 0.3%, 1: 21.6%, 2: 21.2%, 3: 18.4%, 4: 15.5%
- equities-daily-four-rules-hrp, shared_pool cap 0.5: 0: 0.3%, 1: 10.8%, 2: 19.2%, 3: 18.1%, 4: 15.5%
- equities-hourly-clock-hrp, equal: 0: 0.0%, 1: 6.5%, 2: 15.7%, 3: 23.4%
- equities-hourly-clock-hrp, shared_pool: 0: 0.0%, 1: 17.5%, 2: 20.7%, 3: 52.6%
- equities-hourly-clock-hrp, shared_pool cap 0.5: 0: 0.0%, 1: 8.9%, 2: 21.2%, 3: 32.4%
- equities-quarterly-invvol, equal: 0: 0.3%, 1: 8.1%, 2: 15.2%
- equities-quarterly-invvol, shared_pool: 0: 0.3%, 1: 16.5%, 2: 15.3%
- equities-quarterly-invvol, shared_pool cap 0.5: 0: 0.3%, 1: 8.1%, 2: 15.2%
- futures-hourly-clock-hrp, equal: 1: 4.3%, 2: 6.7%, 3: 11.9%
- futures-hourly-clock-hrp, shared_pool: 1: 12.8%, 2: 11.5%, 3: 15.9%
- futures-hourly-clock-hrp, shared_pool cap 0.5: 1: 6.4%, 2: 10.0%, 3: 15.9%
- futures-monthly-trend-sides-equal, equal: 0: 0.1%, 1: 9.6%, 2: 6.8%
- futures-monthly-trend-sides-equal, shared_pool: 0: 0.1%, 1: 19.4%, 2: 8.3%
- futures-monthly-trend-sides-equal, shared_pool cap 0.5: 0: 0.1%, 1: 9.6%, 2: 8.0%
- fx-carry-value-momentum, equal: 0: 0.2%, 1: 4.1%, 2: 2.6%, 3: 2.8%
- fx-carry-value-momentum, shared_pool: 0: 0.2%, 1: 12.3%, 2: 4.3%, 3: 3.1%
- fx-carry-value-momentum, shared_pool cap 0.5: 0: 0.2%, 1: 6.2%, 2: 3.9%, 3: 3.0%
- hierarchical-risk-parity, equal: 0: 0.9%, 1: 1.5%, 2: 5.0%, 3: 5.7%, 4: 8.5%, 5: 11.1%, 6: 13.6%
- hierarchical-risk-parity, shared_pool: 0: 5.1%, 1: 9.0%, 2: 17.9%, 3: 12.7%, 4: 13.2%, 5: 14.0%, 6: 14.2%
- hierarchical-risk-parity, shared_pool cap 0.5: 0: 2.6%, 1: 4.6%, 2: 16.1%, 3: 13.1%, 4: 13.2%, 5: 14.0%, 6: 14.2%
- inverse-volatility, equal: 0: 0.9%, 1: 1.5%, 2: 5.0%, 3: 5.7%, 4: 8.5%, 5: 11.1%, 6: 13.6%
- inverse-volatility, shared_pool: 0: 5.1%, 1: 9.0%, 2: 17.9%, 3: 12.7%, 4: 13.2%, 5: 14.0%, 6: 14.2%
- inverse-volatility, shared_pool cap 0.5: 0: 2.6%, 1: 4.6%, 2: 16.1%, 3: 13.1%, 4: 13.2%, 5: 14.0%, 6: 14.2%
- shrunk-min-variance, equal: 0: 0.9%, 1: 1.5%, 2: 5.0%, 3: 5.7%, 4: 8.5%, 5: 11.1%, 6: 13.6%
- shrunk-min-variance, shared_pool: 0: 5.1%, 1: 9.0%, 2: 17.9%, 3: 12.7%, 4: 13.2%, 5: 14.0%, 6: 14.2%
- shrunk-min-variance, shared_pool cap 0.5: 0: 2.6%, 1: 4.6%, 2: 16.1%, 3: 13.1%, 4: 13.2%, 5: 14.0%, 6: 14.2%
- study-event-days, equal: 0: 0.2%, 1: 3.7%, 2: 4.8%, 3: 14.7%, 4: 17.7%
- study-event-days, shared_pool: 0: 0.2%, 1: 14.9%, 2: 11.8%, 3: 21.3%, 4: 25.2%
- study-event-days, shared_pool cap 0.5: 0: 0.2%, 1: 7.4%, 2: 9.5%, 3: 21.0%, 4: 25.2%

## What it shows

The tables above come from the script. I wrote this section by hand. It checks the expectations that the plan wrote down before the run (#1427).

Three of the portfolios (hierarchical-risk-parity, inverse-volatility and shrunk-min-variance) hold the same strategies. Each run replaces the portfolio's own weighting, so their rows are the same, and the study has 10 different sets of strategies.

1. **Expectation: the shared pool raises the return on capital and the total return of the event portfolio.** Partly true. The mean gross exposure went from 9.5% to 20.6%, and the total return went from 97% to 103%. The return over the bill rate stayed below 0: the Sharpe ratio went from -0.10 to -0.01, and the capital efficiency from -4.6% to -0.4%. The four event strategies were each rejected alone. More capital for them gives no edge that they don't have.
2. **Expectation: with the pool, the volatility rises with the number of strategies active at once.** False. With equal weights, the volatility rises with the number active. With the pool, it is almost the same at each number. One strategy at full size is as volatile as several that share the pool. On the days when only one event strategy is active, the volatility is 14.9% with the pool and 3.7% with equal weights.
3. **Expectation: with strategies that are always in the market, the pool is close to equal weights.** False. Equal weights hold each strategy at 1/N, and many strategies hold less than their full size. So the pool fills the capital that equal weights leave in cash. Four sets made the pool scale down on 76% or more of the periods: crypto-signal-mix, futures-monthly-trend-sides-equal, fx-carry-value-momentum and the HRP set. In them, the mean gross exposure rose from 43%–74% to 63%–100%. In effect the pool adds exposure: the volatility and the worst drawdown are larger in each of the 10 sets.
4. **Expectation: the cap at 0.5 lowers the volatility and the return of the event portfolio.** True. The volatility went from 8.3% to 6.8%, and the total return from 103% to 54%.
5. **The volatility against the 10% target.** No rule holds it. The pool's volatility goes from 6% to 69% a year, and the volatility of equal weights from 3% to 51%.

**The result.** The Sharpe ratio rose in 6 of the 10 sets and was the same in 1. It fell in 3: crypto-signal-mix, equities-daily-four-rules-hrp and equities-hourly-clock-hrp. The capital efficiency rose in 7 and fell in the same 3. The shared pool is a choice of size, not a source of return. It lends capital that would sit in cash, and the risk rises with it. A fair test compares the rules at the same volatility, which needs a volatility budget (#1429).

No registered portfolio changes its weighting in this change.
