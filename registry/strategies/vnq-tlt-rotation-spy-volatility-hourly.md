# REITs while stocks are calm, long Treasuries while they are turbulent and still a hedge, hourly

Draw `draw-1229165751`: an explore draw for an hourly strategy in the real estate market. This thesis was written before any test.

## In brief

- **Claim:** REITs earn their premium while US stocks are calm, and long Treasuries earn the flight to quality while stocks are turbulent and bonds still hedge them.
- **Rule:** Each hour, hold VNQ while SPY's volatility over a week is not well above its volatility over a year, else TLT if it moved against SPY over the month, else bills.
- **Result:** Sharpe +0.56 against buy and hold's +0.29 from 2004 to 2026, with a drawdown of 48% against 38%; candidate.

## The claim

REITs earn their premium while US stocks are calm. Long-term Treasuries earn the flight to quality while stocks are turbulent, but only while bonds move against stocks. So a book that holds `VNQ` in calm hours, `TLT` in turbulent hours with a negative stock-bond correlation, and bills in other turbulent hours earns a higher Sharpe ratio than `VNQ` and `TLT` bought and held. Its largest drawdown is also smaller.

## Why this test

[`hyg-tlt-rotation-spy-volatility-hourly`](hyg-tlt-rotation-spy-volatility-hourly.md) made the same claim for high-yield bonds. It is a `candidate`: its Sharpe ratio was +0.55 against +0.22. If its mechanism is general, it should also work on another asset that sells off when stocks are turbulent. So this unit moves the rule to `VNQ` and changes no parameter. It is a test of whether that result carries over. It revises no unit, so it names no `family`.

I knew these results before I wrote this thesis:

- `vnq-vol-target-hourly` scales `VNQ` to a 12% volatility on a week of hourly bars. Its Sharpe ratio was +0.46 against +0.31, and it was rejected. It missed most of the recovery of 2009, because volatility was still high then.
- `vnq-tlt-while-treasuries-hedge` holds half `VNQ`, and half `TLT` while their correlation is negative. Its Sharpe ratio was +0.35 against +0.32.
- `vnq-tlt-property-duration-equal-risk` and `vnq-tlt-property-duration-barbell` hold both funds at equal risk, or the stronger one. Both were below 1/N.
- `vnq-sell-on-stress-and-downtrend` and `vnq-baa-stress-exit` leave `VNQ` in stress. Both were below `VNQ`.
- `commodity-gold-rotation-spy-volatility-hourly` has the same volatility state on commodities. Its Sharpe ratio was +0.33 against +0.30, and it was rejected.

**Hindsight.** I chose this rule because it did well on `HYG` and `TLT`, over almost the same years. The `TLT` half of the book is the same trade in the same hours, so it is not new evidence. Only the `VNQ` half is. No bar of this backtest is out of sample, and the harness's count of one trial is too low. A fair count has at least three: the commodity unit, the high-yield unit and this one.

## The mechanism

- **Calm.** Property companies borrow against their buildings, and their shares pay a premium for that risk. Over short spans, REITs move with stocks. In calm markets the holder collects the rent and the premium.
- **Turbulent.** When stocks turn volatile, funds with risk limits sell what moves with stocks, and buy Treasuries. Volatility clusters, so the selling can last longer than the week that starts it. The holders who cut their risk late lose to the rule.
- **The end of a crisis.** The signal compares a week with a year, not with a fixed level. In a long crisis the year's volatility rises too, so the state turns calm while volatility is still high in absolute terms. So the rule can buy `VNQ` early in a recovery, where a volatility target can't.
- **The correlation.** Treasuries gain from the flight when the shock is about growth. When it is about inflation or the central bank's rate, stocks, REITs and bonds fall together. The sign of the correlation tells which one is in charge.

**What speaks against it.** `VNQ` is about three times as volatile as `HYG`, and its largest gains come in turbulent weeks after a fall. A rule that waits for calm can miss them. The commodity unit failed in this way.

## The sources

No paper states this rule. These sources bear on it:

- **Baele, Bekaert, Inghelbrecht and Wei (2020)**, [`docs/literature/flights-to-safety.md`](../../docs/literature/flights-to-safety.md): on flight-to-safety days, bonds beat stocks by about 2.7%, and the days cluster when stocks are under stress. But they are under 2% of days, and are known only afterwards.
- **Campbell, Sunderam and Viceira (2017)**, [`docs/literature/campbell-sunderam-viceira-bonds.md`](../../docs/literature/campbell-sunderam-viceira-bonds.md): the covariance of stocks and bonds moves over time and changes sign.
- **Hoesli and Oikarinen (2012)**, [`docs/literature/reits-real-estate-or-stocks.md`](../../docs/literature/reits-real-estate-or-stocks.md): over short spans, REITs move with the stock market. So the stock market's volatility is a fair signal for them.
- **Harvey et al. (2018)**, [`docs/literature/impact-of-volatility-targeting.md`](../../docs/literature/impact-of-volatility-targeting.md): less exposure in volatile times raises the Sharpe ratio of stocks and credit. The paper does not test REITs.

The direct source is the record of the high-yield unit, which read the data to 2026-12-24. The spec's `source` names it with `sample_end: 2026-12-24`.

## What the dependency graph says

Section 4 of [`docs/tickers/VNQ.md`](../../docs/tickers/VNQ.md) and of [`docs/tickers/TLT.md`](../../docs/tickers/TLT.md) say that the latest build has no usable edge for either fund. This rule uses no edge.

## The exact rule

- **Tickers:** `VNQ` and `TLT`, on hourly bars from `alpha-vantage-intraday`. The rule reads `SPY` and never holds it.
- **The volatility signal:** the standard deviation of `SPY`'s last 35 hourly returns (five sessions of 7 bars), over that of its last 1,764 (252 sessions), less 1.
- **Turbulent:** the state starts when the signal is above 0.25. It ends when the signal is at or below 0, or when the last bar above 0.25 is 147 bars (21 sessions) old.
- **The correlation signal:** the correlation of the hourly returns of `TLT` and `SPY` over the last 147 bars is negative when the volatility of `SPY` ÷ `TLT` is above that of `SPY` × `TLT`.
- **The book:** `VNQ` at 100% while the state is calm. `TLT` at 100% while it is turbulent and the correlation is negative. Bills otherwise.
- **How the rule tells the funds apart:** the volatility of each fund's price over `VNQ`'s is exactly 0 for `VNQ` only. The high-yield unit tests that the price ratio is 1. That is not safe here, because the prices of `VNQ` and `TLT` cross.
- **Parameters:** `short: 35`, `long: 1764`, `open: 0.25`, `close: 0` and `hold: 147`, those of the high-yield unit. I run this one version only.
- **Benchmark:** `VNQ` and `TLT` bought and held.

## The result expected, and what refutes it

Expected: a Sharpe ratio about 0.1 above the benchmark's, and a drawdown near 40%.

The thesis is refuted if the net Sharpe ratio is at or below the benchmark's, or if the largest drawdown is not smaller. If both hold but the exposure null does not reject, the claim about timing is not supported. I expect the check after costs and UK tax to fail, as it did for the high-yield unit, because each switch realises a gain that is taxed as income.

## The result

I ran the spec once with `scripts/backtest.py vnq-tlt-rotation-spy-volatility-hourly`, on 38,949 hourly bars from 2004-11-01 to 2026-12-28. The figures come from the record. The returns are net of costs and before UK tax. Dividends are net of the tax withheld at source.

| | This unit | The two bought and held | 1/N, reset each hour |
| --- | ---: | ---: | ---: |
| Return a year | +10.9% | +4.9% | +3.7% |
| Volatility a year | 19.2% | 12.7% | — |
| Sharpe ratio | +0.53 | +0.30 | +0.20 |
| Largest drawdown | 47.9% | 37.8% | 42.5% |

- **Verdict label: candidate.** The deflated Sharpe ratio is 0.994 against the level 0.95, over 1 trial. StepM rejects a zero alpha.
- **It fails the check after costs and tax, so it is not a paper trade.** Its monthly Sharpe ratio over bills is 0.026 above the benchmark's, with a one-sided p of 0.32 against the level 0.10.
- **The timing.** No random exposure in the exposure null did as well (p = 0.001).
- **Costs.** They take 9% of the Sharpe ratio before costs.
- **Factors.** The alpha against the five factors and momentum is +9.0% a year, with a standard error of 3.8%.
- **After the source.** Only 7 bars follow 2026-12-24, too few to judge.

## Did the thesis hold?

**No: it is refuted by the test that I set.** The Sharpe ratio is higher, as claimed. But the thesis also claimed a smaller drawdown, and the drawdown is larger, 48% against 38%. I expected about 40%.

The whole drawdown took under three months, from 17 December 2008 to 6 March 2009. The year's volatility had risen so far by then that a week of the crisis no longer looked turbulent. So the state turned calm, and the rule bought `VNQ` before its last fall. From January to 6 March 2009 it lost 43%.

