# Long-only time-series momentum in equity funds, on total return in excess of bills

Draw `draw-1204205322`: a revise draw of `time-series-momentum-long-nofut`, in equities, at a monthly horizon. This revision keeps `time-series-momentum-long-nofut` published unchanged. It is a new trial in the family `time-series-momentum`. This thesis is committed before any test.

## In brief

- **Claim:** Long-only trend timing of five equity funds, on total return in excess of bills, beats the parent's price-over-zero signal.
- **Rule:** Each month, hold each of SPY, QQQ, IWM, EFA and EEM long if its 252-day total return beats bills, weighted by inverse volatility with a 25% cap, else bills.
- **Result:** Sharpe +0.47 and +7.7% a year, against bills' +2.6% a year, from 1994 to 2026, with a drawdown of 23%; rejected.

## What failed in `time-series-momentum-long-nofut`

`time-series-momentum-long-nofut` held nine ETFs and currency pairs long when their 252-bar price return was above zero, else bills. Under decision rule version 6 (#1562), its deflated Sharpe ratio on the excess over bills fell to 0.875, under the level 0.95, so it is rejected. Its own write-up names two causes that this revision addresses:

1. **The signal compares a price return with zero, not with bills.** Moskowitz, Ooi and Pedersen (2012) define the trend as the 12-month return in excess of the bill rate. A fund that rose 2% in a year when bills paid 5% trailed bills, but the parent held it. In 2006–2007 and 2023–2026, bills paid 4% to 5% a year, so the parent held funds whose trend over bills was flat or negative.
2. **The signal reads the price, not the total return.** The price return leaves out the dividends. SPY, EFA and EEM pay 1.5% to 3% a year, so the price return understates the trend by that much, against a bill rate that the signal must beat.

## The claim

In five equity funds (`SPY`, `QQQ`, `IWM`, `EFA`, `EEM`), long-only trend timing that holds a fund only when its 12-month total return beats the bills of the same 12 months earns a positive excess over bills after costs and UK tax, with a deflated Sharpe ratio that passes 0.95 across the family's trials.

## The mechanism

Equity trends persist for some months because investors under-react to news on growth and profits, and then herd (Moskowitz, Ooi and Pedersen, 2012). Equity bear markets, such as 2000–2002, 2008 and 2022, start after the 12-month return falls under the bill rate, and they last long enough for a monthly rule to step aside. The rule loses less in those markets than buy and hold, and it earns bills in place of the equity premium only when that premium was negative over the last year. The holders who lose are passive holders who carry the full drawdown, and investors who sell late in a crash.

## The sources

- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum. *Journal of Financial Economics* 104(2), 228–250 (`docs/literature/time-series-momentum.md`). Its sample ends in December 2009 (sample end 2009-12-31). It was published in 2012. The signal is its excess-return signal.
- Huang, D., Li, J., Wang, L. and Zhou, G. (2020). Time series momentum: Is it there? *Journal of Financial Economics* 135(3), 774–794 (`docs/literature/time-series-momentum-is-it-there.md`). It finds that the net profit of time-series momentum comes from the long leg.
- `time-series-momentum-bonds`, which used the same excess-return signal in bond funds.

## The exact rule

- Tickers: `SPY`, `QQQ`, `IWM`, `EFA`, `EEM`, from Yahoo Finance. Each fund enters when its series starts.
- Horizon: `monthly`. The rule acts at the start of each month.
- Parameters: `lookback: 252`, `vol_window: 63`, `percent: 100`, `zero: 0`, `max_weight: 0.25`.
- Signal: the total return over the last 252 bars with dividends reinvested, less the mean of the three-month bill rate (FRED `DTB3`) over its last 252 values, divided by 100.
- Condition: hold a fund only when that signal is above zero.
- Sizing: long only, weights inverse to each fund's volatility over the last 63 bars, each capped at 25%. The rest earns the bill rate.
- Benchmark: `cash` (`DTB3`), as for the parent.

## The result expected, and what refutes it

Expected: a positive mean excess over bills after costs and UK tax, a Sharpe ratio on the excess over bills above the parent's, a maximum drawdown under 25%, and costs under a third of the gross Sharpe ratio. A pass of the deflated Sharpe ratio is not likely: the family has more than ten trials, and an equity-only book has less spread across assets than the parent's nine. So the honest expectation is `rejected` on the DSR, with a better excess Sharpe than the parent.

Refuted if the mean excess over bills after costs and tax is at or below zero, or if the Sharpe ratio on the excess over bills is not above the parent's, on the same span.

## The result

The test: `scripts/backtest.py time-series-momentum-equity-excess`, on Yahoo Finance daily bars of the five funds from 1994-02-02 to 2026-12-03 (8,264 periods). Each fund entered when its series started: `SPY` from 1993, and `EEM` last, from 2003. Idle cash earned FRED's three-month bill rate (`DTB3`). Fills paid IBKR US stock costs. The returns are before UK tax.

**Verdict label: rejected.** The one gating check that failed is the deflated Sharpe ratio: 0.766 against the level 0.95, over the family's 16 trials. StepM rejected zero alpha at a family-wise error of 10%. The mean excess over bills after costs and tax was +0.000187 a period.

| Metric | `time-series-momentum-equity-excess`, net | `time-series-momentum-long-nofut`, net (rerun) | Bills (`DTB3`) |
| --- | --- | --- | --- |
| A year | +7.7% | +6.0% | +2.6% |
| Volatility | 12.1% | 7.8% | 0.2% |
| Sharpe ratio | +0.47 | +0.46 | — |
| Max drawdown | −22.9% | −15.3% | 0.0% |
| DSR (16 trials) | 0.766 | 0.759 | — |

The mean gross exposure was 61%, and the book was in the market 84% of the time. Costs took 2% of the Sharpe ratio before costs. The market beta was 0.45. In the Carhart model the alpha was not different from zero (−0.0018, with a standard error of 0.0132), with a momentum loading of +0.23.

**Against the parent, on the same 8,264 dates.** The excess over bills was +5.6% a year against the parent's +3.7%, but at higher volatility. The Sharpe ratio of the excess over bills was +0.466 against the parent's +0.472. In the three equity bear markets, the child lost more than the parent: −7.4% against −2.2% from January 2000 to March 2003, −11.5% against +0.2% from October 2007 to March 2009, and −9.4% against −2.8% in 2022. The parent's bonds, gold and currencies earned in those markets. Equity funds alone have no such leg.

**After the source.** In the 4,256 periods after Moskowitz, Ooi and Pedersen's sample end (2009-12-31), the Sharpe ratio was +0.65 and the mean excess over bills was +0.030% a period. Before it, the Sharpe ratio was +0.75 and the mean excess +0.014% a period. So the edge over bills held after the source's date.

**The thesis did not hold.** The excess over bills after costs and tax was positive, and costs were small. But the refutation test was a Sharpe ratio of the excess over bills above the parent's on the same span, and the child's (+0.466) is not above the parent's (+0.472). The drawdown (−22.9%) is near the 25% limit. The excess-return signal and the total return did not add skill. What the child gained from a higher equity share, it lost to less spread across assets. The DSR is near the parent's and fails as expected.

## What it did without

- **A longer equity sample.** Yahoo's funds start in 1993 to 2003, so the test covers three equity bear markets. Index total returns from the 1920s, as in Hurst, Ooi and Pedersen (2017), would test the rule in more bear markets.
- **More equity markets.** Five funds overlap a lot: SPY, QQQ and IWM are all US stocks. Single-country funds, such as Japan's, Germany's and the UK's, would add markets whose trends differ.
- **The bill rate as known at the time.** The signal reads DTB3 with estimated first releases (#1102), which is close to, but not the same as, what was known then.

## Literature issues opened

- None. Moskowitz, Ooi and Pedersen (2012) and Huang et al. (2020) are already reviewed in `docs/literature/`.
