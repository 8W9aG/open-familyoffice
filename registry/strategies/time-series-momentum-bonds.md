# Time-series momentum in bond ETFs, on total return in excess of bills

Draw `draw-1204001427`: a revise draw for `time-series-momentum-etf` (monthly, in bonds). It is a new trial in the `time-series-momentum` family, and every earlier member stays published unchanged. This thesis was written before any test.

## In brief

- **Claim:** Bond ETFs trend, so each one's 12-month total return less bills predicts the sign of its next month.
- **Rule:** Each month, hold each of TLT, IEF, AGG and HYG long if its 12-month total return beats bills, else short, weighted by inverse volatility.
- **Result:** Sharpe +0.11 against 1/N's +0.19 from 2003 to 2026, with a drawdown of 13% against 26%; rejected.

## What failed in `time-series-momentum-etf`

`time-series-momentum-etf` holds SPY, TLT, GLD, USO, EURUSD and BTC-USD long or short on the sign of each one's 252-bar price return, with inverse-volatility weights. It is rejected: Sharpe +0.29 against 1/N's +0.47, and costs took 35% of its Sharpe ratio.

Its only bond leg, TLT, has a defect of its own. The signal reads TLT's **price**, which leaves out the coupons. A bond fund pays most of its return as coupons, so its price return is its total return less about its yield. The signal thus asks whether TLT fell less than its coupons, not whether it earned more than cash. Moskowitz, Ooi and Pedersen's signal is the **excess return**: a futures return, which is already in excess of the financing rate. So the family's bond leg was never tested with the signal that the source uses. The other members leave this defect in place: `time-series-momentum-long-nofut` holds TLT and HYG on price too, and the futures members hold ZN and ZB, whose continuous series have roll jumps (#464).

## The claim

In US bond ETFs alone, the 12-month total return in excess of bills predicts the next month's excess return, with the same sign. A book long or short in each of TLT, IEF, AGG and HYG on that sign earns more than 1/N of the four, after costs.

## The mechanism

Moskowitz, Ooi and Pedersen (2012) find time-series momentum in each of their 13 bond futures, with t-statistics among the highest of the asset classes. Their explanation is under-reaction at first and over-reaction later. For bonds, a cycle of rate cuts or rate rises lasts several years, and the market prices each step only as it comes. So a year of returns above cash tends to go on. Hedgers who must hold duration, and investors who buy bonds for their yield, are on the other side.

## The sources

- Moskowitz, Ooi and Pedersen (2012), "Time series momentum", reviewed in `docs/literature/time-series-momentum.md`. Its sample ends in December 2009, and it was published in 2012.
- Huang, Li, Wang and Zhou (2020), reviewed in `docs/literature/time-series-momentum-is-it-there.md`, which finds that much of the pooled evidence is a cross-sectional effect of mean returns.
- `time-series-momentum-etf.md`, for what failed.

## The exact rule

- Tickers: TLT (long Treasuries), IEF (7–10 year Treasuries), AGG (the aggregate index) and HYG (high-yield credit).
- Each month, the score of each ticker is its total return over the last 252 bars, with dividends reinvested, less the mean of FRED's three-month bill rate (DTB3) over its last 252 values, divided by 100. That mean is the bill rate's average over about the same year, a proxy for what bills earned in it.
- Side: `sign`. Long if the score is above 0, and short if below.
- Weights: inverse to each ticker's volatility of daily total returns over 63 bars, as in `time-series-momentum-etf`. Gross 1.
- Benchmark: the default, 1/N of the four.

Costs: TLT has a quoted spread of 1 bp, and HYG 1 bp from 2024. IEF and AGG have no `spread` in the registry, so the harness estimates theirs from daily ranges. iShares quotes a 30-day median of 0.01% for each, on 2026-12-02. To add it here would make the records of the 10 other strategies that hold IEF or AGG stale, so this test uses the estimate.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above 1/N's, a positive mean excess over 1/N, and costs under a third of the Sharpe ratio.

