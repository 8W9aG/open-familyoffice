# REITs until stocks fall for a quarter, then long Treasuries if they rose, hourly

## In brief

- **Claim:** Rising yields hurt REITs only when stocks fall too, and long Treasuries are the refuge when yields fall with stocks.
- **Rule:** Each hour, hold VNQ until SPY is down 3% over a quarter, then TLT if it is up 3%, else bills, until the change has gone.
- **Result:** Sharpe +0.26 against buy and hold's +0.28 from 2004 to 2026, with a drawdown of 46% against 38%; rejected.

## What failed in `vnq-bill-yield-hourly`

[`vnq-bill-yield-hourly`](vnq-bill-yield-hourly.md) left `VNQ` when the three-month Treasury yield was above its level four daily values before. It was rejected, with a Sharpe ratio of −0.08 against +0.31. Its record shows three faults:

- **The signal was late.** FRED's archive makes each yield public 2 to 3 days after its day. So the rule read an old change in the yield.
- **It traded too often.** It made about 700 trades, and its costs summed to 132% of its capital.
- **It read every rise in the yield as bad for REITs.** Random exposures with the same mean beat it 99% of the time.

This revision answers each one:

- **A prompt signal.** It reads the hourly price of `TLT` (long-term Treasuries), which falls when long yields rise. The registry has no hourly bars of a short-term Treasury fund.
- **A slow signal.** It reads the change over a quarter in place of four days, and a band keeps each state until the change has gone.
- **The cause of the rise.** It leaves REITs only when stocks fall too.

## The claim

A rise in yields hurts REITs when stocks also fall, and not when growth causes it. When stocks fall and yields fall too, long-term Treasuries are the better holding. So a book that holds `VNQ` until `SPY` has fallen over a quarter, then holds `TLT` if `TLT` has risen and bills if not, earns a higher Sharpe ratio than `VNQ` and `TLT` bought and held. Its largest drawdown is also smaller.

## The mechanism

- **Stocks up, yields up or down.** Growth pays for the higher yield: rents and occupancy rise with it. The holder of REITs collects the rent and the premium for risk.
- **Stocks down, Treasuries up.** The market fears a recession. REITs carry debt and fall with stocks. Investors who must hold safe assets buy Treasuries for months, because the central bank cuts its rate in steps.
- **Stocks down, Treasuries down.** The market fears inflation or a higher policy rate. The rate that discounts rents and coupons rises, so REITs and Treasuries both lose. Bills lose nothing.

The holders who lose to the rule are those who keep REITs through a long fall, and sell late.

**What speaks against it.** The rule waits for a fall before it moves, so it misses the first part of each fall and of each recovery. In a short crash, such as that of 2020, it can sell low and buy back higher.

## The sources

No paper states this rule. These pages in `docs/literature/` bear on it:

- **Main source: Campbell, Sunderam and Viceira (2017)**, [`campbell-sunderam-viceira-bonds.md`](../../docs/literature/campbell-sunderam-viceira-bonds.md). The covariance of stocks and Treasuries changes sign over time. Treasuries were bets on inflation in the 1980s and hedges against deflation in the 2000s. So a fall in stocks doesn't always come with a gain in Treasuries, and the rule looks at both. Its data end in 2014Q4, and it was published on 2017-09-05.
- **Pierzak (2025)**, [`reits-rising-falling-rates.md`](../../docs/literature/reits-rising-falling-rates.md). REITs had positive four-quarter returns in 78% of the periods when yields rose. Their worst periods had falling yields and weak growth.
- **Banati et al. (2015)**, [`reit-interest-rate-risk.md`](../../docs/literature/reit-interest-rate-risk.md). REITs load on the stock market first, and on bonds second.
- **Baele, Bekaert, Inghelbrecht and Wei (2020)**, [`flights-to-safety.md`](../../docs/literature/flights-to-safety.md). Treasuries gain when stocks fall under stress.

## What I knew before the test

