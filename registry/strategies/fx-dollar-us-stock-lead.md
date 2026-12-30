# The dollar after a year in which US stocks beat foreign stocks

Draw `draw-1230140204`: an explore draw for a quarterly strategy in the fx market. This thesis was written before any test. The unit is trial 2 in the family `gbp-uk-equity-rebalancing`, because it takes the opposite side of that unit's bet.

## The claim

The dollar rises over the quarter that follows a year in which US stocks beat foreign developed stocks, and falls after a year in which they trailed. A rule that takes that side of seven currencies against the dollar earns more than three-month Treasury bills after costs and carry.

## The mechanism

Investors chase returns. When US stocks have beaten foreign stocks for a year, investors in Europe, Japan and elsewhere move money into US stocks. Many don't hedge the currency, so they buy dollars. Asset allocation is slow: committees meet each quarter or each year, so the flow goes on for months after the returns that caused it. After a year of foreign gains the flow turns, and the dollar falls.

Those who lose are the investors who rebalance to fixed weights, and the companies that must trade currency at any price. They sell the dollar to the return chasers too early.

There are reasons to doubt it:

- Uncovered equity parity (Hau and Rey 2006) says the opposite. Investors who rebalance sell the currency of the market that did better.
- Cenedese, Payne, Sarno and Valente (2016) find currency moves unrelated to the gaps between countries' equity returns.
- `EFA` is priced in dollars, so a rise of the dollar lowers its return. The signal is therefore part currency momentum, and `fx-majors-tsmom` was rejected.
- One signal drives all seven pairs, so this is one bet on the dollar, not seven.

## The sources

This run was unattended, so it read no web page. No source is known here that states this rule, so the spec gives no `source` and no date.

- Hau and Rey (2006), "Exchange Rates, Equity Prices, and Capital Flows", *Review of Financial Studies* 19(1), and Cenedese, Payne, Sarno and Valente (2016), "What Do Stock Markets Tell Us about Exchange Rates?", *Review of Finance* 20(3). Both argue against the claim. Neither was read for this thesis: they are cited from the write-up of `gbp-uk-equity-rebalancing`. Issue #2460 asks for their review.

**What was known before the test.** `gbp-uk-equity-rebalancing` bets on rebalancing with a 21-day window on one pair. It lost 3.9% a year, with a Sharpe ratio of -0.56. That loss is one reason to try the other side, so this unit has hindsight, and it is counted as a trial in that family. The broad paths were known too: foreign stocks led while the dollar fell from 2003 to 2007, and US stocks led while the dollar rose from 2014 to 2015 and in 2021 to 2022. A good result from those years is weak evidence.

## What the dependency graph says

The reports on `AUDUSD`, `CADUSD` and `EURUSD` say that no usable edge leads into them. The other four tickers have no report. The thesis uses no edge, and the graph gives it no support.

## The exact rule

- Tickers held: EURUSD, GBPUSD, AUDUSD, NZDUSD, JPYUSD, CADUSD and CHFUSD, each the price of one currency in dollars. Each earns or pays its carry, and pays its spread and IBKR's FX commission.
- Tickers read: `EFA` (developed stocks outside North America, in dollars) and `SPY` (the S&P 500).
- Horizon: quarterly, on daily bars.
- Score, the same for each pair: `return(EFA, 252) − return(SPY, 252)`. The window is one year, the usual one for trends. No other window will be tried.
- Sizing: equal weights, `side: sign`. All seven currencies are held long when foreign stocks led, and all short when US stocks led.
- Benchmark: cash, because the book is long or short the dollar and has no constant side.

## The result expected, and what refutes it

Expected: a net Sharpe ratio from 0 to 0.3, with most gains in long spells of one side, and losses at turns.

Refuted if the mean excess over bills is at or below 0, or if the deflated Sharpe ratio is below the harness's level.
