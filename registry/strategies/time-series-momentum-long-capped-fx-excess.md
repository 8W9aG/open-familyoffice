# Time-series momentum, long only and capped, on seven major pairs, timed by their excess return

A revision of `time-series-momentum-long-capped-trend`, from draw-1216093716 (a revise draw in the FX market at a monthly horizon). It is a new trial in the `time-series-momentum` family. Every earlier unit stays published unchanged. This thesis was written before any test.

## In brief

- **Claim:** Timing seven major currency pairs on their one-year excess return, spot move plus carry, lets the capped long-only trend rule beat bills.
- **Rule:** Each month, hold each of seven major pairs long if its 252-day return plus its mean carry is positive, weighted by inverse volatility, capped at a third, else bills.
- **Result:** Return +1.0% a year against bills' +1.8% from 2003 to 2026, with a Sharpe ratio of −0.10 and a drawdown of 25%; rejected.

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

## The result

The test: `uv run python scripts/backtest.py time-series-momentum-long-capped-fx-excess --family`, on Yahoo's FX closes from 2003-06-03 to 2026-12-15 (6,129 periods), with idle cash at the three-month bill rate, each held pair's short-rate gap (#1081) and costs, before UK tax. The record starts in 2003, not in 1997 as `time-series-momentum-long-capped-fx-both`'s does, because the filter also reads a year of each pair's carry.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.002 against the level 0.95, over the family's 28 trials. StepM doesn't reject a zero alpha. The mean excess over the benchmark after costs and tax is −0.000168 a period, and the mean excess over cash is −0.000023 a period.

| Metric | This trial, net | `time-series-momentum-long-capped-fx-both`, net (1997 to 2026) | Buy and hold (USDJPY only until the others list, #1184) | 1/N of the seven, from each listing | Bills |
| --- | --- | --- | --- | --- | --- |
| A year | +1.0% | +1.6% | +5.2% | −2.3% | +1.8% |
| Volatility | 5.9% | 5.5% | 10.3% | | |
| Sharpe ratio | −0.10 | −0.09 | +0.39 | −1.03 | |
| Max drawdown | −24.8% | −23.6% | −32.4% | −46.4% | |

Mean gross exposure was 86.6%, against 70.7% for `time-series-momentum-long-capped-fx-both`, and the book held some pair in 94.7% of periods, against 86.8%. The carry term kept more pairs above the line. Turnover was 1.19% a rebalance. Costs came to 4.6% of capital and took 14% of the Sharpe ratio before costs, within Carver's limit of a third.

**After the source (2009-12-31).** Before the split (1,710 periods), the Sharpe ratio was 0.09 against the benchmark's 0.24. After it (4,419 periods, the same span as `time-series-momentum-long-capped-fx-both`'s), it was 0.25 against 0.74, with a mean excess of −0.000201 a period. `time-series-momentum-long-capped-fx-both` had 0.24 over that span. The edge did not hold after the source, and on the span that both trials share, adding the carry to the signal changed the Sharpe ratio by 0.01.

**The thesis was refuted.** It named a mean excess over bills after costs of 0 or less, or a net Sharpe ratio at or below −0.09, as refutations, and both apply: the book earned +1.0% a year against bills' +1.8%, with a Sharpe ratio of −0.10. Timing each pair on its excess return, as Moskowitz, Ooi and Pedersen do, kept the book invested more of the time but didn't make the trend in the seven majors pay. This agrees with `time-series-momentum-long-capped-fx-both`, with `fx-majors-tsmom-carry-agree`, and with Menkhoff, Sarno, Schmeling and Schrimpf, who find most currency momentum outside the majors.

**The family's trial count rose to 28.** The reruns of the family's members are committed with this trial, and they changed no verdict: every member was rejected before and stays rejected.

## What it did without

- **Forward rates.** The carry is the gap between OECD monthly three-month interbank rates, read as known at each bar, not the one-month forward discount that the sources use. The `wanted` entry for forward rates names the data that would close the gap.
- **Minor and emerging currencies.** The only tradable pairs are the seven majors.
- **A full 1/N column before each listing.** The buy-and-hold column holds only USDJPY until the others list (#1184).
- **A sum operator.** The grammar has none, so the signal is written as the return less zero less the carry term. The two are the same number.

## Literature issues opened

None. Its sources are reviewed already, in `docs/literature/time-series-momentum.md`, `docs/literature/currency-momentum.md` and `docs/literature/carry.md`.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +1.02% | +1.01% |
| Sharpe ratio, net | -0.104 | -0.106 |
| Maximum drawdown | -24.8% | -24.8% |
| Costs, of capital | 4.6% | 4.9% |
| Deflated Sharpe ratio | 0.001 | 0.000 |

The verdict does not change.
