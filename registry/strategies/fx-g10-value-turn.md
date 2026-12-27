# G10 five-year currency value, held only when momentum agrees

Draw `draw-1225023929`: a revise draw for `eurusd-real-value-turn` (`strategies`, `fx`, `quarterly`), in the family `fx-five-year-value`. This thesis is committed before any test.

## In brief

- **Claim:** A G10 currency far from its five-year value pays more than bills when it is held only after its momentum has turned.
- **Rule:** Each quarter, hold a dollar pair long if its base currency fell over 10% in five years and now rises, short if it rose over 10% and now falls, else bills.
- **Result:** Sharpe -0.17 and +1.3% a year, against bills' +1.8% a year, from 2001 to 2026, with a drawdown of 15%; rejected.

## The claim

A currency that is far from its five-year value reverts, and it pays to wait until the reversion has started. So hold a G10 dollar pair on its value side only when its 12-1 month momentum points the same way. Hold three-month bills in place of each other pair. Across seven pairs, this rule beats bills after costs and carry.

## What failed in `eurusd-real-value-turn`

`eurusd-real-value-turn` held the euro only when a 10% real misalignment and 12-1 month momentum agreed. It was rejected, with a Sharpe ratio of +0.00 and +1.4% a year against bills' +1.5%. Its write-up gives the cause:

- **Too few signals.** One pair gave seven held spans, about ten quarters in eighteen years. The rule held nothing after October 2018. So the test could not tell the result from no edge.
- **The filter itself did what it had to do.** The drawdown fell from 18.8% to 8.6%, and most of the value-trap quarters went to bills.

The write-up names the remedy: the same rule on the G10 pairs. This revision tests that. It changes the universe, and it changes the value score from real to nominal, because the grammar can't read a different CPI for each pair (#1188). It changes nothing else in the signal.

It is also a direct test of the filter on `fx-g10-value-band`, which holds the same seven pairs at the same band with no filter. That unit was rejected with a Sharpe ratio of −0.09.

## The mechanism

Asness, Moskowitz and Pedersen (2013) find that value and momentum returns correlate negatively in each asset class that they study, currencies included. Value says where a price should go. Momentum says if the price has started to go there. A currency that is cheap and still falls can become much cheaper, and its holder often pays carry in that time. A currency that is cheap and rises has passed the turn.

Taylor, Peel and Sarno (2001) give the reason for the band: real exchange rates revert to purchasing power parity faster when the misalignment is large.

The losers are the holders who sell a cheap currency late, after its long fall, and hedgers who must keep their positions through the turn.

**The reason for doubt.** `fx-g10-value-momentum` already combined the two signals on these seven pairs, by rank, and lost 1.1% a year. That rule is always fully invested. It holds a pair with a middle rank on each signal, and it can hold a pair whose two signals disagree. This rule holds neither. If the agreement of the signals has no value either, this rule fails too.

## The sources

