# Treasuries in the last days of the month

Draw `draw-1202040735`: an explore draw for a daily strategy in the bonds market. This thesis was written before any test.

## The claim

Treasury notes earn an excess return in the last few trading days of each month, when bond index funds buy to match their index's month-end duration extension. So hold IEF, the 7–10 year Treasury ETF, over the last 3 trading days of each month, through the month's last close, and hold bills otherwise. The book earns more than bills after costs.

## The mechanism

Bond indices rebalance on the last day of each month: they add the newly issued notes, which lengthens the index's duration. Funds that track the index must buy duration at the month-end close, and they buy it in the days before. That predictable demand lifts prices before the month ends, and the effect fades once it passes. The ones who lose to the rule are the index funds that buy at the month-end price, and those who sell to them.

## The sources

- Hartley, J. S. and Schwarz, K. (2019). Predictable end-of-month Treasury returns. Working paper, Rodney L. White Center, Wharton: <https://rodneywhitecenter.wharton.upenn.edu/wp-content/uploads/2019/12/17-19.Schwarz.pdf>. Only summaries were read: about 20 basis points a month of excess return at the 10-year maturity, from buying in the days just before month end and selling on it, tied to benchmark index rebalancing.
- Federal Reserve Bank of New York, Liberty Street Economics (2024). End-of-month liquidity in the Treasury market: <https://libertystreeteconomics.newyorkfed.org/2024/09/end-of-month-liquidity-in-the-treasury-market/>. Only summaries were read: the effect has grown over time and was essentially absent in the daily data before 2015.
- Etula, Rinne, Suominen and Vaittinen (2020), *Review of Financial Studies* 33(1), 75–: month-end price pressure from institutional liquidity needs. Its title and pages weren't checked.

## The exact rule

- Ticker: IEF (registered in this PR), Yahoo's daily bars.
- Horizon: daily.
- Signal: hold IEF while the trading days left in the calendar month, counting the current one, are at most `days: 3`. The grammar can't say this yet: an operator for trading days to the month's end is added in its own PR first, and this spec waits for it.
- Sizing: the whole book in IEF while the signal holds, else bills.
- Benchmark: IEF bought and held (`benchmark: IEF`).

## The result expected, and what refutes it

Expected: a positive mean excess over bills after costs, small in size, about 15 to 20 bp a month held, larger after 2015.

Refuted if the mean excess over bills after costs is at or below zero, or the deflated Sharpe ratio is below the harness's level. The rule trades twice a month, so costs matter.