Refuted if the net Sharpe ratio is at or below 1/N's, or the mean excess over 1/N isn't above 0. The bond bull market to 2020 favours 1/N, which is long all the time. So the short leg must earn in 2022, the one long bear market in the sample, for the book to beat it.

## The result

The test: `scripts/backtest.py time-series-momentum-bonds`, on Yahoo's prices from 2003-08-04 to 2026-12-03 (5,872 periods), with idle cash at the three-month bill rate. Tax isn't applied, because the rules here don't cover shorts. The rule could start only when TLT and IEF had 252 bars; AGG and HYG join from their listings.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.237 against the level 0.95, over the family's 11 trials. StepM doesn't reject a zero alpha. The mean excess over 1/N is −0.000028 a period.

| Metric | This revision, net | 1/N of the four | Buy and hold (TLT and IEF, listed on the first day, #1184) |
| --- | --- | --- | --- |
| A year | +2.5% | +2.8% | +2.8% |
| Volatility | 5.6% | | 10.6% |
| Sharpe ratio | +0.14 | +0.45 | +0.14 |
| Max drawdown | −12.7% | −26.3% | −39.2% |
| Costs, a share of capital | 8.7% | | |
| Costs' share of the Sharpe ratio | 13% | | |

**The thesis is refuted.** The net Sharpe ratio, +0.14, is far under 1/N's +0.45, and the mean excess over 1/N is below 0. Costs aren't the cause: they take 13% of the Sharpe ratio, against 35% in `time-series-momentum-etf`, because the signal flips rarely.

The returns by year show why. The rule did what the mechanism says in the one long bear market: +16.2% in 2022, when buy and hold lost 24.8%, and +5.3% in 2026 against −4.3%. But bond rallies start fast, and a 12-month signal is short at their start. In 2008 the book made +11.3% against buy and hold's +25.5%. In 2011 it made +5.4% against +24.3%, in 2014 −0.5% against +18.1%, and in 2020 −1.9% against +14.4%. Over 2003 to 2026, the missed rallies cost more than the bear markets saved. The book halved the drawdown, but with about half the volatility it earned less than 1/N, so it can't be levered to beat it.

**After the source (Moskowitz, Ooi and Pedersen's sample end, 2009-12-31).** The mean excess over 1/N is −0.000087 a period before the date and −0.000006 after it. The edge didn't hold after the source. It is closer to 0 after 2009 only because of 2022.

1/N's Sharpe ratio, +0.45, is three times buy and hold's, and 1/N holds AGG and HYG, which buy and hold doesn't. Which fund makes that difference wasn't measured. Three of the four funds are bets on Treasury duration, so the rule has few independent bets. Moskowitz, Ooi and Pedersen's diversification came from 58 futures across four asset classes.

## What it did without

- **IEF's and AGG's quoted spreads.** They have none in the registry, so the harness estimates theirs from daily ranges. iShares quotes 1 bp for each. Costs take only 13% of the Sharpe ratio, so the quoted spreads wouldn't change the verdict. #1838 adds them and reruns the strategies that hold them.
- **The bills that a year earned.** The signal subtracts the mean of the bill rate over the last 252 values, a proxy for a year's bill return.
- **Bond futures with a clean roll.** Yahoo's ZN and ZB splice contracts (#464), so the test uses ETFs, which start in 2002. The sample has one long bond bear market.
- **Tax on shorts.** The tax rules here don't cover short positions, so the result is before tax.

## The family

The family's 11 trials were rerun with this one (`--family`). No member's verdict changed: each was rejected already.

## Literature issues opened

None. Its sources are reviewed already (`docs/literature/time-series-momentum.md`, `time-series-momentum-is-it-there.md`).

## The rerun of 2027-01-02

On 2027-01-02 the harness ran the rule again after a correction to short positions (#5170). A short now pays the whole of each payout. Before, it paid only what is left after the tax withheld from a holder, which is 85% of a US dividend. The verdict is still **rejected**. The return a year went from +2.46% to +2.26%, and the daily Sharpe ratio over bills went from +0.142 to +0.108. The figures above, other than those in the summary, are from earlier runs.
