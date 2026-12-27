# The yen against the dollar with the last quarter's move in the US ten-year yield

## In brief

- **Claim:** The yen keeps moving against the dollar with the last quarter's change in the US ten-year yield, so following that change beats holding the pair.
- **Rule:** Each month, hold JPYUSD long when the US ten-year yield fell over 63 daily values and short when it rose.
- **Result:** Sharpe -0.28 against JPYUSD's -0.19 from 1996 to 2026, with a drawdown of 47% against 54%; rejected.

## The claim

At the start of each month, hold JPYUSD (the Japanese yen, bought with US dollars) long when the US ten-year Treasury yield is lower than 63 daily values before, and short when it is higher. From the start of the data to now, this earns a higher Sharpe ratio than JPYUSD bought and held, after spreads, commissions and carry.

## The mechanism

The yen is the usual funding currency. Japan's long rates were held near zero for most of the sample, and from 2016 to 2024 the Bank of Japan pinned its ten-year yield. So the gap between US and Japanese long yields moves mostly with the US yield. A wider gap pays more to Japanese life insurers and pension funds that hold Treasuries unhedged, and to carry traders who borrow yen. When the US yield rises, money flows out of the yen. When it falls, those investors hedge or bring money home, and the yen gains. US long yields move in long cycles with the Federal Reserve's policy path, and the market does not price the whole cycle at its first step. So a quarter in which the yield fell tends to be followed by a month in which the yen keeps gaining, and a quarter in which it rose by a month in which the yen keeps losing. The holders of yen who stay long through a rise of US yields, and the carry traders who stay short through a fall, lose to the rule.

## The sources

- The carry review ([carry](../../docs/literature/carry.md), Koijen, Moskowitz, Pedersen and Vrugt) gives the channel: a currency's expected return moves with its rate gap. This rule uses the change in the long-rate gap, not its level, and reads it from the US yield alone. No source states this rule. The step from the channel to the rule is this thesis's own, so the spec sets no `source` and the thesis gives no sample end or publication date.
- `fx-dollar-yield-slope` (rejected) timed three dollar pairs, the yen among them, with the level of the US ten-year less three-month spread. `cad-rate-gap-change` and `fx-carry-change` (both rejected) timed pairs with the change in the short-rate gap. This unit reads the change in the long yield on the yen alone, so it is a new family, not a revision of any of them.
- No ticker report covers JPYUSD. This run is unattended, so no paper was searched for it.

## What the dependency graph says

The draw suggested two edges into JPYUSD from the build as of 2020-01-01: from Altria's stock (MO) at a lag of two days with a positive sign, and from FRED's DEXJPUS at a lag of five days with a negative sign. DEXJPUS is the same price quoted the other way, so that edge says the pair reverts over a few days. Neither fits a monthly rule. The build's usable edges into JPYUSD (`registry/graphs/suggested-edges.json`) hold none from a US yield. So the thesis uses none of the graph's edges, and it neither agrees nor disagrees with them.

## The exact rule

- Ticker: JPYUSD. A held pair earns the Japanese three-month rate less the US one each day (the ticker's `rates`), and a short pays it. Benchmark: JPYUSD bought and held (the default).
- Rebalance: monthly, on daily bars.
- Score: `difference(lag(series(fred.DGS10), quarter), series(fred.DGS10))`, with `quarter: 63`: the ten-year yield 63 of its daily values before, less the yield now, each read as it was public then. It is above zero when the yield fell.
- Sizing: the whole book on the side of the score's sign (`side: sign`): long JPYUSD when the yield fell, short when it rose.
- No parameter was tuned. 63 daily values is a quarter, the span that `cad-rate-gap-change` and `fx-carry-change` used.

## The result expected, and what refutes it

Expected: a Sharpe ratio above JPYUSD's, because the rule is short the yen in 2005 to 2006, 2013, 2021 to 2022 and 2024, when US yields rose and the yen fell, and long in 2007 to 2008 and 2010 to 2012, when they fell and the yen gained. A short also earns the carry, which is positive for most of the sample. The rule may lose when the yen moves on its own news, such as the end of the Bank of Japan's yield control in 2024, and in the quarters when yields turn.

Refuted if the net Sharpe ratio is not above JPYUSD's, or if it is not above zero.

## The test

`uv run python scripts/backtest.py jpy-us-ten-year-fall` ran the spec from 1996-11-01, the first JPYUSD bar, to 2026-12-17, over 7,813 daily bars. The harness charged the pair's quoted spread and IBKR's FX commission, and the carry of each side. This is the family's only trial.

## The result

The verdict is **rejected**. The rule lost 1.3% a year, with a Sharpe ratio of −0.28. JPYUSD bought and held lost 0.3% a year, with a Sharpe ratio of −0.19. The rule's largest loss was 46.6%, against 53.7% for the pair. The deflated Sharpe ratio is 0.06 against the level of 0.95. StepM does not reject a zero alpha. The mean excess over the benchmark after costs is below zero. Costs were small, at a turnover of 2.6% a day.

The thesis did not hold. Its two tests both fail: the Sharpe ratio is not above JPYUSD's, and it is not above zero. Split by span, from the daily series of the record and before bills:

| Span | Rule, a year | Rule, Sharpe | JPYUSD, a year | JPYUSD, Sharpe |
| --- | --- | --- | --- | --- |
| 1996 to 2006 | −1.5% | −0.14 | +2.5% | +0.23 |
| 2007 to 2012 | +0.5% | +0.03 | +6.5% | +0.39 |
| 2013 to 2019 | −1.4% | −0.16 | −2.9% | −0.31 |
| 2020 to 2026 | +0.8% | +0.08 | −5.1% | −0.55 |

The rule did better than the pair only in the two spans in which the yen fell, because it was short for part of them. In 2007 to 2012, when US yields fell and the yen rose, the rule was long for only part of the rise, and it gained almost nothing. So the change in the yield over a quarter does not lead the yen by a month. The yield and the yen move together in the same month, and what is left a month later is noise. The rule is the yen's own trend with a delay, plus the carry of each side, and the pair's 47% drawdown stays.

## What it had to do without

- **Japan's ten-year yield.** The rule reads the US yield alone, on the view that Japan's long yield moved little. That view fails from 2022, when Japan's yield rose to about 2% and the Bank of Japan ended its yield control. The gap of the two yields would be the true signal. The OECD's monthly IRLTLT01JPM156N on FRED gives it, and it is recorded under `wanted`.
- **Hedging flows.** The mechanism rests on Japanese investors' hedge ratios and carry positions, which no registered dataset gives. The CFTC's report for the yen futures (6J) would give the speculators' position. The registry's `cftc-cot` covers only the euro of the currency futures.

## Literature issues

None opened. The thesis rests on the carry review, which `docs/literature/carry.md` already covers. This run was unattended, so no new source was searched for.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -1.28% | -1.29% |
| Sharpe ratio, net | -0.281 | -0.282 |
| Maximum drawdown | -46.6% | -46.7% |
| Costs, of capital | 9.7% | 10.0% |
| Deflated Sharpe ratio | 0.062 | 0.061 |

The verdict does not change.
