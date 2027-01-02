# Euro–dollar carry in calm currency markets

Draw `draw-1203092617`: a revise draw of `eurusd-carry` for a monthly strategy in the fx market. This is a new trial in `eurusd-carry`'s family, not a replacement. This thesis was written before any test.

## In brief

- **Claim:** EURUSD's carry pays in calm currency markets, so holding it only then beats bills and `eurusd-carry`.
- **Rule:** Each month, hold EURUSD on the side of the higher 3-month rate while its 21-day volatility is below its 252-day median, else bills.
- **Result:** Sharpe +0.12 against EURUSD's -0.17 from 2005 to 2026, with a drawdown of 25% against 39%; rejected.

## The claim

The carry on EURUSD pays in calm currency markets and loses its gains when FX volatility rises. So hold `eurusd-carry`'s side of the pair only while EURUSD's own one-month volatility is below its median of the last year, and hold bills otherwise. The gated rule earns more than bills after costs, and has a higher Sharpe ratio and a smaller drawdown than `eurusd-carry`.

## What failed in `eurusd-carry`

`eurusd-carry` held the high-rate side of EURUSD every month. It earned a Sharpe ratio of +0.14 net, the same as holding EURUSD, with a drawdown of 43% against 33%, and was rejected. Its thesis cited Menkhoff, Sarno, Schmeling and Schrimpf (2012) for where carry loses, in jumps of FX volatility, but the rule did nothing about it. This revision acts on that risk. It doesn't add pairs, because the grammar can read each pair's own carry now, but the draw is to revise the one-pair unit.

## The mechanism

Uncovered interest parity says the high-rate currency should fall by the rate gap. On average it falls by less, and the investor who holds it is paid for crash risk: carry positions unwind when FX volatility jumps, and the high-rate currency then falls fast (Menkhoff et al. 2012). Those losses cluster in volatile spells. If volatility persists, as it does at a horizon of weeks, then a month that starts in a calm market is less likely to hold an unwind, and a month that starts in a volatile market is more likely. Out of the market in volatile spells, the rule gives up some carry and avoids most of the crash. The ones who lose to it are carry holders who stay in through the unwind, and the ones who pay the premium in calm months are hedgers into the low-rate currency.

Earlier calm filters on single carry currencies (`aud-calm-filter`, `yen-calm-filter`) gated on the VIX, equity volatility, and were rejected. This rule gates on the volatility of the currency pair itself, which is the factor that the paper names (global FX volatility), here read on the one pair held.

## The sources

- Menkhoff, L., Sarno, L., Schmeling, M. and Schrimpf, A. (2012). Carry trades and global foreign exchange volatility. *Journal of Finance* 67(2), 681–718. Reviewed in `docs/literature/carry-fx-volatility.md`. Innovations in global FX volatility explain more than 90% of the spread in returns across five carry portfolios. Sample end: August 2009 (their data run from November 1983 to August 2009). Published: 2012.
- Koijen, Moskowitz, Pedersen and Vrugt (2018), *Carry*, reviewed in `docs/literature/carry.md`: `eurusd-carry`'s source for the signal.

## The exact rule

