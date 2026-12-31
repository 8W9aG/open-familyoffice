# EUR/USD five-year real value, held only when momentum agrees

Draw `draw-1204102834`: a revise draw for `eurusd-real-value-band` (`strategies`, `fx`, `quarterly`), in the family `fx-five-year-value`. This thesis is committed before any test.

## In brief

- **Claim:** The euro reverts to its five-year real value, so a 10% misalignment held only when momentum agrees beats bills.
- **Rule:** Each quarter, hold EURUSD long if the euro is over 10% cheap in real terms and rising, short if over 10% rich and falling, else bills.
- **Result:** Sharpe +0.15 and +1.9% a year, against bills' +1.5% a year, from 2009 to 2026, with a drawdown of 11%; rejected.

## The claim

The euro reverts to its five-year real value, but a cheap euro can stay cheap for years. So hold the 10% value signal of `eurusd-real-value-band` only when the euro's 12-1 month momentum points the same way, that is, when the reversion has started. Hold three-month bills at all other times. This rule beats bills after costs and carry.

## Why this revision

`eurusd-real-value-band` was rejected: Sharpe −0.01 and +1.2% a year against bills' +1.5% a year, 2009 to 2026. Its write-up shows two problems:

- The outer band's spot edge was small and noisy: +0.69% a quarter, with `t = +0.81` over 21 quarters.
- Adverse carry took about half of that edge (−0.32% a quarter). When the euro was cheap (2015 to 2017, 2022 to 2024), euro rates were below dollar rates, so the long euro position paid carry for a long time before the reversion came.

`fx-g10-value-carry-agree` tried the carry fix across seven pairs and got Sharpe +0.04, also rejected. This revision tests the other standard fix: momentum timing. A value position that waits for momentum to agree should hold fewer quarters of "value trap", when the cheap currency gets cheaper and the position pays negative carry too.

## The mechanism

Asness, Moskowitz and Pedersen (2013) find that value and momentum are negatively correlated in every asset class, currencies included, and that a combination of the two has a much higher Sharpe ratio than each alone. Value says where the price should go. Momentum says if the price has started to go there. Slow-moving capital and investors who underreact to news let a misalignment grow before it closes. A value position opened before the turn pays for that time in drawdown and, for a low-rate currency, in carry. The investors who lose are those who keep the misaligned position as the price turns: trend-insensitive holders and hedgers who must keep their positions.

Taylor, Peel and Sarno (2001) give the reason for the band: real exchange rates revert to PPP only when the misalignment is large.

## The sources

- Asness, C. S., Moskowitz, T. J., & Pedersen, L. H. (2013). Value and momentum everywhere. *Journal of Finance*, 68(3), 929–985. Reviewed in `docs/literature/value-momentum-everywhere.md`. Its currency data are monthly to July 2011 (sample end 2011-07-31). The issue is June 2013 (published 2013-06-01). It defines currency value as the five-year real exchange-rate change, and momentum as the past 12-month return with the most recent month skipped.
- Taylor, M. P., Peel, D. A., & Sarno, L. (2001). Nonlinear mean-reversion in real exchange rates. *International Economic Review*, 42(4), 1015–1042. Literature issue #1241.
- `eurusd-real-value-band` and `fx-g10-value-carry-agree` in this registry.

## The exact rule

- Ticker: `EURUSD`. Datasets: `fred` / `CP0000EZ19M086NEST` and `fred` / `CPIAUCSL` (real-time vintages).
- Horizon: `quarterly`. Benchmark: `cash`.
- Parameters: `window: 1260`, `months: 60`, `zero: 0`, `upper_band: 0.10`, `lower_band: -0.10`, `momentum: 231`, `skip: 21`. All are the earlier unit's values, or AMP's 12-1 definition (231 bars of return that end 21 bars ago). None was tuned.
- Value score `v`: `(0 − return(price, window)) − (return(HICP, months) − return(CPI, months))`. The score is the same as in `eurusd-real-value-band`. It is positive when the euro is cheap in real terms.
- Momentum `m`: `lag(return(price, momentum), skip)`.
- When: `(v > upper_band and m > 0) or (v < lower_band and m < 0)`.
- Sizing: `weights: equal`, `side: sign` on `v`. Long `EURUSD` when the euro is more than 10% cheap and rising. Short when it is more than 10% rich and falling. Bills otherwise.

## The result expected, and what refutes it

