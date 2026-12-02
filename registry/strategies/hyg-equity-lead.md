# High-yield bonds after a week of rising stocks

Draw `draw-1202234933`: an explore draw for a weekly strategy in the bond market. This thesis was written before any test.

## The claim

Stock returns lead the returns of high-yield corporate bonds. So at the start of each week, hold HYG, the iShares high-yield corporate bond ETF, when SPY's return over the last 5 daily bars is above 0, and three-month bills otherwise. The rule earns more per unit of risk than HYG bought and held.

## The mechanism

A high-yield bond is close to equity: its value moves with the issuer's assets, as the stock does. News about a firm or the economy reaches the stock market first, because stocks trade more, at lower cost, on exchanges. High-yield bonds trade over the counter, seldom, at wide spreads, so their prices take days to catch up. HYG's own price follows SPY within the day, but the bonds under it, and the authorised participants' arbitrage of them, are slower. The ones who lose are holders who buy or sell high-yield bonds on a schedule and do not look at the stock market's last week.

## The sources

- Kwan (1996), "Firm-specific information and the correlation between individual stocks and bonds", Journal of Financial Economics 40(1), 63–80. It reports that a firm's stock returns lead its bond returns. Its page could not be read (ScienceDirect refused the fetch), so its sample end and the lag it measures were not read. The split for the out-of-sample check is at its publication year, 1996, which is before HYG's listing in 2007, so the whole HYG span is after it.
- Downing, Underwood and Xing (2009), "The relative informational efficiency of stocks and bonds: an intraday analysis", Journal of Financial and Quantitative Analysis 44(5). It reports that stocks lead high-yield bonds more than investment-grade ones. Its page could not be read (JSTOR served a challenge page), so its sample and lag were not read.
- `hyg-credit-spread-value`: an earlier, quarterly rule that times HYG on its credit spread. `tlt-cross-asset-momentum`: an earlier rule that reads SPY to time a bond ETF, over a year, not a week.

## The exact rule

- Ticker traded: HYG.
- Signal ticker: SPY, read with `ticker()`. It is listed in `tickers` only so that the rule can read it: a `when` that is true only on HYG keeps it out of the book (#1411).
- Horizon: weekly, on daily bars.
- Signal: hold while `return(ticker(SPY), lookback) > 0`, with `lookback: 5` daily bars, one week. The lookback is my choice, not the sources'. It is the only parameter, and it was not searched.
- Sizing: the whole book long HYG while the signal holds, else bills.
- Benchmark: HYG bought and held, set with `benchmark: HYG`.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above HYG's, with a smaller drawdown, because the rule is out of HYG in the weeks after stocks fall, such as late 2008 and March 2020.

Refuted if the net Sharpe ratio over HYG's listed span is at or below HYG's, or the deflated Sharpe ratio is below the harness's level, or the costs of trading about every other week take more than a third of its gross Sharpe ratio.