- Asness, C. S., Moskowitz, T. J., & Pedersen, L. H. (2013). Value and momentum everywhere. *Journal of Finance*, 68(3), 929–985. Reviewed in `docs/literature/value-momentum-everywhere.md`. Its data end in July 2011 (sample end 2011-07-31), and the issue is June 2013 (published 2013-06-01). It is the main source of both signals. It does not test an agreement filter.
- Taylor, M. P., Peel, D. A., & Sarno, L. (2001). Nonlinear mean-reversion in real exchange rates. *International Economic Review*, 42(4), 1015–1042 (#1241).
- `eurusd-real-value-turn`, `fx-g10-value-band` and `fx-g10-value-momentum` in this registry.

**The dependency graph.** The thesis uses no edge. The report on `EURUSD` (`docs/tickers/EURUSD.md`, section 4) says that the latest build has no usable edge into that pair.

## The exact rule

- **Tickers:** `EURUSD`, `USDJPY`, `GBPUSD`, `AUDUSD`, `NZDUSD`, `USDCAD`, `USDCHF`.
- **Horizon:** `quarterly`. **Benchmark:** `cash`. **Family:** `fx-five-year-value`.
- **Value score `v`:** `0 − return(price, 1260)`. It is positive when the base currency fell over five years.
- **Momentum `m`:** `lag(return(price, 231), 21)`, the return over 231 bars that ends 21 bars ago.
- **Condition:** (`v > 0.10` and `m > 0`) or (`v < −0.10` and `m < 0`).
- **Sizing:** inverse volatility over 252 bars, `side: sign` on `v`, and at most 25% in each pair. The rest earns bills. A held pair earns or pays its carry.

All the parameters come from `eurusd-real-value-turn` or `fx-g10-value-band`. None is new, and none was tuned.

## The result expected, and what refutes it

Expected: a mean gross exposure between that of `eurusd-real-value-turn` (14%) and that of `fx-g10-value-band` (59%), a return above bills', and a smaller drawdown than `fx-g10-value-band`'s 22%.

The thesis is refuted if one of these is true:

- The net Sharpe ratio over bills is zero or below.
- The net Sharpe ratio is not above that of `fx-g10-value-band`, so that the filter adds nothing across the pairs.

A candidate must also pass the harness's checks, such as a DSR of 0.95 over the family's trials.

## The result

The test: `scripts/backtest.py fx-g10-value-turn --family`, on Yahoo Finance daily closes of the seven pairs, from 2001-10-02 to 2026-12-24 (6,573 daily periods). Idle cash earns FRED's three-month bill rate (`DTB3`), which is also the benchmark. Held pairs earn or pay their carry (#1081), and shorts pay the default borrow fee of 0.20% a year. The returns, Sharpe ratios and drawdowns are net of costs and before UK tax. The harness's tax rules do not cover short positions, so the comparison with bills is before tax too.

**Verdict label: rejected.**

- **Passed:** the look-ahead oracle, the drawdown cap and the position check (21.0% mean gross exposure).
- **Failed:** the deflated Sharpe ratio (DSR 0.021 against 0.95, over 10 trials), StepM, and the excess over bills (one-sided p 0.78 over 303 months).

The rerun of the family at the same date gives these records. They replace the older figures that the thesis quotes from the write-ups. No earlier verdict changed.

| Net, before tax | This unit | `fx-g10-value-band` (no filter) | `eurusd-real-value-turn` (one pair) |
| --- | --- | --- | --- |
| Start | 2001-10 | 2001-10 | 2009-01 |
| A year | +1.3% | +1.6% | +2.0% |
| Bills, a year, same span | +1.8% | +1.8% | +1.5% |
| Volatility | 2.8% | 4.7% | 3.6% |
| Sharpe ratio over bills | −0.17 | −0.02 | +0.15 |
| Max drawdown | −15.1% | −15.3% | −10.6% |
| Mean gross exposure | 21% | 59% | 15% |
| Time in the market | 44% | 75% | 15% |
| DSR, 10 trials | 0.021 | 0.098 | 0.317 |

**The thesis is refuted, on both of its conditions.** The net Sharpe ratio over bills is below zero. It is also below that of `fx-g10-value-band`. The exposure is in the expected range. The drawdown is not the improvement that the thesis expected: it is the same as the drawdown of the unfiltered rule, at about a third of the exposure.

**None of three periods beat bills.** The Sharpe ratio over bills was −0.44 from 2001 to 2007, −0.23 from 2008 to 2016 and −0.09 from 2017 to 2026. The largest loss was −5.5%, in the span held from January 2010 to April 2012.

**After the source.** After the sample end of Asness, Moskowitz and Pedersen (2011-07-31, 4,017 periods), the mean excess over bills was −0.002% a period. Before it, the mean excess was also −0.002% a period. So the rule had no edge in either part.

### Why it failed

A diagnostic outside the harness splits the value trades of all seven pairs by the filter. It counts each pair-quarter with a five-year move over 10%, takes the spot return on the value side over the next quarter, and leaves out carry, costs and sizing. It was run after the test, so it explains the result and is not evidence for a new rule.

| Value trades, spot only | Pair-quarters | Mean return a quarter | t | Share that gained |
| --- | --- | --- | --- | --- |
| Momentum agrees (this unit holds these) | 82 | −0.37% | −0.70 | 39% |
| Momentum disagrees (this unit skips these) | 200 | +0.39% | +1.10 | 50% |

- **The filter kept the worse trades.** The quarters that it skipped have the higher mean return. In five of the seven pairs, the skipped trades did better than the held trades. `USDCAD` and `USDJPY` are the exceptions.
- **Neither mean is significant.** The pairs share the dollar, so their returns are correlated, and the t-statistics above overstate the evidence. With one mean for each quarter, they are −0.77 (43 quarters) and +0.87 (71 quarters). So this result does not support the opposite rule.
- **The signals agree seldom.** They agreed in 82 of 282 pair-quarters. A currency that moved more than 10% over five years usually still moves the same way over the last year.
- **The euro result did not carry over.** `eurusd-real-value-turn` has a Sharpe ratio of +0.15 from eight held spans. On seven pairs over a longer sample, the same filter lost to bills. So the euro result is probably chance.

## What it did without

- **Real exchange rates.** The value score is nominal, but the parent's score is real. No CPI series for each pair's currency is registered, so `oecd-g10-cpi` is under `wanted`. The thesis cites #1188 for this limit, and that is wrong: #1188 added a read of another ticker's price, and it is closed. The change of score also means that the comparison with `eurusd-real-value-turn` is not of the universe alone. The comparison with `fx-g10-value-band` has the same score, pairs and sizing, so it does isolate the filter.
- **The quarter as the only horizon.** The source rebalances each month. A turn that comes in a quarter is acted on only at the start of the next one.
- **An own borrow fee for currencies.** FX shorts pay the default 0.20% a year (#554).

## Literature issues opened

None. Asness, Moskowitz and Pedersen (2013) is reviewed in `docs/literature/value-momentum-everywhere.md`, and Taylor, Peel and Sarno (2001) is #1241.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +1.27% | +1.27% |
| Sharpe ratio, net | -0.165 | -0.168 |
| Maximum drawdown | -15.1% | -15.2% |
| Costs, of capital | 0.9% | 1.0% |
| Deflated Sharpe ratio | 0.021 | 0.021 |

The verdict does not change.
