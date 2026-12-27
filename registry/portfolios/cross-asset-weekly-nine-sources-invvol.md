# Nine sources of return from seven markets, under inverse volatility over two years

The maintainer asked for a portfolio of the registered strategies that beats the best portfolio's Sharpe ratio. This is not a draw. This thesis was written before the harness test, but after a screen of the members' recorded return series, which the sources section describes.

## The claim

Nine slow sleeves that earn from different sources (crypto, Kalshi's GDP markets, US stocks, football betting, high-yield credit, futures, gold and base metals) are close to uncorrelated. Under inverse-volatility weights, each sleeve adds about the same risk, so the book's Sharpe ratio is well above each member's. The claim is a net Sharpe ratio above `crypto-macro-signal-mix`'s +1.15, the highest of any registered portfolio, and above `futures-weekly-three-sources-invvol`'s +0.64, the best portfolio with the label paper trade. The drawdown is under 15%.

## The mechanism

Each member has its own write-up, which gives its edge and who loses to it. In short:

- `crypto-dollar-falling` (quarterly): BTC-USD and ETH-USD while the broad dollar falls, else bills.
- `kalshi-gdp-stock-quarter` (quarterly): Kalshi's GDP markets, on the side that the quarter's stock market move favours. A prediction market takes in news after deeper markets do.
- `accruals-sp100` (quarterly): S&P 100 stocks with low accruals.
- `football-flb-calibration-portugal` (quarterly): the favourite-longshot bias in Portugal's football odds.
- `vwehx-lending-standards` (quarterly) and `hyg-ief-relative-momentum` (monthly): high-yield credit while banks ease lending standards, and HYG against IEF by relative momentum.
- `futures-risk-parity-commodities-vol-target` (weekly): ES, NQ, ZN, ZB, GC and HG by inverse volatility, at a 10% volatility target.
- `gold-real-yield-shock-exit` (weekly): GLD, out after a sharp rise in the 10-year real yield.
- `dbb-danish-rate-easing` (monthly): base metals, out while Denmark's three-month rate rises.

Their weekly correlations, from the recorded series since 2016, are from −0.09 to +0.53. The two betting and contract sleeves are near 0 with every other sleeve. The crypto sleeve is +0.04 to +0.19 with the others. The highest pairs are the futures sleeve with gold (+0.53) and with US stocks (+0.50).

The members' volatilities are from about 2% a year (Kalshi) to 52% (crypto). Equal weights would give the crypto sleeve most of the book's risk. Inverse volatility gives each sleeve about the same risk, so the book's Sharpe ratio rises with the number of sleeves that earn and that move apart. The weights read only each sleeve's excess returns before each rebalance (`portfolio_weights.from_returns`), so they have no look-ahead. A sleeve that has no returns yet has weight 0, and the others share its capital.

## The sources

- Maillard, Roncalli and Teïletche (2010), on equal risk contributions, and DeMiguel, Garlappi and Uppal (2009), reviewed in `docs/literature/optimal-versus-naive-diversification.md`. No source tests this mix, so the portfolio has no `source`, sample end or publication date.
- **The screen before this thesis.** The members, the weighting and the window were chosen from the members' recorded net return series (`backtests/<id>.json`), with a simple model of a portfolio of sleeves. About 40 configurations were tried: sets of members (all sleeves with the label paper trade, one sleeve for each source of return, with and without Kalshi and football), equal weights, fixed risk-parity weights and inverse-volatility weights over windows of 63, 126, 252 and 504 returns. The 504-return window was the best of the four in that model (about +1.17 against +1.07 for 252). So the result is in sample twice: the members were chosen with their results known, and the configuration was chosen with the mix's result known. The deflated Sharpe ratio counts only the trials in the harness's ledger, so it overstates the evidence.
- In the screen, each member left out kept the Sharpe ratio from +0.97 to +1.24, and each of the five spans 1990–1999, 2000–2007, 2008–2015, 2016–2020 and 2021–2026 had a positive Sharpe ratio.

## The exact rule

- Strategies: the nine above. `equity-premium-timing` was left out because it moves with `accruals-sp100` (weekly correlation +0.80).
- Weighting: `inverse_volatility`, 1/σ over each sleeve's last 504 excess returns on the portfolio's calendar, refit at each rebalance. The calendar mixes kinds of sleeve, so the harness runs each sleeve alone (`betting_portfolios`), and the benchmark is the bill rate.

## The result expected, and what refutes it

Expected: a net Sharpe ratio of about +1.1 to +1.2, a drawdown under 15%, a volatility of about 3% to 4% a year, and the label paper trade.

Refuted if the net Sharpe ratio is at or below `crypto-macro-signal-mix`'s +1.15. It is also refuted if the drawdown is 15% or more. A Sharpe ratio above +0.64 with the label paper trade would still make it the best portfolio in the ranking, which sorts by label first.

Risks known before the test: the two betting and contract sleeves get about half of the capital at the end, and Kalshi's GDP markets are thin, so the book can't take much money. Kalshi's history starts in 2021, so its weight rests on about five years.