- `vnq-tlt-rotation-spy-volatility-hourly` moves between the same two funds on the volatility of `SPY`. It is a candidate: its Sharpe ratio was +0.53 against +0.30, and its drawdown 48%. It bought `VNQ` too early, in December 2008.
- `vnq-real-yield-shock-band` leaves `VNQ` only after a large rise in the real yield. Its Sharpe ratio was +0.58 against +0.37, and it was rejected.
- `vnq-real-yield-unpaid-rise` asks for a rise in the real yield and a fall in `VNQ`. Its Sharpe ratio was +0.28 against +0.33, and it was rejected.
- I know the history: Treasuries rose in 2008 and fell with stocks in 2022. The rule would act well in both years. So those two years are weak evidence for it.

The harness counts two trials in this family. A fair count is higher, because the units above shaped this rule.

## What the dependency graph says

Section 4 of [`docs/tickers/VNQ.md`](../../docs/tickers/VNQ.md) and of [`docs/tickers/TLT.md`](../../docs/tickers/TLT.md) say that the latest build has no usable edge for either fund. The revised unit rested on the edge from `^IRX` to `VNQ` in the build as of 2020-01-01, and that edge did not hold. This rule uses no edge.

## The exact rule

- **Tickers:** `VNQ` and `TLT`, on hourly bars from `alpha-vantage-intraday`. The rule reads `SPY` and never holds it.
- **The window:** 441 hourly bars, which is a quarter (63 sessions of 7 bars).
- **Stocks are falling:** the state starts when `SPY`'s price is more than 3% below its price 441 bars before. It ends when the change is at or above 0, or when the last bar past the 3% line is 441 bars old.
- **Treasuries are rising:** the state starts when `TLT`'s price is more than 3% above its price 441 bars before. It ends when the change is at or below 0, or when the last bar past the 3% line is 441 bars old.
- **The book:** `VNQ` at 100% while stocks aren't falling. While they are, `TLT` at 100% if Treasuries are rising, and three-month Treasury bills if not.
- **Parameters:** `quarter: 441`, `open: 0.03` and `close: 0`. I chose them before any test, and I run this one version only. The 3% line is a little under half of a usual quarter's move in either fund.
- **Benchmark:** `VNQ` and `TLT` bought and held.

## The result expected, and what refutes it

Expected: a Sharpe ratio about 0.1 above the benchmark's, a drawdown near 40%, and under 10 trades a year.

The thesis is refuted if the net Sharpe ratio is at or below the benchmark's, or if the largest drawdown isn't smaller. If both hold but the exposure null doesn't reject, the claim about timing isn't supported. If the mean excess after 2014-12-31 is at or below 0, the claim doesn't hold out of the source's sample.

## The result

I ran the spec once with `scripts/backtest.py vnq-tlt-selloff-cause-hourly`, on 38,655 hourly bars from 2004-12-31 to 2026-12-28. The figures come from the record. The returns are net of costs and before UK tax. Dividends are net of the tax withheld at source.

| | This unit | The two bought and held | 1/N, reset each hour |
| --- | ---: | ---: | ---: |
| Return a year | +4.5% | +4.7% | +3.6% |
| Volatility a year | 17.1% | 12.5% | — |
| Sharpe ratio | +0.23 | +0.28 | +0.19 |
| Largest drawdown | 48.5% | 37.9% | 42.6% |

- **Verdict label: rejected.** The deflated Sharpe ratio is 0.709 against the level 0.95, over 2 trials. StepM doesn't reject a zero alpha.
- **After costs and UK tax,** its monthly Sharpe ratio over bills is 0.048 below the benchmark's.
- **The timing.** Random exposures with the same mean did as well 14% of the time (p = 0.142). So the record shows no clear skill.
- **Costs.** They take 11% of the Sharpe ratio before costs. They summed to 21% of capital, against 132% for the revised unit.
- **Factors.** The alpha against the five factors and momentum is +2.0% a year, with a standard error of 3.5%.
- **After the source.** To 2014-12-31, the Sharpe ratio was +0.43 against +0.64. After it, both were +0.26.

## Did the thesis hold?

**No.** Both tests that I set refute it: the Sharpe ratio is lower than the benchmark's, and the drawdown is larger.

