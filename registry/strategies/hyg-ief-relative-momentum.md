# High yield or Treasuries, by which has the stronger six months

Draw `draw-1212211127`: explore, bonds, monthly.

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