- Ticker: EURUSD. A held pair earns the euro rate less the dollar rate each day, and a short pays it (#1081).
- Horizon: monthly, on daily bars.
- Score: `carry`, the euro area's 3-month rate less the US's, as known at the bar (`IR3TIB01EZM156N` less `IR3TIB01USM156N`, the same series as `eurusd-carry`). Long when above zero, short when below (`side: sign`).
- Gate: `volatility(price, vol_window) < median(volatility(price, vol_window), regime_window)`, with `vol_window: 21` and `regime_window: 252`. That is: the standard deviation of EURUSD's last 21 daily changes is below its median over the last 252 days. When the gate is shut, the book is in bills.
- Sizing: `weights: equal`, `side: sign`.
- Benchmark: the default, EURUSD bought and held.
- Source split: at the paper's sample end, 2009-08-31.

## The result expected, and what refutes it

Expected: the book in bills about half the months, a net Sharpe ratio above `eurusd-carry`'s +0.14, a maximum drawdown well below its 43%, and a mean excess over bills above zero.

Refuted if the mean excess over bills after costs is at or below zero, or the net Sharpe ratio is at or below `eurusd-carry`'s +0.14, or the deflated Sharpe ratio is below the harness's level.

## The result

The test: `scripts/backtest.py eurusd-carry-calm-fx`, on Yahoo's daily EURUSD from 2005-01-04 to 2026-12-02 (5,685 periods), with both rates as known at the time, the pair's carry, idle cash at the three-month bill rate and IBKR's FX commission. The gate needs 21 + 252 days of prices, so the run starts a year after `eurusd-carry`'s. The family now has 2 trials, so `eurusd-carry` was run again with `--family`. Its verdict stays rejected, and its record now gives a net Sharpe ratio of +0.01 and a drawdown of 40% from 2003.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.546 against the level 0.95, over 2 trials. StepM doesn't reject a zero alpha. The mean excess over EURUSD after costs is +0.000060 a period, and over cash +0.000015.

| Metric | Strategy, net | EURUSD bought and held |
| --- | --- | --- |
| Total | +56.5% | +0.6% |
| A year | +2.1% | +0.0% |
| Volatility | 5.7% | 11.1% |
| Sharpe ratio | +0.07 | −0.11 |
| Max drawdown | −23.3% | −38.6% |

The book was in the market 54% of the days, with a mean gross exposure of 54%. Costs came to 17.4% of capital, and took 26% of the Sharpe ratio before costs.

**After the source.** The paper's sample ends on 2009-08-31. Over the 4,492 periods after it, the rule's Sharpe ratio was +0.35 against EURUSD's −0.07, with a mean excess of +0.010% a period. Before it, over 1,193 periods, the rule's mean excess over EURUSD was below zero. So the gate held up after the source's date, but the span before it is short and holds 2008.

**The thesis did not hold.** It named three refutations. The mean excess over bills is above zero, so the first doesn't apply. The net Sharpe ratio is +0.07, below the +0.14 that `eurusd-carry`'s write-up gave, so the second applies. Against `eurusd-carry`'s rerun record, +0.01 from 2003, the gated rule is higher, but the spans differ by a year. The DSR is under the level, so the third applies. The gate did what the mechanism said about risk: it halved the volatility and cut the drawdown from 40% to 23%. It didn't make the carry pay enough to tell from luck.

## What it did without

- **Global FX volatility.** The paper's factor is the mean absolute daily change across many currencies. The rule reads one pair's own volatility, which misses an unwind that starts in other pairs. The `wanted` entry asks for the cross-section or an implied-volatility index.
- **A cross-section of carry.** One pair, as in `eurusd-carry`.
- **The early years.** Yahoo's EURUSD starts in December 2003, and the gate needs a year more.
- **A tick check.** The harness flags bad ticks in 2008's EURUSD bars, moves of up to 17% in a day, which may be data errors.

## Literature issues opened

None. Both sources are reviewed already (`docs/literature/carry-fx-volatility.md`, `docs/literature/carry.md`).

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +2.65% | +2.64% |
| Sharpe ratio, net | +0.172 | +0.170 |
| Maximum drawdown | -20.1% | -20.2% |
| Costs, of capital | 2.9% | 3.2% |
| Deflated Sharpe ratio | 0.496 | 0.493 |

The verdict does not change.

## Rerun with no hole in the interbank rates (2027-01-01, #2764)

ALFRED kept no vintage of the OECD's interbank rates for months at a time. The store now dates each value in such a hole by the series' usual lag, which is an estimate. The old run read a stale rate where ALFRED kept no vintage: until 2018 for the euro, for months in 2013 and 2014 for the other currencies, and in 2022 and 2023 for the franc. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +2.64% | +2.36% |
| Sharpe ratio, net | +0.170 | +0.120 |
| Maximum drawdown | −20.2% | −25.3% |
| Deflated Sharpe ratio | 0.493 | 0.497 |

The verdict does not change.