Expected: fewer quarters in the market than `eurusd-real-value-band`, less negative carry, and a mean excess return over bills above zero after costs. The net Sharpe ratio should be above `eurusd-real-value-band`'s −0.01.

Refuted if the mean excess return over `cash` after costs and carry is at or below zero, or if the net Sharpe ratio is not above `eurusd-real-value-band`'s. The DSR must also pass 0.95 for a candidate. With five trials in the family and one pair, that hurdle is high.

## The result

The test: `scripts/backtest.py eurusd-real-value-turn`, on Yahoo Finance daily `EURUSD=X` bars and real-time FRED CPI vintages, from 2009-01-02 to 2026-12-03 (4,666 periods). Idle cash earns FRED's three-month bill rate (`DTB3`). `EURUSD` positions earn the EUR–USD short-rate carry (#1081). Fills pay IBKR costs, and shorts pay a default borrow fee of 0.20% a year. The results are before UK tax.

**Verdict label: rejected.** The look-ahead oracle, position (14.0% mean gross exposure), excess after costs and tax (+0.0000004 a period over `cash`, which is zero to six places) and trading speed (costs take 10% of the Sharpe ratio before costs) passed. The **deflated Sharpe ratio** (DSR 0.264 against 0.95, over 6 trials in the family), **StepM** and **tax** (it holds shorts) failed.

| Metric | Strategy, net (before tax) | Bills (`DTB3`) | `eurusd-real-value-band` |
| --- | --- | --- | --- |
| Total | +28.9% | +29.9% | +23.9% |
| A year | +1.4% | +1.5% | +1.2% |
| Volatility | 3.2% | 0.1% | 6.1% |
| Sharpe ratio | +0.00 | — | −0.01 |
| Max drawdown | −8.6% | 0.0% | −18.8% |

The rule held `EURUSD` in seven spans, about ten quarters in eighteen years:

| Held | Return of the span |
| --- | --- |
| 2009-07 to 2009-10 | −4.95% |
| 2010-10 to 2011-01 | +2.25% |
| 2013-01 to 2013-04 | −3.09% |
| 2013-07 to 2013-10 | +3.11% |
| 2016-04 to 2016-10 | −1.72% |
| 2017-07 to 2018-04 | +7.32% |
| 2018-07 to 2018-10 | −1.38% |

It held nothing after October 2018. From 2019 to 2026 the two conditions never held together at a quarter's start.

**After the source.** Before AMP's sample end (2011-07-31, 672 periods) the Sharpe ratio was −0.19. After it (3,994 periods) the Sharpe ratio was +0.65, with a mean excess over bills of +0.0007% a period. That is a positive sign, but not a large one, and most of it comes from the one long span in 2017 and 2018.

**The thesis did not hold in any useful sense.** The momentum filter did what it was meant to do: drawdown fell from 18.8% to 8.6%, and the 2015–2017 and 2022–2024 value-trap periods, with their negative carry, mostly went to bills. But the filter also removed most of the exposure. The rule was in the market 14% of the time, so its return was close to bills' return, and its excess over bills was zero to six places. The refutation conditions in the thesis are only just avoided: the mean excess is above zero by 0.0000004 a period, and the Sharpe ratio is +0.00 against −0.01. With ten held quarters, this result can't be told apart from no edge, and the DSR over the family's six trials is 0.264. One pair at a quarterly horizon gives too few signals to test value timing.

## What it did without

- **A cross-section.** AMP combine value and momentum across many currencies at once, so that each month has many positions. One pair gives about ten held quarters in eighteen years. A G10 version of this rule (`fx-g10-value-band` with a momentum filter) would have more signals. It needs the per-pair CPI series that `fx-g10-value-band` already reads.
- **A 50/50 combination in place of a filter.** AMP's own combination is the mean of the value and momentum ranks, not an agreement filter. With one asset there are no ranks, so this rule uses the filter.
- **EURUSD bars before 2008.** The Yahoo Finance series starts in 2008, and the five-year window then pushes the first trade to 2009.

## Literature issues opened

None. AMP (2013) is reviewed in `docs/literature/value-momentum-everywhere.md`, and Taylor, Peel and Sarno (2001) is #1241.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +1.96% | +1.96% |
| Sharpe ratio, net | +0.155 | +0.154 |
| Maximum drawdown | -10.6% | -10.6% |
| Costs, of capital | 0.7% | 0.8% |
| Deflated Sharpe ratio | 0.315 | 0.313 |

The verdict does not change.
