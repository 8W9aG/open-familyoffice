# The dollar after a year in which US stocks beat foreign stocks

Draw `draw-1230140204`: an explore draw for a quarterly strategy in the fx market. This thesis was written before any test. The unit is trial 2 in the family `gbp-uk-equity-rebalancing`, because it takes the opposite side of that unit's bet.

## In brief

- **Claim:** The dollar rises over the quarter after a year in which US stocks beat foreign stocks, and falls after a year in which they trailed.
- **Rule:** Each quarter, hold seven currencies long against the dollar when EFA beat SPY over 252 days, and short when it trailed.
- **Result:** +1.6% a year against bills' +1.8% from 2002 to 2026, with a Sharpe of +0.01 and a drawdown of 37%; rejected.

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

## The result

The harness says **rejected**. It ran on 2002-10-02 to 2026-12-29, 6,307 daily periods, with each pair's carry, its spread and IBKR's FX commission. This was the only run of the rule: no other window, side or fund was tried. The returns, Sharpe ratios and drawdowns are net of costs and before UK tax. The tax rules here don't cover short positions, so the verdict's excess is before tax too.

| | Strategy, net | Bills |
| --- | --- | --- |
| Total return | +46.0% | +53.8% |
| Return a year | +1.6% | +1.8% |
| Volatility | 7.5% | 0.1% |
| Sharpe ratio | +0.01 | — |
| Max drawdown | -36.8% | 0.0% |

- Deflated Sharpe ratio 0.153 over 2 trials, against the level 0.95: failed.
- StepM at a family-wise error of 10% doesn't reject a zero alpha: failed.
- Excess after costs: the monthly Sharpe ratio is 0.003 above the benchmark's, with a one-sided p of 0.486: failed.
- The look-ahead oracle was caught, and the drawdown is under the cap of 50%.
- Costs took 3.2% of capital over the whole test, so they did not cause the failure.
- The alpha against the five factors with momentum is +0.5% a year, with a standard error of 1.5%.

**The thesis did not hold.** The arithmetic mean excess over bills is above 0 only in name, at 0.0003% a period, and the compound return is below that of bills. The deflated Sharpe ratio is far below the level, which is a stated refutation.

## Where the return came from

These figures were worked out after the test, from the recorded daily returns and the stored prices. They change nothing in the verdict.

| Side | Quarters | Strategy | Bills over the same quarters |
| --- | ---: | ---: | ---: |
| Long the currencies, foreign stocks led | 38 | +34.9% | +27.7% |
| Short the currencies, US stocks led | 59 | +8.2% | +20.4% |

**The gains were in the known spells.** The rule made 36.9% from 2003 Q4 to 2008 Q3, 11.5% from 2014 Q1 to 2017 Q2 and 14.5% from 2018 Q3 to 2022 Q4. Those spells hold the dollar moves that the thesis named as known before the test. The rule lost 25.6% over 2009 to 2012: US stocks led for much of that time, and the dollar didn't rise.

**The signal is not only currency momentum.** `EFA` is priced in dollars, so the thesis warned that the two could be one signal. The rule's side matched the sign of the seven currencies' mean 252-day return in 54 of the 78 quarters in which all seven had a year of prices. That is 69%, so they overlap but are not the same.

**Both sides of the family's bet have now failed.** `gbp-uk-equity-rebalancing` bet that the stronger stock market's currency falls, and this unit bets that it rises. The windows, pairs and horizons differ, so this is no clean test of the sign. But it fits the finding, cited above, that currency moves are unrelated to the gaps between countries' equity returns.

The rerun of `gbp-uk-equity-rebalancing` with 2 trials is still rejected.

## What it had to do without

- **Foreign stock returns in their own currencies.** `EFA` in dollars mixes the foreign stock return with the currency's. The `wanted` entry in the spec asks for local-currency indices.
- **Each country's own stock market.** One signal drives all seven pairs, so the test holds one bet on the dollar and about 20 changes of side. It has little power.
- **Prices before late 2003 for six of the seven pairs.** Until then the book holds the yen alone, and `AUDUSD` joins only in 2006.
- **The flows themselves.** The rule reads the returns that should cause the flows, not the purchases of US stocks by foreigners.

## Literature

Issue #2460 covers Hau and Rey (2006) and Cenedese et al. (2016). No new issue was opened.
