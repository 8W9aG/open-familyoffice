# The pound after UK stocks beat or trail US stocks

Draw `draw-1209234156`: an explore draw (`strategies`, `fx`, `monthly`). This thesis is committed before any test.

## The claim

At the start of each month, hold `GBPUSD` long (the pound against the dollar) when UK stocks, in pounds, trailed US stocks over the last 21 trading days, and short when they beat US stocks. The claim is that the pound then moves against the side whose stocks did better, by enough to beat bills after costs and tax.

No unit in the registry reads a foreign equity market's return to forecast a currency. The FX units read carry, value, momentum, skewness, the VIX, rates, the business cycle and time-of-day patterns.

## The mechanism

This is the uncovered equity parity of Hau and Rey (2006). Investors hold a target share of foreign equities, and they do not hedge all of the currency risk. When foreign stocks beat home stocks, the foreign share of each investor's portfolio grows past its target. To get back to the target, investors sell foreign stocks and repatriate the money, so they sell the foreign currency. So the currency of the market that did better falls.

Here the foreign market is the UK and the home market is the US. When UK stocks in pounds beat US stocks, UK and US investors who rebalance sell pounds for dollars, and the pound falls. When UK stocks trail, they buy pounds, and the pound rises.

The losers are the investors who must rebalance at once, such as pension funds and index-weighted mandates, and who pay the price impact of the flow that they make.

## The sources

- Hau, H. and Rey, H. (2006). Exchange Rates, Equity Prices, and Capital Flows. *Review of Financial Studies* 19(1). This is the main source. I did not read its sample end, so the spec gives only `published: 2006`. Its test is about monthly correlations and flows, not a trading rule with this exact window: the rule is this unit's own.
- Cenedese, G., Payne, R., Sarno, L. and Valente, G. (2016). What Do Stock Markets Tell Us about Exchange Rates? *Review of Finance* 20(3), online 31 July 2015. Its abstract says that, over 42 countries, "exchange rate movements are in fact unrelated to differentials in country-level equity returns". That is a reason to expect this rule to fail. Its full text is paywalled and was not read.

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
