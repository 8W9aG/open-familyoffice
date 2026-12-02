# Long Treasuries when they have beaten stocks over the year

Draw `draw-1202140447`: an explore draw for a quarterly strategy in the bond market. This thesis was written before any test.

## The claim

Past stock-market returns predict bond returns with a negative sign, and past bond returns predict them with a positive sign. So at the start of each quarter, hold TLT, the 20+ year Treasury ETF, when its own return over the last 12 months is above SPY's, and three-month bills otherwise. The rule earns more per unit of risk than TLT bought and held, because it steps out of long bonds after strong years for stocks and weak years for bonds.

## The mechanism

Pitkäjärvi, Suominen and Vaittinen (2020) give slow-moving capital as the cause. After stocks rise, investors' risk appetite and the demand for safe assets change slowly, so money leaves bonds over months, not days. A rally in bonds also draws more money into them for months. The ones who lose are holders who rebalance into long bonds on a fixed calendar after a strong year for stocks.

## The sources

- Pitkäjärvi, Suominen and Vaittinen (2020), "Cross-asset signals and time series momentum", Journal of Financial Economics 136(1), 63–85. Its abstract, read on the VU Amsterdam research page: "past bond market returns are positive predictors of future equity market returns and past equity market returns are negative predictors of future bond market returns", with data from 20 countries. The full text is behind a paywall, so its sample period, its lookback and how it builds positions were not read. The split for the out-of-sample check is at its publication, 2020.
- `treasury-curve-carry`, `treasury-value-5y`: earlier timing rules for Treasuries, on the yield curve and on yield changes.

## The exact rule

- Ticker traded: TLT.
- Signal ticker: SPY, read with `ticker()`. It is listed in `tickers` only so that the rule can read it: a `when` that is true only on TLT keeps it out of the book (#1411).
- Horizon: quarterly, on daily bars.
- Signal: hold while `return(price, lookback) > return(ticker(SPY), lookback)`, with `lookback: 252` daily bars, about 12 months. This combines both signals in the direction the paper gives. It is my construction, not the paper's.
- Sizing: the whole book long TLT while the signal holds, else bills.
- Benchmark: TLT bought and held, set with `benchmark: TLT`.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above TLT's, with a smaller drawdown, since it would be out of TLT for part of 2022 after strong stock returns in 2021.

Refuted if the net Sharpe ratio is at or below TLT's, or the deflated Sharpe ratio is below the harness's level.