The same feature earned the recovery. From 7 March to the end of 2009 the rule gained 116%, where `vnq-vol-target-hourly` gained 26%. The thesis named this gain, and missed that the rule could also be early.

## Checks on the result

I made these checks after the test, so they are hindsight. I rebuilt the rule from the raw bars, outside the harness, before costs and without dividends.

- **The rebuild agrees.** Its hourly returns have a correlation of 0.995 with the record's. Its volatility state changed 182 times.
- **Speed matters somewhat.** The rebuild returned 8.9% a year with the harness's timing, 8.4% one bar later and 5.4% seven bars later.

The simple mean returns a year of each fund, by the rebuild's state, show where the result came from. One standard error is in brackets.

| State | Bars | VNQ | TLT |
| --- | ---: | ---: | ---: |
| Calm | 28,588 | +11.4% (5.1) | −2.0% (3.2) |
| Turbulent | 8,662 | −13.4% (15.9) | +8.1% (7.7) |
| Turbulent, negative correlation | 7,347 | −15.6% (18.1) | +8.8% (8.4) |
| Turbulent, positive correlation | 1,315 | −1.3% (25.6) | +3.7% (18.5) |

- **The signs are those of the high-yield unit.** But `VNQ`'s gap between calm and turbulent hours is about 25 points, only 1.5 standard errors.
- **The `TLT` half is not new evidence.** It is mostly the high-yield unit's own trade.

These figures by period come from the record. The Sharpe ratios are annual, from monthly returns over bills.

| Period | Total, unit | Total, benchmark | Sharpe, unit | Sharpe, benchmark |
| --- | ---: | ---: | ---: | ---: |
| 2004 to 2006 | +30% | +34% | +0.87 | +1.23 |
| 2007 to 2009 | +46% | −14% | +0.48 | −0.27 |
| 2010 to 2017 | +149% | +106% | +0.81 | +0.93 |
| 2018 to 2026 | +109% | +23% | +0.44 | +0.04 |

- **It wins in crises.** The unit trailed the benchmark's Sharpe ratio from 2004 to 2006 and from 2010 to 2017. Its lead comes from 2007 to 2009 and from 2018 to 2026, where 2020 alone gave +44% against +5%.
- **It has not worked lately.** From 2023 to 2026 its Sharpe ratio is −0.03, against +0.07.
- **2022 cost 20%.** The benchmark lost 29%.

**How much to trust the label.** I picked this rule for its result on `HYG` and `TLT`, and the harness counts one trial where a fair count has at least three. I did not compute the deflated Sharpe ratio for that count. So I read the `candidate` label as weak support that the high-yield result carries over, not as a second independent proof.

I would not hold this unit alone. A floor on absolute volatility could keep it out of early 2009, but that idea comes from this table, so it is a new trial in this unit's family.

## What it had to do without

- **The spread of `VNQ`.** `registry/tickers/VNQ.yaml` has no quoted spread, so the harness estimates it from hourly ranges. The spec lists quoted spreads under `wanted`.
- **An earlier property crash.** `VNQ` starts in 2004, so the sample has one deep fall in property and one short one, in 2020.
- **Clean bars.** The harness warns of 13 suspect moves in `VNQ`'s bars and 32 in `TLT`'s. These warnings do not change the verdict, and I did not check each move.

## Literature issues opened

None. Each source has its page in `docs/literature/`.

## Note, 30 December 2026

[`vnq-tlt-rotation-confirmed-calm-hourly`](vnq-tlt-rotation-confirmed-calm-hourly.md) revises this unit, so I ran it again to count two trials. The deflated Sharpe ratio is now 0.991, and the verdict is still `candidate`. The rerun also read two new bars, from 29 December. The returns of all earlier bars are the same. The benchmark's Sharpe ratio is now +0.29, where the text above says +0.30.

## Rerun with a registered spread (2026-12-30, #4951)

This strategy holds `VNQ`, which had no registered spread. Each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2004-09-23, its inception, `VNQ` now pays Vanguard's quoted 1 bp spread. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | candidate | candidate |
| Return a year, net | +10.86% | +11.56% |
| Sharpe ratio, net | +0.531 | +0.564 |
| Maximum drawdown | -47.9% | -47.6% |
| Costs, of capital | 121.4% | 65.5% |
| Deflated Sharpe ratio | 0.991 | 0.995 |

The verdict does not change.
