# The pound after UK stocks beat or trail US stocks

Draw `draw-1209234156`: an explore draw (`strategies`, `fx`, `monthly`). This thesis is committed before any test.

## In brief

- **Claim:** The pound rises after UK stocks in pounds trail US stocks, and falls after they beat them, as investors rebalance.
- **Rule:** At the start of each month, hold GBPUSD long when SPY's 21-day return beat EWU's in pounds, and short when it trailed.
- **Result:** -3.9% a year against bills' +1.8% from 2004 to 2026, with a Sharpe of -0.56 and a drawdown of 65%; rejected.

## The claim

At the start of each month, hold `GBPUSD` long (the pound against the dollar) when UK stocks, in pounds, trailed US stocks over the last 21 trading days, and short when they beat US stocks. The claim is that the pound then moves against the side whose stocks did better, by enough to beat bills after costs and tax.

No unit in the registry reads a foreign equity market's return to forecast a currency. The FX units read carry, value, momentum, skewness, the VIX, rates, the business cycle and time-of-day patterns.

## The mechanism

This is the uncovered equity parity of Hau and Rey (2006). Investors hold a target share of foreign equities, and they do not hedge all of the currency risk. When foreign stocks beat home stocks, the foreign share of each investor's portfolio grows past its target. To get back to the target, investors sell foreign stocks and repatriate the money, so they sell the foreign currency. So the currency of the market that did better falls.

Here the foreign market is the UK and the home market is the US. When UK stocks in pounds beat US stocks, UK and US investors who rebalance sell pounds for dollars, and the pound falls. When UK stocks trail, they buy pounds, and the pound rises.

The losers are the investors who must rebalance at once, such as pension funds and index-weighted mandates, and who pay the price impact of the flow that they make.

## The sources

- Hau, H. and Rey, H. (2006). Exchange Rates, Equity Prices, and Capital Flows. *Review of Financial Studies* 19(1). This is the main source. I did not read its sample end, so the spec gives only `published: 2006`. Its test is about monthly correlations and flows, not a trading rule with this exact window: the rule is this unit's own.
- Cenedese, G., Payne, R., Sarno, L. and Valente, G. (2016). What Do Stock Markets Tell Us about Exchange Rates? *Review of Finance* 20(3), online 31 July 2015. A summary of its abstract, not its verbatim text, says that over 42 countries currency moves are unrelated to the gaps between countries' equity returns. That is a reason to expect this rule to fail. Its full text is paywalled and was not read.

## The rule

- Ticker held: `GBPUSD`. Read only: `EWU` (iShares MSCI United Kingdom, in dollars) and `SPY` (the S&P 500, in dollars).
- The UK stocks' return in pounds is about `EWU`'s return in dollars less the pound's return in dollars. So the score is
  `return(SPY, 21) − (return(EWU, 21) − return(GBPUSD, 21))`,
  US stocks' return less UK stocks' return in pounds. With `side: sign`, a score above 0 holds the pound long, and a score below 0 holds it short, at the whole book.
- The window of 21 trading days is one month, the horizon of Hau and Rey's monthly data. There is no sweep.
- The pair earns its carry, and cash earns three-month bills. The benchmark is cash.

The ETFs close at 16:00 New York time, and Yahoo stamps the pair's daily close at 00:00 UTC of the next day. So at each decision the rule reads the last ETF close at or before the pair's bar. The gap is a few hours.

## The result expected, and what would refute it

Expected: a small positive excess over bills, and a Sharpe ratio above 0.3 after costs. Each month's position is the whole book in one pair, so the volatility is near the pound's, about 9% a year.

Refuted: a mean excess over bills at or below 0, or a verdict of `rejected`. Cenedese et al. lead me to expect this.

## The test

`uv run python scripts/backtest.py gbp-uk-equity-rebalancing`, one trial, with no sweep. The run is from 2 January 2004 to 8 December 2026, 5,962 daily periods, with the pair always held long or short at the whole book.

## The result

The verdict is `rejected`. The rule lost 3.9% a year, against bills' +1.8% a year, with a volatility of 9.4%, a Sharpe ratio of -0.57 and a maximum drawdown of 65%. It lost 60% in total. The record's cost metric is 0.11 over the run, from a position that turned from long to short in many months. That is far less than the 60% loss, so costs did not make the loss. Its alpha against the Carhart and FF5-plus-momentum factors was -5.5% a year, with almost no loading on any factor.

The thesis did not hold. The pound did not move against the market whose stocks did better over the month before. This agrees with the abstract of Cenedese et al. (2016), which finds currency moves unrelated to equity return gaps.

**After the source.** The harness split the run at 31 December 2006, Hau and Rey's year of publication. Before it, 779 periods, the Sharpe ratio was +0.01. After it, 5,183 periods, it was -0.43, and the mean excess over bills was below 0. So there was no edge after the source.

I did not test the opposite sign. It is a different thesis, fitted after this test, and it would be a new trial in this family.

## What the unit had to do without

- UK stocks in pounds are a proxy: `EWU`'s dollar return less the pound's. The ETF's dollar close and the pair's 00:00 UTC close are a few hours apart, so the proxy has noise from the pound's moves in those hours.
- Hau and Rey measure the rebalancing flow itself. This unit reads only the returns that cause it, not the flows.
- One pair. The grammar's `ticker()` reads one fixed ticker for every pair, so a rule that reads each pair's own country fund needs a new operator.

## Literature issues

- Hau and Rey (2006) and Cenedese, Payne, Sarno and Valente (2016): #2460.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -3.85% | -3.88% |
| Sharpe ratio, net | -0.552 | -0.556 |
| Maximum drawdown | -64.6% | -64.9% |
| Costs, of capital | 10.9% | 11.5% |
| Deflated Sharpe ratio | 0.004 | 0.004 |

The verdict does not change.