The revision did fix one fault. The book now moves about 5 times a year, and costs no longer decide the result. The cause of a fall in stocks, as this rule reads it, didn't choose the better holding.

## Checks on the result

I made these checks after the test, so they are hindsight. I rebuilt the rule from the raw bars, outside the harness, before costs and without dividends. Its hourly returns have a correlation of 0.993 with the record's.

The table gives the simple mean return a year of each fund, by what the rule held. One standard error is in brackets.

| The rule holds | Bars | VNQ | TLT |
| --- | ---: | ---: | ---: |
| `VNQ`: stocks aren't falling | 29,779 | +2.5% (4.4) | +0.6% (3.0) |
| `TLT`: stocks fell, Treasuries rose | 4,221 | −4.9% (31.1) | +8.7% (12.9) |
| Bills: stocks fell, Treasuries didn't rise | 4,620 | +34.5% (17.8) | −7.7% (10.0) |

- **Bills were the wrong holding.** REITs did best after stocks had fallen without a rise in Treasuries. That is the opposite of the claim, at 1.9 standard errors. By the time that the quarter's fall is past 3%, much of the damage is done, and the rebound follows.
- **The `TLT` state has the right signs, and they rest on two spells.** `TLT` gained 20% from 25 August 2008 to 13 January 2009, while `VNQ` lost 46%. It gained 17% from 28 July to 28 October 2011. Most other spells in `TLT` gained or lost under 5%.
- **It moved too late in 2007.** REITs peaked in February 2007, months before stocks. The rule lost 29% that year, against 6% for the benchmark. This is the start of its largest drawdown, which ended in April 2009.
- **It didn't save 2022.** The rule lost 29%, as the benchmark did. It sold on 24 January, after the first fall, and bought `VNQ` back between the later falls.

These figures by period come from the record. The Sharpe ratios are annual, from monthly returns over bills.

| Period | Total, unit | Total, benchmark | Sharpe, unit | Sharpe, benchmark |
| --- | ---: | ---: | ---: | ---: |
| 2005 to 2006 | +20% | +28% | +0.43 | +1.08 |
| 2007 to 2009 | −1% | −14% | +0.02 | −0.27 |
| 2010 to 2017 | +70% | +105% | +0.50 | +0.93 |
| 2018 to 2026 | +30% | +21% | +0.09 | +0.03 |

**What it means for the family.** Neither a four-day change in the bill yield nor a quarter's change in stocks and Treasuries chose the better hours for REITs. `vnq-tlt-rotation-spy-volatility-hourly` holds the same two funds and did better, with a signal that moves within days. So a slow price signal looks like the wrong tool here. A rule that buys REITs in the bills state would be fitted to the table above, so it would need data from after 2026-12-28.

## What it had to do without

- **An hourly price of short-term Treasuries.** The revised unit rested on the short rate. `TLT` moves with long yields, so this unit doesn't test the short rate itself. The spec lists `SHY` or `SHV` under `wanted`.
- **The spread of `VNQ`.** `registry/tickers/VNQ.yaml` has no quoted spread, so the harness estimates it from hourly ranges.
- **More falls.** The sample has few long falls in stocks. The two states outside `VNQ` hold 23% of the bars, and their standard errors are large.
- **Clean bars.** The harness warns of suspect moves: 13 in `VNQ`'s bars, 32 in `TLT`'s and 13 in `SPY`'s. These warnings don't change the verdict, and I didn't check each move.

## Literature issues opened

None. Each source has its page in `docs/literature/`.

## Rerun with a registered spread (2026-12-30, #4951)

This strategy holds `VNQ`, which had no registered spread. Each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2004-09-23, its inception, `VNQ` now pays Vanguard's quoted 1 bp spread. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +4.47% | +4.93% |
| Sharpe ratio, net | +0.235 | +0.261 |
| Maximum drawdown | -48.5% | -46.3% |
| Costs, of capital | 21.0% | 8.7% |
| Deflated Sharpe ratio | 0.709 | 0.847 |

The verdict does not change.
