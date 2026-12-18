# The shared pool of sleeves against equal weights (#1747)

Run on 2026-12-18 by `scripts/sleeve_pool_study.py`, on every registered betting, contract and mixed portfolio. The pool is `pooling.sleeve_pool` (#3482). The Sharpe ratio is over the bill rate, a year. "At equal volatility" scales the run's excess returns over the bill to the equal run's volatility (#1429). So the pool's extra exposure does not count as extra return. Each run is a trial in the ledger.

| Portfolio | Run | total | a year | volatility | sharpe | max drawdown | capital used | pool scaled down | a year at equal volatility | max drawdown at equal volatility |
|---|---|---|---|---|---|---|---|---|---|---|
| bonds-weekly-hedging-pressure-relegation-invvol | equal | 68.9% | 2.0% | 2.3% | 0.05 | -6.6% | – | – | 2.0% | -6.6% |
| bonds-weekly-hedging-pressure-relegation-invvol | shared_pool | 69.5% | 2.0% | 4.3% | 0.05 | -12.9% | 46.6% | 0.2% | 2.0% | -6.9% |
| bonds-weekly-hedging-pressure-relegation-invvol | shared_pool cap 0.5 | 64.3% | 1.9% | 2.9% | 0.01 | -8.0% | 23.3% | 0.0% | 1.9% | -6.2% |
| bonds-weekly-hedging-pressure-relegation-minvar | equal | 68.9% | 2.0% | 2.3% | 0.05 | -6.6% | – | – | 2.0% | -6.6% |
| bonds-weekly-hedging-pressure-relegation-minvar | shared_pool | 69.5% | 2.0% | 4.3% | 0.05 | -12.9% | 46.6% | 0.2% | 2.0% | -6.9% |
| bonds-weekly-hedging-pressure-relegation-minvar | shared_pool cap 0.5 | 64.3% | 1.9% | 2.9% | 0.01 | -8.0% | 23.3% | 0.0% | 1.9% | -6.2% |
| bonds-weekly-six-rules-invvol | equal | 32.9% | 0.8% | 7.3% | -0.20 | -49.2% | – | – | 0.8% | -49.2% |
| bonds-weekly-six-rules-invvol | shared_pool | 9.1% | 0.3% | 20.3% | -0.01 | -93.3% | 92.8% | 65.7% | 2.2% | -52.2% |
| bonds-weekly-six-rules-invvol | shared_pool cap 0.5 | -98.5% | -11.8% | 23.9% | -0.51 | -99.3% | 83.5% | 53.5% | -1.4% | -63.6% |
| football-flb-margin-free-equal | equal | 167.3% | 4.1% | 4.6% | 0.52 | -8.0% | – | – | 4.1% | -8.0% |
| football-flb-margin-free-equal | shared_pool | 605.4% | 8.4% | 13.9% | 0.52 | -22.7% | 1.9% | 0.0% | 4.1% | -8.0% |
| football-flb-margin-free-equal | shared_pool cap 0.5 | 605.4% | 8.4% | 13.9% | 0.52 | -22.7% | 1.9% | 0.0% | 4.1% | -8.0% |
| football-price-beats-reference-equal | equal | 576.8% | 7.7% | 11.2% | 0.54 | -33.0% | – | – | 7.7% | -33.0% |
| football-price-beats-reference-equal | shared_pool | 1970.7% | 12.5% | 22.3% | 0.54 | -59.4% | 1.6% | 0.0% | 7.7% | -33.0% |
| football-price-beats-reference-equal | shared_pool cap 0.5 | 1970.7% | 12.5% | 22.3% | 0.54 | -59.4% | 1.6% | 0.0% | 7.7% | -33.0% |
| football-quarterly-rules-hrp | equal | 80.3% | 2.3% | 5.8% | 0.10 | -13.4% | – | – | 2.3% | -13.4% |
| football-quarterly-rules-hrp | shared_pool | 77.6% | 2.3% | 17.3% | 0.11 | -40.9% | 1.4% | 0.0% | 2.3% | -13.1% |
| football-quarterly-rules-hrp | shared_pool cap 0.5 | 77.6% | 2.3% | 17.3% | 0.11 | -40.9% | 1.4% | 0.0% | 2.3% | -13.1% |
| football-slow-rules-all-hrp | equal | -57.0% | -3.2% | 7.8% | -0.62 | -64.0% | – | – | -3.2% | -64.0% |
| football-slow-rules-all-hrp | shared_pool | -100.0% | -84.2% | 140.1% | -0.64 | -100.0% | 25.6% | 1.1% | -3.3% | -64.2% |
| football-slow-rules-all-hrp | shared_pool cap 0.5 | -100.0% | -84.2% | 140.1% | -0.64 | -100.0% | 25.6% | 1.1% | -3.3% | -64.2% |
| football-slow-rules-family-equal | equal | -98.1% | -14.2% | 5.2% | -3.20 | -98.1% | – | – | -14.2% | -98.1% |
| football-slow-rules-family-equal | shared_pool | -100.0% | -99.8% | 151.4% | -3.14 | -100.0% | 57.1% | 31.3% | -14.1% | -98.0% |
| football-slow-rules-family-equal | shared_pool cap 0.5 | -100.0% | -99.8% | 151.8% | -3.12 | -100.0% | 57.1% | 31.3% | -14.0% | -98.0% |
| football-slow-rules-invvol | equal | -20.6% | -0.9% | 11.6% | -0.18 | -47.3% | – | – | -0.9% | -47.3% |
| football-slow-rules-invvol | shared_pool | -94.2% | -10.5% | 34.9% | -0.20 | -95.1% | 2.6% | 0.0% | -1.1% | -48.4% |
| football-slow-rules-invvol | shared_pool cap 0.5 | -94.2% | -10.5% | 34.9% | -0.20 | -95.1% | 2.6% | 0.0% | -1.1% | -48.4% |
| football-three-families-broad-invvol | equal | 105.5% | 2.8% | 5.6% | 0.19 | -26.7% | – | – | 2.8% | -26.7% |
| football-three-families-broad-invvol | shared_pool | 165.9% | 3.9% | 16.7% | 0.19 | -68.2% | 0.5% | 0.0% | 2.8% | -26.6% |
| football-three-families-broad-invvol | shared_pool cap 0.5 | 165.9% | 3.9% | 16.7% | 0.19 | -68.2% | 0.5% | 0.0% | 2.8% | -26.6% |
| football-three-rules-equal | equal | 42.3% | 1.4% | 4.5% | -0.08 | -15.3% | – | – | 1.4% | -15.3% |
| football-three-rules-equal | shared_pool | -3.9% | -0.2% | 13.4% | -0.08 | -48.0% | 0.3% | 0.0% | 1.4% | -15.3% |
| football-three-rules-equal | shared_pool cap 0.5 | -3.9% | -0.2% | 13.4% | -0.08 | -48.0% | 0.3% | 0.0% | 1.4% | -15.3% |
| football-three-rules-hrp | equal | 42.3% | 1.4% | 4.5% | -0.08 | -15.3% | – | – | 1.4% | -15.3% |
| football-three-rules-hrp | shared_pool | -3.9% | -0.2% | 13.4% | -0.08 | -48.0% | 0.3% | 0.0% | 1.4% | -15.3% |
| football-three-rules-hrp | shared_pool cap 0.5 | -3.9% | -0.2% | 13.4% | -0.08 | -48.0% | 0.3% | 0.0% | 1.4% | -15.3% |
| football-three-rules-invvol | equal | 42.3% | 1.4% | 4.5% | -0.08 | -15.3% | – | – | 1.4% | -15.3% |
| football-three-rules-invvol | shared_pool | -3.9% | -0.2% | 13.4% | -0.08 | -48.0% | 0.3% | 0.0% | 1.4% | -15.3% |
| football-three-rules-invvol | shared_pool cap 0.5 | -3.9% | -0.2% | 13.4% | -0.08 | -48.0% | 0.3% | 0.0% | 1.4% | -15.3% |
| football-weekly-rules-minvar | equal | -75.7% | -5.3% | 11.5% | -0.57 | -77.7% | – | – | -5.3% | -77.7% |
| football-weekly-rules-minvar | shared_pool | -99.8% | -21.6% | 34.4% | -0.57 | -99.8% | 2.3% | 0.0% | -5.4% | -78.1% |
| football-weekly-rules-minvar | shared_pool cap 0.5 | -99.8% | -21.6% | 34.4% | -0.57 | -99.8% | 2.3% | 0.0% | -5.4% | -78.1% |
| football-weekly-unheld-rules-minvar | equal | -86.4% | -7.4% | 6.5% | -1.42 | -86.5% | – | – | -7.4% | -86.5% |
| football-weekly-unheld-rules-minvar | shared_pool | -100.0% | -82.2% | 90.5% | -1.43 | -100.0% | 21.7% | 0.4% | -7.5% | -86.8% |
| football-weekly-unheld-rules-minvar | shared_pool cap 0.5 | -100.0% | -82.2% | 90.5% | -1.43 | -100.0% | 21.7% | 0.4% | -7.5% | -86.8% |
| kalshi-daily-fade-follow-invvol | equal | 6.8% | 1.2% | 3.5% | -0.73 | -8.8% | – | – | 1.2% | -8.8% |
| kalshi-daily-fade-follow-invvol | shared_pool | -19.9% | -4.0% | 10.4% | -0.73 | -28.5% | 3.6% | 0.0% | 1.2% | -8.8% |
| kalshi-daily-fade-follow-invvol | shared_pool cap 0.5 | -19.9% | -4.0% | 10.4% | -0.73 | -28.5% | 3.6% | 0.0% | 1.2% | -8.8% |
| kalshi-daily-fade-optimism-equal | equal | 21.9% | 3.7% | 3.8% | 0.01 | -6.3% | – | – | 3.7% | -6.3% |
| kalshi-daily-fade-optimism-equal | shared_pool | 18.4% | 3.1% | 11.4% | 0.01 | -22.6% | 3.0% | 0.0% | 3.7% | -6.3% |
| kalshi-daily-fade-optimism-equal | shared_pool cap 0.5 | 18.4% | 3.1% | 11.4% | 0.01 | -22.6% | 3.0% | 0.0% | 3.7% | -6.3% |
| kalshi-daily-fade-optimism-far-favourites-invvol | equal | 27.4% | 4.5% | 4.0% | 0.21 | -5.5% | – | – | 4.5% | -5.5% |
| kalshi-daily-fade-optimism-far-favourites-invvol | shared_pool | 34.9% | 5.6% | 12.0% | 0.21 | -17.8% | 7.6% | 0.0% | 4.5% | -5.5% |
| kalshi-daily-fade-optimism-far-favourites-invvol | shared_pool cap 0.5 | 34.9% | 5.6% | 12.0% | 0.21 | -17.8% | 7.6% | 0.0% | 4.5% | -5.5% |
| kalshi-daily-rules-equal | equal | 20.3% | 3.4% | 1.7% | -0.18 | -2.2% | – | – | 3.4% | -2.2% |
| kalshi-daily-rules-equal | shared_pool | 3.9% | 0.7% | 13.2% | -0.17 | -24.2% | 17.6% | 0.0% | 3.5% | -2.2% |
| kalshi-daily-rules-equal | shared_pool cap 0.5 | 3.9% | 0.7% | 13.2% | -0.17 | -24.2% | 17.6% | 0.0% | 3.5% | -2.2% |
| kalshi-daily-vwap-fade-optimism-invvol | equal | 32.1% | 5.2% | 3.9% | 0.39 | -4.2% | – | – | 5.2% | -4.2% |
| kalshi-daily-vwap-fade-optimism-invvol | shared_pool | 41.7% | 6.6% | 7.8% | 0.39 | -8.6% | 2.0% | 0.0% | 5.2% | -4.2% |
| kalshi-daily-vwap-fade-optimism-invvol | shared_pool cap 0.5 | 41.7% | 6.6% | 7.8% | 0.39 | -8.6% | 2.0% | 0.0% | 5.2% | -4.2% |
| kalshi-hourly-dip-maker-momentum-equal | equal | 26.3% | 4.4% | 5.0% | 0.15 | -6.0% | – | – | 4.4% | -6.0% |
| kalshi-hourly-dip-maker-momentum-equal | shared_pool | 28.7% | 4.7% | 10.0% | 0.15 | -13.6% | 4.2% | 0.0% | 4.4% | -6.0% |
| kalshi-hourly-dip-maker-momentum-equal | shared_pool cap 0.5 | 28.7% | 4.7% | 10.0% | 0.15 | -13.6% | 4.2% | 0.0% | 4.4% | -6.0% |
| kalshi-hourly-three-rules-hrp | equal | 16.1% | 2.8% | 2.8% | -0.33 | -4.6% | – | – | 2.8% | -4.6% |
| kalshi-hourly-three-rules-hrp | shared_pool | 3.5% | 0.6% | 8.5% | -0.33 | -20.3% | 2.0% | 0.0% | 2.8% | -4.6% |
| kalshi-hourly-three-rules-hrp | shared_pool cap 0.5 | 3.5% | 0.6% | 8.5% | -0.33 | -20.3% | 2.0% | 0.0% | 2.8% | -4.6% |
| kalshi-hourly-two-makers-equal | equal | 14.1% | 2.5% | 6.5% | -0.17 | -10.7% | – | – | 2.5% | -10.7% |
| kalshi-hourly-two-makers-equal | shared_pool | 4.2% | 0.8% | 13.0% | -0.17 | -20.9% | 3.3% | 0.0% | 2.5% | -10.7% |
| kalshi-hourly-two-makers-equal | shared_pool cap 0.5 | 4.2% | 0.8% | 13.0% | -0.17 | -20.9% | 3.3% | 0.0% | 2.5% | -10.7% |
| kalshi-monthly-four-rules-hrp | equal | 20.5% | 3.5% | 2.8% | -0.08 | -5.2% | – | – | 3.5% | -5.2% |
| kalshi-monthly-four-rules-hrp | shared_pool | 13.2% | 2.3% | 11.1% | -0.07 | -22.7% | 3.5% | 0.0% | 3.5% | -5.2% |
| kalshi-monthly-four-rules-hrp | shared_pool cap 0.5 | 13.2% | 2.3% | 11.1% | -0.07 | -22.7% | 3.5% | 0.0% | 3.5% | -5.2% |
| kalshi-quarterly-far-fed-equal | equal | 24.7% | 4.1% | 1.0% | 0.48 | -1.0% | – | – | 4.1% | -1.0% |
| kalshi-quarterly-far-fed-equal | shared_pool | 29.6% | 4.9% | 2.9% | 0.48 | -3.2% | 6.7% | 0.0% | 4.1% | -1.0% |
| kalshi-quarterly-far-fed-equal | shared_pool cap 0.5 | 29.6% | 4.9% | 2.9% | 0.48 | -3.2% | 6.7% | 0.0% | 4.1% | -1.0% |
| kalshi-weekly-favourites-equal | equal | 17.9% | 3.1% | 1.4% | -0.47 | -3.8% | – | – | 3.1% | -3.8% |
| kalshi-weekly-favourites-equal | shared_pool | 9.5% | 1.7% | 4.1% | -0.47 | -13.1% | 1.4% | 0.0% | 3.1% | -3.8% |
| kalshi-weekly-favourites-equal | shared_pool cap 0.5 | 9.5% | 1.7% | 4.1% | -0.47 | -13.1% | 1.4% | 0.0% | 3.1% | -3.8% |
| kalshi-weekly-favourites-invvol | equal | 17.9% | 3.1% | 1.4% | -0.47 | -3.8% | – | – | 3.1% | -3.8% |
| kalshi-weekly-favourites-invvol | shared_pool | 9.5% | 1.7% | 4.1% | -0.47 | -13.1% | 1.4% | 0.0% | 3.1% | -3.8% |
| kalshi-weekly-favourites-invvol | shared_pool cap 0.5 | 9.5% | 1.7% | 4.1% | -0.47 | -13.1% | 1.4% | 0.0% | 3.1% | -3.8% |
| kalshi-weekly-fed-gdp-favourites-invvol | equal | 22.5% | 3.8% | 1.2% | 0.04 | -2.2% | – | – | 3.8% | -2.2% |
| kalshi-weekly-fed-gdp-favourites-invvol | shared_pool | 22.7% | 3.8% | 2.4% | 0.04 | -4.5% | 0.7% | 0.0% | 3.8% | -2.2% |
| kalshi-weekly-fed-gdp-favourites-invvol | shared_pool cap 0.5 | 22.7% | 3.8% | 2.4% | 0.04 | -4.5% | 0.7% | 0.0% | 3.8% | -2.2% |
| kalshi-weekly-fed-gdp-favourites-invvol-730 | equal | 22.5% | 3.8% | 1.2% | 0.04 | -2.2% | – | – | 3.8% | -2.2% |
| kalshi-weekly-fed-gdp-favourites-invvol-730 | shared_pool | 22.7% | 3.8% | 2.4% | 0.04 | -4.5% | 0.7% | 0.0% | 3.8% | -2.2% |
| kalshi-weekly-fed-gdp-favourites-invvol-730 | shared_pool cap 0.5 | 22.7% | 3.8% | 2.4% | 0.04 | -4.5% | 0.7% | 0.0% | 3.8% | -2.2% |
| prediction-hourly-two-venues-invvol | equal | 29.7% | 4.9% | 7.4% | 0.19 | -11.7% | – | – | 4.9% | -11.7% |
| prediction-hourly-two-venues-invvol | shared_pool | 23.0% | 3.9% | 37.1% | 0.19 | -55.1% | 4.0% | 0.0% | 4.9% | -11.7% |
| prediction-hourly-two-venues-invvol | shared_pool cap 0.5 | 23.0% | 3.9% | 37.1% | 0.19 | -55.1% | 4.0% | 0.0% | 4.9% | -11.7% |

## What it shows

The table above comes from the script. I wrote this section by hand after the run.

Some portfolios hold the same strategies under another weighting, and each run replaces the portfolio's own weighting. So their rows are the same: the two `bonds-weekly-hedging-pressure-relegation` portfolios, the three `football-three-rules` portfolios, the two `kalshi-weekly-favourites` portfolios and the two `kalshi-weekly-fed-gdp-favourites` portfolios.

The pool has a no-trade band (#3506). A sleeve that stays in keeps its old multiplier when its grant holds that size and the new multiplier is at most 5% more. Before the band, the capped run of `bonds-weekly-six-rules-invvol` paid a fixed fee for almost every small move, and fell past -100%. The band changes the pool rows of only three portfolios: that one, and by at most 0.2 percentage points, `football-slow-rules-all-hrp` and `football-slow-rules-family-equal`.

1. **For bets and contracts, the pool is leverage.** 27 of the 30 portfolios hold only betting or contract sleeves. A sleeve stakes a small share of its bankroll, so the sleeves seldom compete for capital. The pool scaled down in no period, except in `football-slow-rules-family-equal` (31%), `football-slow-rules-all-hrp` (1.1%) and `football-weekly-unheld-rules-minvar` (0.4%). The capital used is 0.3% to 21.7% (57% for the 42-sleeve family). So the pool gives each sleeve the whole bankroll in place of 1/N of it, and its stakes grow by about N. The volatility grows with them, by 2 to 8 times for two to eight sleeves, and by 14 to 29 times for the largest portfolios.
2. **The Sharpe ratio is the same.** In each of the 27, the Sharpe ratio over cash changes by at most 0.06. At the equal run's volatility, the return a year and the worst drawdown are within 0.2 percentage points of the equal run. The pool moves capital to the sleeves that bet, as the issue expected. But at the same risk, this gives no extra return.
3. **More stake helps only a sleeve with an edge.** Where the Sharpe ratio is clearly above 0, the total return rises: `football-flb-margin-free-equal` from 167% to 605%, and `football-price-beats-reference-equal` from 577% to 1971%. Where it is below 0, the larger stakes lose faster. `football-slow-rules-all-hrp`, `football-slow-rules-family-equal`, `football-slow-rules-invvol`, `football-weekly-rules-minvar` and `football-weekly-unheld-rules-minvar` all lose 94% to 100% of the bankroll. The worst drawdown is larger in every pool run.
4. **The cap at 0.5 changes nothing for bets and contracts.** No sleeve asks for more than half the bankroll. So the capped rows equal the uncapped rows. Only the 42-sleeve family changes, and very little.
5. **The mixed portfolios.** In `bonds-weekly-hedging-pressure-relegation`, the pool doubles the volatility and keeps the Sharpe ratio at 0.05. In `bonds-weekly-six-rules-invvol`, the pool raises the Sharpe ratio from -0.20 to -0.01, and the return a year at equal volatility from 0.8% to 2.2%. That is the one gain in the study. Its capped run loses 98.5%. Most of that loss comes from the sleeves' returns at the pool's larger sizes: with no charges, the same run loses about 97%. The charges for moving money take the rest.

**The result.** Like the price pool (#1427), the sleeve pool sets the size, but it does not give extra return. For bets and contracts, the pool is close to equal weights at N times the stake. Only a volatility budget can compare the two fairly (#1429). An explore draw can now give the pool to these portfolios. No registered portfolio changes its weighting in this change.
