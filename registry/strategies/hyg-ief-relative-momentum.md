# High yield or Treasuries, by which has the stronger six months

Draw `draw-1212211127`: explore, bonds, monthly.

## In brief

- **Claim:** whichever of high yield and Treasuries has the stronger six months keeps it for the next month.
- **Rule:** each month, holds all in HYG or all in IEF, whichever has the higher 126-day total return.
- **Result:** Sharpe +0.48 against buy and hold's +0.28 from 2003 to 2026, with a drawdown of 26% against 17%; candidate.

## Thesis

**The claim.** At the start of each month, hold whichever of HYG (high-yield corporate bonds) and IEF (7–10 year Treasuries) has the higher total return, with dividends reinvested, over the last 126 trading days (about six months). Stay fully in one of the two. This switch earns a higher Sharpe ratio than holding both in equal shares, with a smaller largest loss.

**The mechanism.** The two funds' total returns differ mainly by the credit spread's return: HYG earns the spread and loses when it widens, and IEF gains when investors move to safety. Spreads move with the default cycle, which is slow. A widening that has gone on for months tends to go on, because downgrades, fund outflows and forced sales of bonds that fall below a mandate's rating come in waves, and bond prices that trade rarely follow news slowly (the BAMLH0A0HYM2 report, section 4, finds positive daily autocorrelation in the spread's changes). So the six-month sign of HYG's return less IEF's should persist for the next month. The holders who lose to the rule are the forced sellers of high yield late in a widening, and the investors who stay in Treasuries through a long recovery of credit.

**The sources.**

- Moskowitz, Ooi and Pedersen (2012), "Time series momentum" (`docs/literature/time-series-momentum.md`). Their sample runs from 1965 to 2009, and the paper was published in 2012. They find that the past 12 months' excess return predicts the next month's in government bond futures, among others. They do not test credit, nor the return of one bond fund over another. This rule applies their idea to the spread between two funds, which is a further claim.
- The quarterly report on BAMLH0A0HYM2 (`docs/tickers/BAMLH0A0HYM2.md`, `data_through: 2026-12-07`), section 4, for the daily persistence of spread changes. That report covers only about three years and tests nothing, so the rule doesn't rest on it for dates.

The backtest is split at the end of 2009, the main source's sample end, so the years from 2010 are out of sample.

**What the dependency graph says.** No ticker report exists for HYG or IEF. The BAMLH0A0HYM2 report finds no usable edge in the latest build. The draw suggests edges from the build as of 2020-01-01, such as `VWEHX -> HYG` (lag 5, daily) and `IR3TIB01GBM156N -> HYG` (lag 5, monthly). This rule uses none of them: it reads only the two funds' own prices.

**The rule.**

- Tickers: HYG and IEF.
- Score: `return(price(dividends: reinvested), 126)`, each fund's total return over the last 126 daily bars.
- Hold the top one by score, long, with the full book. There is no filter on the score, so the rule is always in one of the two funds and never in bills.
- Acts monthly. Benchmark: HYG and IEF in equal shares, bought and held (the default for two tickers).
- Parameters: `window: 126`, `top: 1`. One value each, chosen before the test; six months is the middle of the 3–12 month range where momentum is usually measured.

**The result expected.** A net Sharpe ratio above the equal-share benchmark's from 2007 to 2026, and a smaller largest loss, because the rule holds IEF through most of 2008 and early 2020.

**What refutes it.** The thesis fails if the net Sharpe ratio is not above the benchmark's, or the largest loss is not smaller, or the edge is gone after 2009 (the `after the source` check).

## The test

`uv run python scripts/backtest.py hyg-ief-relative-momentum`, one trial, with the parameters above and no others tried. The record is `backtests/hyg-ief-relative-momentum.json`.

| | The rule | Buy and hold (HYG and IEF in equal shares) |
| --- | ---: | ---: |
| Span | 2003-02-04 to 2026-12-11 | the same |
| Return a year, net | +5.0% | +3.4% |
| Volatility | 6.9% | 6.0% |
| Sharpe ratio | +0.48 | +0.28 |
| Largest loss | −25.6% (2021-09 to 2022-11) | −17.3% (2021-09 to 2022-10) |

The deflated Sharpe ratio is 0.99, and the exposure null puts the rule at its top percentile (p = 0.001). The verdict is **paper trade**. The warnings that don't change the verdict are the heavy lower tail (exponent 2.92), HYG's large moves in 2008 and March 2020 flagged as possible bad ticks, and the late listing of HYG.

**Note (2026-12-25, #4158):** Shifting per-ticker weights on constant exposure moves the null to the 93.4th percentile (p = 0.067). As a result, `pool candidate` changes from pass to fail, while the standalone verdict stays `candidate`.

**HYG lists in April 2007.** Before it has 126 days of history, both the rule and the benchmark hold only IEF, so the years 2003 to 2007 are the same for both and add nothing to the comparison.

**After the source.** Split at 2009-12-31, the sample end of Moskowitz, Ooi and Pedersen (2012):

| | Days | Sharpe of the rule | Sharpe of the benchmark |
| --- | ---: | ---: | ---: |
| To 2009 | 1,741 | +1.04 | +0.52 |
| From 2010 | 4,262 | +0.60 | +0.62 |

The whole lead comes from 2007 to 2009, when the rule held IEF through the credit crisis (+17.2% in 2008 against −1.4% for the benchmark). From 2010 the rule is level with buy and hold.

## Did the thesis hold?

**No, by two of its three tests.**

- The Sharpe ratio is above the benchmark's (+0.48 against +0.28). This test passes.
- The largest loss is not smaller: it is 26% against 17%. In 2022, rates and spreads rose together. Both funds fell, the rule switched between them late, and it had no bills to go to (−20.7% in the year against −13.4%). The thesis expected a smaller loss because it thought only of credit crises, where Treasuries gain.
- The edge is gone after the source's sample end. From 2010 the rule's Sharpe ratio is +0.60 against +0.62.

So the result rests on one episode, 2008, which a reader in 2009 already knew. The harness's verdict is paper trade, because the deflated Sharpe ratio and the exposure null pass over the full span. The write-up records that the thesis is refuted on its own terms. A paper trade will show whether the switch adds anything outside a credit crisis.

**What a revision could try**, as a new trial in this family: a third choice, bills, when both funds' six-month total returns are below the bill rate. That is the absolute filter of time-series momentum. It might have stepped out in 2022, which this run did not test. It is close to `bond-etf-tsmom-12m`, which was rejected, so a revision needs a reason that unit's result does not already answer.

## What the unit did without

- **A long history of high yield.** HYG starts in 2007, so the test sees one full credit crisis (2008) and two short ones (2020, 2022). The ICE BofA high-yield total-return index would give the spread's return from 1986, through the defaults of 1990 and 2001.
- **A duration match.** IEF's duration is about 7.5 years and HYG's about 4. So HYG's return less IEF's is the spread's return less about 3.5 years of duration. In 2022, the rule's signal measured rates as much as credit.

## Literature

The thesis cites only Moskowitz, Ooi and Pedersen (2012), which `docs/literature/time-series-momentum.md` already reviews, and the BAMLH0A0HYM2 ticker report. No literature issue was opened. This unattended run read no outside source.
