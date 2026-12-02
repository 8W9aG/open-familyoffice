# Gold against silver when their ratio stretches, hourly

Draw `draw-1202100642`: an explore draw for an hourly strategy in the commodities market. This thesis was written before any test.

## The claim

Gold and silver respond to much of the same news, so when the gold-to-silver ratio stretches more than two standard deviations from its recent mean within hours, the stretch partly reverses. So when it does, hold the cheap metal long and the dear one short in equal halves, until the stretch passes. The pair earns a positive return after costs, with little exposure to precious metals as a whole.

## The mechanism

A large order in one metal's market, such as a fund buying silver or a dealer hedging gold, moves that metal's price before arbitrage across the two catches up. Liquidity providers who take the other side are paid when it does. Gatev, Goetzmann and Rouwenhorst find that pairs whose prices moved together revert after they diverge, and that the profit is pay for that liquidity. The ones who lose to the rule are the hurried traders whose orders stretch the ratio.

## The sources

- Gatev, E., Goetzmann, W. N. and Rouwenhorst, K. G. (2006). Pairs trading: Performance of a relative-value arbitrage rule. *Review of Financial Studies* 19(3), 797–827. Reviewed in `docs/literature/pairs-trading.md`. They open a pair at a two-standard-deviation divergence, on daily stock prices.
- An earlier idea for this draw was gold's move around the London afternoon price fix (Caminschi and Heaney 2014, *Journal of Futures Markets* 34(11), 1003–1039). Their summaries report information leaking around the fix and higher volatility, not a reliable direction, and the fix was replaced in March 2015, before Yahoo's hourly sample. So it wasn't tested.

## The exact rule

- Tickers: GLD and SLV, Yahoo's hourly bars, with their quoted spreads of 1 and 2 bp (#1198).
- Horizon: hourly.
- Signal: the z-score over the last `window: 140` hourly bars (about four weeks) of `difference(ratio(ticker(GLD), price), ratio(price, ticker(SLV)))`. On GLD it reads 1 − r, and on SLV, r − 1, where r is GLD's close over SLV's. So the two legs' z-scores are opposite, and `side: sign` holds SLV long and GLD short when gold is dear, and the reverse.
- Entry: hold while the z-score is above `entry: 2` or below `entry_low: -2`, each leg on its own score. Otherwise bills.
- Benchmark: the default, 1/N of the two held long.

Yahoo keeps about two years of hourly bars, so the test has little power.

## The result expected, and what refutes it

Expected: a positive mean return before costs on the held hours, and a positive mean return after costs.

Refuted if the mean return after costs is at or below zero, or the deflated Sharpe ratio is below the harness's level.
