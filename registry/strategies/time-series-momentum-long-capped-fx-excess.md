# Time-series momentum, long only and capped, on seven major pairs, timed by their excess return

A revision of `time-series-momentum-long-capped-trend`, from draw-1216093716 (a revise draw in the FX market at a monthly horizon). It is a new trial in the `time-series-momentum` family. Every earlier unit stays published unchanged. This thesis was written before any test.

## What failed in `time-series-momentum-long-capped-trend`

It holds those of SPY, TLT, GLD, USO, EURUSD and BTC-USD whose return over the last 252 weekday bars is above zero, weighted inverse to their volatility, each capped at a third. It is rejected: on its latest record (`backtests/time-series-momentum-long-capped-trend.json`) its DSR is 0.764 over the family's 27 trials, and its mean excess over 1/N after costs and tax is negative.

Its two FX revisions moved the rule to currencies and failed too:

- `time-series-momentum-long-capped-fx` holds only foreign currencies against the dollar, so it can't hold the dollar. It is rejected with a negative Sharpe ratio.
- `time-series-momentum-long-capped-fx-both` adds USDJPY, USDCAD and USDCHF, so the book can hold the dollar. On its latest record (`backtests/time-series-momentum-long-capped-fx-both.json`, 1997-12-02 to 2026-12-15) it earned +1.6% a year net, with a Sharpe ratio over bills of −0.09 and a drawdown of −23.6%. After 2009 its Sharpe ratio was 0.24 against 1/N's 0.74.

Each of these units times a pair on its spot return alone. A held pair earns or pays its short-rate gap (#1081), so the book's return is the spot move plus the carry, but its signal sees only the spot move. Moskowitz, Ooi and Pedersen time each contract on its own excess return over the past 12 months. For a currency forward, that excess return is the spot move plus the rate gap. So the earlier rule can hold a pair whose spot rose a little but whose carry cost more than the rise, which is a pair that lost money for the holder over the year. It can also leave out a pair whose spot fell a little but whose carry paid more than the fall.

## The claim

Timed by its one-year excess return, the spot move plus its carry, the capped long-only rule on the seven major pairs earns above dollar bills after costs and tax, and does better than `time-series-momentum-long-capped-fx-both`, which timed them on the spot move alone.

## The mechanism

Time-series momentum in a forward comes from slow reaction to news about the currency's value and its rates (Moskowitz, Ooi and Pedersen). The investor holds the forward, not the spot, so the trend that pays is the trend in the forward's return. A high-rate currency whose spot drifts down by less than its carry is still a winning forward position, and the earlier rule left it out. A low-rate currency whose spot drifts up by less than the carry it costs is a losing position, and the earlier rule held it. Who loses: the hedgers and the slow holders on the other side of the forward, as in the source.

## The sources

- Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`: "The sign of the contract's excess return over the past k months", with k = 12, held one month. Its sample ends in 2009, and it was published in 2012.
- Menkhoff, Sarno, Schmeling and Schrimpf (2012), reviewed in `docs/literature/currency-momentum.md`: they measure currency momentum on excess returns, from spot and one-month forward rates. They find most of it in minor currencies, which this book can't hold.
- Koijen, Moskowitz, Pedersen and Vrugt (2018), reviewed in `docs/literature/carry.md`: in currencies, carry is the rate gap, and it predicts the return (Table VI).
- `time-series-momentum-long-capped-fx-both`'s run, above.

## What the dependency graph says

No ticker report exists for the seven pairs. The only report on one of their currencies against the dollar is `docs/tickers/CADUSD.md` (`data_through: 2026-12-11`), the inverse of USDCAD, and its section 4 says the latest build has no usable edge into CADUSD. This thesis uses no graph edge.

## The exact rule

`time-series-momentum-long-capped-fx-both`'s spec with one change: the filter and the score are the pair's one-year excess return, not its spot return.

- The tickers: EURUSD, GBPUSD, AUDUSD, NZDUSD, USDJPY, USDCAD and USDCHF.
- The excess return: `return(price over weekdays, 252) + mean(carry, 252) / 100`. `carry` is the pair's base short rate less its quote short rate, in percent a year, as known at each bar (#1415). Its mean over the last 252 bars is the rate gap the pair earned over that year, in percent a year, so dividing by `hundred: 100` puts it on the scale of the return.
- At the start of each month, hold the pairs whose excess return is above zero, weighted inverse to their volatility over the last 252 bars, scaled to a gross of 1, each capped at a third (`third: 0.3333`). The rest stays in dollar bills. Each held pair earns or pays its carry (#1081).
- `family: time-series-momentum`. Benchmark: 1/N of the seven.

The grammar has no sum, so the filter is written `return > 0 − mean(carry)/100`, that is `gt(return, difference(zero, ratio(mean(carry), hundred)))`.

## The result expected, and what refutes it

Expected: a mean excess over bills above zero after costs and tax, and a net Sharpe ratio above `time-series-momentum-long-capped-fx-both`'s −0.09 on its latest record.

Refuted if the mean excess over bills after costs and tax is zero or less, or the net Sharpe ratio is at or below −0.09.
