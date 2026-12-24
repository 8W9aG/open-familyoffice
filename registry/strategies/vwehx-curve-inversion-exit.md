# High-yield bonds out of the year after the yield curve inverts

Draw `draw-1210154311`: an explore draw for a quarterly strategy in the bond market. This thesis was written before any test.

## In brief

- **Claim:** High-yield bonds do worse than bills in the year after the US yield curve inverts, because a recession and defaults follow.
- **Rule:** Each quarter, hold VWEHX while the 10-year minus three-month spread stayed above zero on every day of the last 252, else bills.
- **Result:** Sharpe +0.77 against VWEHX's +0.48 from 1983 to 2026, with a drawdown of 22% against 31%; paper trade.

## The claim

An inverted yield curve comes before a recession, and in a recession high-yield companies default and their bonds lose. So at the start of each quarter, hold VWEHX, the Vanguard High-Yield Corporate Fund, only while the spread between the 10-year Treasury yield and the three-month bill yield (FRED `T10Y3M`) stayed above zero on every day of the last year. When the curve was inverted on any day of that year, hold three-month bills. The rule earns more per unit of risk than VWEHX bought and held, and it has a smaller largest loss.

## The mechanism

The curve inverts when the market expects short rates to fall: the Federal Reserve has raised rates until growth slows. Estrella and Mishkin find that the slope of the curve is the best single financial predictor of a US recession more than one or two quarters ahead. A recession raises the default rate of high-yield issuers, and their spreads widen before and during it. So a high-yield fund loses in the months after an inversion, while bills keep their yield. The holders who lose are those who stay in high yield for its coupon when the curve inverts, because the coupon is high and the recession has not come yet.

This is the credit side of `tlt-curve-inversion`, which held long Treasuries in the year after an inversion and was rejected. That unit needed the recession to come inside a fixed year for Treasuries to rally. This one only needs high yield to do worse than bills in the year after an inversion, which a slow recession or a scare without one can also give. The two are different families: the asset, the direction and the hypothesis differ.

VWEHX's history starts in 1980, and `T10Y3M` starts in 1982. So the test covers the inversions of 1989, 1998, 2000, 2006–2007, 2019 and 2022–2024, and the recessions of 1990, 2001, 2008 and 2020. A test on HYG would start in 2007 and see two of them.

## The sources

- Estrella and Mishkin (1998), "Predicting U.S. Recessions: Financial Variables as Leading Indicators", Review of Economics and Statistics 80(1), 45–61, February 1998, as `tlt-curve-inversion` cites it. The pages read for that unit do not state the sample end, so the spec gives none, and `published` is the year 1998 only. The paper predicts recessions, not bond returns. Leaving high yield after an inversion is my extension of it, and it is what this test checks.
- `tlt-curve-inversion`: the earlier unit on the same signal, for long Treasuries, rejected.
- `vwehx-lending-standards`: the earlier quarterly unit on VWEHX, which times it on banks' lending standards.

## What the dependency graph says

`scripts/ticker_profile.py VWEHX` reports no usable edge into VWEHX in the latest build (2026-12-08). Neither VWEHX nor `T10Y3M` has a research report in `docs/tickers/`. So the thesis uses no edge from the graph, and the spec names none.

## The exact rule

- Ticker traded: VWEHX, with its distributions reinvested (`price(dividends: reinvested)`). Benchmark: VWEHX bought and held (`benchmark: VWEHX`).
- Horizon: quarterly. At the start of each quarter the rule reads the daily values visible by then.
- Signal: `min(series(fred.T10Y3M), window)`, the lowest of the last `window` daily values of the 10-year minus three-month spread, with `window: 252`, about one year of trading days.
- Hold VWEHX when that lowest value is above `zero: 0`, that is, the curve was not inverted on any day of the last year. Otherwise: bills.
- The parameters are `window: 252` and `zero: 0`, the same as `tlt-curve-inversion`'s. They were chosen before the test, and not searched.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above VWEHX's, and a smaller largest loss. The rule leaves high yield from mid-1989 to mid-1990, before the 1990 default wave; from 2000 to 2001; from mid-2006 to mid-2008, which misses the start of the 2008 losses but not their worst in late 2008; and from 2019 to 2021, which catches the 2020 loss.

Refuted if the net Sharpe ratio is at or below VWEHX's, or if the largest loss is not smaller. The hard cases are late 2008, when the year after the 2007 inversion ended before high yield's worst quarter, and 2022–2025, when the curve stayed inverted for two years with no recession, and high yield gained while the rule held bills.

## The result

The harness ran the spec once (one trial) on VWEHX's daily net asset values from 1983-04-05 to 2026-12-08, with costs, before UK tax, and idle cash in three-month bills. The first year of `T10Y3M` (1982) fills the rule's 252-day window, so the test starts in 1983.

