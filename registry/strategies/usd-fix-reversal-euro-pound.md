# The dollar around the European fixes, in the two cheapest pairs

## In brief

- **Claim:** Traded in the two 1 bp pairs, the dollar's rise before the ECB fix and fall after the London fix keeps more of its move after costs.
- **Rule:** Each hour, hold EURUSD and GBPUSD short from 08:00 to 14:00 Frankfurt time and long from 16:00 to 22:00 London time, else bills.
- **Result:** Sharpe -0.75 and -100.0% a year, against bills' +1.8% a year, from 2003 to 2026, with a drawdown of 100%; rejected.

## The claim

The US dollar rises against the euro and the pound from the European open to the ECB fix, and falls from the London 4 p.m. fix to the end of the New York day. A rule that holds EURUSD and GBPUSD short (long the dollar) in the first window, long (short the dollar) in the second, and bills at other times, keeps more of that move after costs than `usd-european-fix-reversal` did, because each fill costs half as much.

## What failed before, and what this revision changes

It is a `revise` draw on hourly `fx`, a new trial in the family of `usd-european-fix-reversal` (#1217). That unit held USDCHF and USDCAD in the same two windows. It was rejected: Sharpe −5.72 and −16.9% a year from 2024 to 2026. The pattern before costs was positive but small, about 1 bp a day. The costs took about 9 bp a day: four fills a day at 2 bp of quoted spread each (costs were 499% of the Sharpe ratio before costs).

So the cost of each fill is what failed. This revision changes the pairs only, and keeps the hours that come from the paper:

- **EURUSD and GBPUSD quote 1 bp of spread**, against 2 bp for USDCHF and USDCAD (tastyfx, `registry/tickers/*.yaml`, #1175). The four fills a day then cost half as much.
- **They are the European currencies.** The paper finds the dollar's rise before the ECB fix strongest against the European currencies, and the Canadian dollar's "more muted". The euro is the currency of the ECB fix itself, and the pound is the currency of the London fix's home market.
- The yen also quotes 1 bp, but the paper finds it "the sole exception" after the London fix, so it stays out.

These pairs were not chosen on a result: no backtest of them in these windows has run.

## The mechanism

Krohn, Mueller and Whelan (2021) find a W-shaped intraday pattern in the dollar. Dealers buy dollars before the main benchmark fixes to hedge the fixing orders that customers place, such as index funds and corporates that trade at the fix rate. That buying pushes the dollar up before the fix. After the fix, dealers unload the inventory, and the dollar reverts. The paper's order-flow results support inventory risk as the cause: a pre-fix order imbalance is followed by a post-fix reversal of about 2.5 to 3.5 basis points. Those who lose to the rule are the customers who trade at the fix and pay for the dealers' inventory risk.

## The sources

- Krohn, I., Mueller, P. and Whelan, P. (2021). Foreign Exchange Fixings and Returns Around the Clock. Bank of Canada Staff Working Paper 2021-48, October 2021. Its sample is "January 1999 until December 2019", so its sample end is 2019-12-31, as the parent's write-up records. The parent's write-up gives the windows and quotes used here; this run read no external page (an unattended run, #1528). Yahoo's hourly bars start in 2024, so the whole sample is after the source.
- Issue #1740 already asks for a review of the paper, so no new literature issue is needed.

## What the dependency graph says

Nothing that bears on the rule. The graph (`registry/graphs/all.json`, built 2026-12-08) holds `EURUSD=X` and `GBPUSD=X`, but it is built from daily closes, so its edges give lags in days. The rule acts on the hour of the day, within one day, so it uses no edge, and it neither agrees nor disagrees with one.

## The exact rule

- Tickers: `EURUSD` and `GBPUSD`, Yahoo Finance's hourly bars. Both quote the foreign currency in dollars, so a long position is short the dollar.
- Horizon: hourly.
- Gate, as in the parent: `(clock(Europe/Berlin) >= $pre_start and clock(Europe/Berlin) < $pre_end) or (clock(Europe/London) >= $post_start and clock(Europe/London) < $post_end)`, with `pre_start: 7`, `pre_end: 13`, `post_start: 15`, `post_end: 21`. A rule acts at a bar's start and fills at its close, so the first window holds from 08:00 to 14:00 Frankfurt time, and the second from 16:00 to 22:00 London time.
- Score: `difference(clock(Europe/Berlin), $mid)`, with `mid: 14`: the parent's score with its sign turned, because these pairs have the dollar as the quote currency. It is below 0 in the first window (short the pairs, long the dollar) and above 0 in the second (long the pairs, short the dollar).
- Sizing: equal shares, `side: sign`, half the book in each pair in the windows, else bills.
- Benchmark: cash (three-month bills).
- Costs: the pairs' quoted spreads, 1 bp each, and their carry (`fxcarry`).

## The result expected, and what refutes it

Expected: a return before costs near the parent's, about 1 bp a day, perhaps more if the euro and the pound move more around the European fixes than the franc and the Canadian dollar. The costs fall to about 4.5 bp a day. So the net return is still most likely below bills, but by less than the parent.

Refuted: a return before costs that is not positive, which says the dollar didn't rise before the ECB fix and fall after the London fix against the euro and the pound over this sample. A net return that is still below bills refutes the rule as a trade at these spreads, even if the pattern holds before costs.

## The result

The test: `scripts/backtest.py usd-fix-reversal-euro-pound`, on Yahoo's hourly `EURUSD=X` and `GBPUSD=X` bars from 2024-02-15 to 2026-12-11 (17,464 periods). Idle cash earned the three-month bill rate, a held pair earned or paid its carry (#1081), and costs came from the quoted spreads of 1 bp each (#1175) and IBKR's spot-FX commission.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.000 against the level 0.95, over the family's two trials. StepM doesn't reject a zero alpha, and the mean excess over cash is −0.000038 a period.

| Metric | This revision, net | Parent (rerun), net | Bills |
| --- | --- | --- | --- |
| Total | −41.9% | −40.5% | +12.9% |
| A year | −17.5% | −16.8% | +4.4% |
| Volatility | 4.6% | 3.9% | 0.2% |
| Sharpe ratio | −5.15 | −5.90 | n/a |
| Max drawdown | −42.0% | −40.6% | 0.0% |
| Costs, share of capital | 52.9% | 65.0% | |
| Costs' share of the Sharpe ratio before costs | 523% | 273% | |

Mean gross exposure was 50.4% and turnover 16.9% an hour, the same four fills a day as the parent.

**The thesis did not hold.** The costs fell by less than expected, and the move before costs fell by more:

- **The costs fell by a fifth, not by half.** Each fill pays half the quoted spread and IBKR's spot-FX commission, 0.2 bp with a minimum of USD 2 an order (`open_familyoffice/costs/costs.py`). On USD 100,000 of starting capital, each pair is about USD 25,000 a fill, so the minimum is about 0.8 bp, more than the half spread. The fill cost fell from about 1.8 bp to 1.3 bp, and it grows in basis points as the capital falls. So halving the spread didn't halve the cost.
- **The move before costs was smaller in the euro and the pound.** The trading-speed check sums the returns before costs. From it, the summed return before costs was about +10% of capital here, against about +24% for the parent. About 6% of each is the bills on the idle half of the book. That leaves about +4% from the pattern and the carry over 2.8 years, about 0.5 bp a day, against about +18%, about 2.5 bp a day, for USDCHF and USDCAD. The thesis expected the European currencies to move at least as much as the parent's pairs. Over this sample they moved less.

The pattern is still positive before costs in both pairs, so the result doesn't refute the pattern. It refutes the rule as a trade, at these costs, for a second time.

**After the source.** The source's sample ends on 2019-12-31, so all 17,464 periods are after it. The out-of-sample report gives a Sharpe ratio of −4.20 after the date, and the mean excess over cash isn't above 0. The net edge didn't hold after the source.

**The family.** The rerun of `usd-european-fix-reversal` now counts two trials. Its verdict stays rejected. Its Sharpe ratio is now −5.90 over data to 2026-12-11.

## What it had to do without

- **A long sample.** Yahoo keeps about 730 days of hourly FX bars, so the test covers 2024–2026 only. It can't check the pattern in the paper's own sample, and it covers no crisis.
- **The exact fix times.** Hourly bars can't hold to the ECB fix at 14:15 Frankfurt time, so the first window ends at 14:00.
- **A fill cost below the commission minimum.** At this capital, the USD 2 minimum is the larger part of each fill's cost. A larger book, or a venue with no minimum, such as CME's euro and pound futures, would cost less a fill. The next revision in the family should cut the fills a day or trade a cheaper instrument, not change the pairs again.

## Datasets wanted

Recorded under `wanted` in the YAML: Dukascopy's hourly FX bars from 2003, which would give a test of about twenty years that overlaps the paper's sample.

## Literature issues opened

None. Issue #1740 already asks for a review of Krohn, Mueller and Whelan (2021), the only source cited.

## Rerun on Dukascopy's history from 2003 (2026-12-18, #3287)

The pairs now read Dukascopy's hourly mid bars (`dukascopy`), not Yahoo's. The test spans 2003-05-04 to 2026-12-18, 147,545 hourly periods. Yahoo's history started on 2024-02-15.

| | Yahoo, from 2024 | Dukascopy, from 2003 |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -17.4% | -100.0% |
| Sharpe ratio, net | -5.13 | -1.20 |
| Maximum drawdown | -42.0% | -100.0% |
| Costs, of capital | 53.0% | 104.4% |
| Deflated Sharpe ratio | 0.00 | 0.00 |

The rule loses all its capital. The bars at its worst hours are normal. The equity falls year by year, as it also fell in the 3-year Yahoo test. Over 23 years, those losses compound to zero.

The `wanted` entry for Dukascopy's hourly bars is met, so the YAML no longer lists it.

## Rerun at the quoted spread (2026-12-20, #3296)

A fill on these pairs now pays the bar's own quoted spread, or the registry's minimum when that is wider (`open_familyoffice/costs/quotes.py`). Before, a fill before 2024 paid an estimate from the bars' ranges, which is mostly volatility. Both runs use the same bars, 2003-05-04 to 2026-12-18, 147,552 hourly periods.

| | Estimated spread before 2024 | Quoted spread |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -100.0% | -100.0% |
| Sharpe ratio, net | -1.20 | -1.15 |
| Maximum drawdown | -100.0% | -100.0% |
| Costs, of capital | 104.4% | 108.3% |
| Deflated Sharpe ratio | 0.00 | 0.00 |

The rule still loses all its capital at the quoted spread. So the high estimate was not the cause of the loss.

## Rerun with uncapped fills (2026-12-23, #3910)

The harness cut each fill on a Dukascopy bar to 10% of the bank's own volume, read as units of the currency. So a position was built in slices over many hours, and each slice paid the minimum commission. A bank's own volume isn't the market's, so it no longer caps a fill (`open_familyoffice/costs/quotes.py`). Both runs use the same bars and the same rule.

| | Capped fills | Uncapped fills |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -100.0% | -100.0% |
| Sharpe ratio, net | -1.15 | -0.86 |
| Maximum drawdown | -100.0% | -100.0% |
| Costs, of capital | 108.3% | 167.2% |
| Mean gross exposure | 10.5% | 19.3% |
| Deflated Sharpe ratio | 0.00 | 0.00 |

The rule still loses all its capital. The verdict does not change.

## Rerun with a spread in every month (2026-12-27, #1358)

The quoted spreads of the currency pairs now hold from 2010-09-01, not from 2024 (`registry/README.md`, `spread`). A fill still pays its bar's own quote. Only a fill at an hour when a pair has no bar pays the month's spread, and before 2024 that was an estimate. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -100.00% | -100.00% |
| Sharpe ratio, net | -0.865 | -0.858 |
| Maximum drawdown | -100.0% | -100.0% |
| Costs, of capital | 167.2% | 167.2% |
| Deflated Sharpe ratio | 0.000 | 0.000 |

The verdict does not change.
