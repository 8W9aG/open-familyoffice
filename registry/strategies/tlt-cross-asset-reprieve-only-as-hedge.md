# Long Treasuries unless they fell, with falling stocks a reprieve only while bonds hedge stocks

Draw `draw-1218032111`: a revise draw for a quarterly bonds strategy, on `tlt-unless-both-cross-asset-signals-bearish`. This is a new trial in the family of `tlt-cross-asset-momentum`, its fifth. This thesis was written before any test.

## What failed in the unit it revises

`tlt-unless-both-cross-asset-signals-bearish` held TLT unless TLT's 252-day return was negative and SPY's was positive, and then held bills. It was rejected: a net Sharpe ratio of -0.03 against TLT's +0.13 from 2002 to 2026, with a DSR of 0.377. Two things failed:

- It left TLT before the rallies of 2010, 2011 and 2014. `tlt-cross-asset-exit-unless-steep` tried a yield-curve veto for these spells. The veto kept it in TLT for those rallies, but it also kept it in TLT for all of 2022, and the family's best trial was still below TLT.
- **In July 2022 it went back into TLT, and TLT fell another 10% before July 2023.** SPY's 12-month return turned negative, so the stock signal no longer agreed with the bond signal. The rule reads a falling stock market as good for bonds. In 2022 stocks and bonds fell together, so a falling stock market was no reprieve for bonds.

This revision addresses the second failure. It does not address the first.

## The claim

A year of falling stocks is good news for long Treasuries only while bonds hedge stocks, that is, while the correlation of their daily returns is negative. While the correlation is positive, stocks and bonds fall together on inflation and rate news, and the bond's own falling year is enough to leave. So hold TLT unless its 252-day return is negative and either SPY's 252-day return is positive or the 252-day correlation of TLT's and SPY's daily returns is positive. Then hold three-month bills. The rule earns a higher Sharpe ratio than TLT held, with a smaller drawdown.

## The mechanism

Pitkäjärvi, Suominen and Vaittinen (2020) say that past stock returns predict bond returns with a negative sign: rising stocks draw money out of safe assets slowly, and falling stocks draw it back in. That flow is a flight to quality, and it needs bonds to be the safe asset. Campbell, Sunderam and Viceira (2017) show that the sign of the stock–bond covariance changes over time. It was positive in the 1970s to 1990s, when inflation news drove both prices, and negative from about 2000, when growth news drove them. When the covariance is positive, a bond is an inflation bet, not a deflation hedge, and the term premium is higher, so a falling stock market does not send money into bonds. The ones who lose are holders who buy long bonds after a fall in stocks because they expect a flight to quality, in a regime in which there is none.

## The sources

- Campbell, Sunderam and Viceira (2017), "Inflation Bets or Deflation Hedges? The Changing Risks of Nominal Bonds", *Critical Finance Review* 6(2), 263–301 (`docs/literature/campbell-sunderam-viceira-bonds.md`). This is the main source for the change. Its sample ends on 2014-12-31 (2014Q4), and it was published on 2017-09-05, as the literature page states. The backtest is split at 2014-12-31.
- Pitkäjärvi, Suominen and Vaittinen (2020), "Cross-asset signals and time series momentum", *Journal of Financial Economics* 136(1), 63–85: the two signals that the family tests. Its full text was not read.
- `docs/literature/time-series-momentum.md` (Moskowitz, Ooi and Pedersen 2012): the bond's own 12-month return sign.
- `ief-stock-bond-hedge`: the way to measure the sign of the correlation with the grammar. The grammar has no correlation operator. The variance of the one-bar changes of SPY divided by TLT is above that of SPY times TLT exactly when the covariance is negative.

## What the dependency graph says

`docs/tickers/TLT.md` (`data_through: 2026-12-16`) says that the latest build has no usable edge into TLT. The suggested edges from the 2020-01-01 build name none either. So the rule uses no graph edge and names no `edges`. Section 4 of the report records that TLT was not a hedge in 2022, and its first idea uses the same correlation on a 60/40 book. That idea is a different rule, on a different book. This rule comes from the failure of the unit it revises and from the paper, not from the report.

## The exact rule

- Ticker traded: TLT. Signal ticker: SPY, read with `ticker()`, listed in `tickers` only so that the rule can read it. A when-clause true only on TLT keeps SPY out of the book (#1411), as in the units it revises.
- Horizon: quarterly, on daily bars.
- Signal: hold TLT while `return(price, lookback) > 0`, or while `return(ticker(SPY), lookback) <= 0` and the correlation of TLT's and SPY's daily returns over `window` bars is negative. The correlation test is `volatility(ratio(ticker(SPY), price), window) > volatility(ratio(ticker(SPY), ratio(1, price)), window)`.
- Parameters: `lookback: 252` and `window: 252`, the same year as the family and as `ief-stock-bond-hedge`. No other value is tried.
- Sizing: the whole book long TLT while the signal holds, else bills.
- Benchmark: TLT bought and held.

## The result expected, and what refutes it

Expected: the same as the unit it revises in most quarters, because the correlation was negative from 2000 to 2021. It differs only when both TLT and SPY fell over the year while the correlation was positive. That is the second half of 2022 and some quarters of 2023, so it should stay out of TLT then and lose less than -13% in 2022. It keeps the losses of 2010, 2011 and 2014. So a net Sharpe ratio a little above the unit it revises, and perhaps not above TLT's.

Refuted if the net Sharpe ratio is at or below TLT held's, or the deflated Sharpe ratio, counted over the family's five trials, is below the harness's level.