| | Rule, net | VWEHX bought and held |
|---|---|---|
| Return a year | +6.4% | +5.8% |
| Sharpe ratio | +0.77 | +0.48 |
| Largest drawdown | 22% | 31% |

The verdict is **paper trade**. Its deflated Sharpe ratio is 1.00 against the level 0.95, over one trial. StepM rejects zero alpha, and its mean excess over VWEHX after costs and tax is above zero. It held VWEHX 67% of the time. Its alpha on the Carhart factors is +2.5% a year (standard error 0.7%), and its market beta is 0.04. Its costs take none of its Sharpe ratio, because it trades about once in three years. The thesis held: both of its tests, a higher Sharpe ratio and a smaller largest loss, passed.

**After the source.** Estrella and Mishkin published in 1998, so the harness splits there. The rule's mean excess over VWEHX is above zero on both sides: 3,981 days before 1999 and 7,026 after. The edge held after the source's date.

**Where the edge came from.** The rule held bills in these spans (quarter of the change):

| Span in bills | Why | Rule | VWEHX |
|---|---|---|---|
| 1989 Q2 – 1991 Q1 | inversion of 1989 | 1990: +7.9% | 1990: −7.8% |
| 1998 Q4 – 1999 Q4 | brief inversion of 1998 | 1999: +4.8% | 1999: +1.3% |
| 2000 Q3 – 2002 Q1 | inversion of 2000 | 2000–2001: +6.6% | 2000–2001: −0.7% |
| 2006 Q2 – 2008 Q3 | inversion of 2006–2007 | 2008: −12.5% | 2008: −22.3% |
| 2017 Q3 – 2018 Q2 | one day at exactly 0.00 (2017-04-14) | 2017–2018: +3.7% | 2017–2018: +2.2% |
| 2019 Q2 – 2021 Q1 | inversions of 2019 and March 2020 | 2019–2020: +9.5% | 2019–2020: +20.1% |
| 2023 Q1 – 2026 Q4 | inversion of 2022–2025 | 2023–2026: +19.9% | 2023–2026: +24.7% |

- **It worked in the recessions of 1990, 2001 and 2008.** Most of the edge comes from 1990, from 2000–2001 and from 2008. In 2008 the year after the last inverted day (2007-08-27) ended in the third quarter, so the rule held VWEHX in the fourth, its worst. But it was in bills for the first three quarters, and back in VWEHX for the rally of 2009 (+37.4%).
- **It cost money when no recession came, or came late.** In 2019–2020 the rule held bills while VWEHX gained 14.9% in 2019 and recovered from March 2020 within the year. In 2023–2025 the curve stayed inverted for two years with no recession, and the rule held bills while high yield gained. It gained back part of that in 2026, when VWEHX lost 1.2% and bills paid 3.6%. This is the hard case the thesis named, and it cost about 5 percentage points over four years.
- **One span is an artifact.** `T10Y3M` is exactly 0.00 on Good Friday 2017, and the rule needs a value above zero. So it held bills for a year with no inversion. That year cost nothing here (VWEHX lost 3.8% in 2018), but it is luck, not the thesis. The rule was not changed after the test.
- **When it held VWEHX, it earned what VWEHX earned.** Its return in the market is VWEHX's own, so the whole edge is in the time out of it.

## What the unit had to do without

- **Few events.** The test has six inversions and four recessions in 44 years. The deflated Sharpe ratio counts days, not events, so it is too sure. Four good exits and two costly ones are a small sample.
- **A stale price.** VWEHX is a mutual fund priced once a day at its net asset value, and high-yield bonds trade seldom, so its daily returns are too smooth. That makes both Sharpe ratios too high, and the harness warns that the lower tail exponent is 1.52, so the errors that rest on kurtosis may not hold. The comparison between the two is fairer than either number.
- **Trading a mutual fund.** Vanguard limits round trips in a fund within 30 days. The rule trades about once in three years, so the limit doesn't bind.
- **Vintages.** ALFRED's vintages of `T10Y3M` start in 2014. Before then, each value counts from an estimated first release. The spread is computed from market yields and is seldom revised, so this matters little.
- **No graph edge.** The latest build has no usable edge into VWEHX, so the rule doesn't rest on one.

## Datasets that would help

`wanted` in the spec names the ICE BofA US High Yield Index's total return (FRED `BAMLHYH0A0HYM2TRIV`). It has no fund fees, and it marks bonds daily, so it would test the rule on the index itself, with less smoothing than a fund's net asset value.

## Literature

Estrella and Mishkin (1998) already has a literature issue, #1802, so no new one was opened.
