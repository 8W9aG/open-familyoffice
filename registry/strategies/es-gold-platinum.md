# E-mini S&P 500 futures while gold is dear against platinum

## In brief

- **Claim:** Stocks earn more after gold is dear against platinum, a sign of crash risk.
- **Rule:** Hold ES futures while the gold-to-platinum ratio is above its three-year mean, else bills.
- **Result:** Sharpe +0.33 against ES's +0.46 from 2003 to 2026, with a drawdown of 57% against 58%; candidate under protocol version 9 (DSR 0.960 over 1 trial).

## The claim

US stocks earn more after gold is dear against platinum than after it is cheap. A rule that holds E-mini S&P 500 futures (ES) while the gold-to-platinum price ratio is above its mean of the last three years, and bills otherwise, has a higher Sharpe ratio than ES bought and held.

## The mechanism

Gold and platinum are both precious metals with jewellery demand, so their ratio removes much of what moves both. Platinum has more industrial use, so it falls more when the economy is at risk. Huang and Kilic (2019) say that the ratio (GP) "reveals persistent variation in risk and proxies for an important economic state variable", that it "predicts future stock returns in the time series", and that it is "significantly correlated with option-implied tail risk measures".

If GP measures the risk of a crash, investors ask for a higher return on stocks when it is high. The rule collects that premium. The people who pay it are the investors who sell stocks when the risk of a crash looks high, and buy them back when it looks low.

It is an `explore` draw on monthly `futures`. Platinum (PL) is one of the draw's suggested tickers, and no strategy times an equity future on it yet.

## The sources

- Huang, D. and Kilic, M. (2019). Gold, platinum, and expected stock returns. *Journal of Financial Economics* 132(3), 50–75, June 2019, doi:10.1016/j.jfineco.2018.11.004. Only the abstract was read, on IDEAS, through `web-fetch`. SSRN and ScienceDirect returned 403. The abstract states neither the sign of the prediction nor the sample end. **The sign here is this thesis's reading of the mechanism:** more risk, so a higher expected return. The spec gives only the year of publication, 2019, and the harness splits the backtest there.
- Pham, Q. T. T. and Rudolf, M. (2021). Gold, platinum, and industry stock returns. *International Review of Economics & Finance* 75, 252–266. Abstract only. On monthly data from 1975 to 2019, "the one-month out-of-sample forecast by GP is weak but economically meaningful for mean-variance investors".
- Xu, D., Li, B. and Singh, T. (2022). Does gold–platinum price ratio predict stock returns? International evidence. *International Journal of Managerial Finance* 19(2), 308–330. Abstract only. It is evidence against the rule's form: across 17 markets, "the first-difference of GP (ΔGP), not the initial-level of GP, has strong predictive power".

## The exact rule

- Ticker: `ES` (traded). `GC` and `PL` are read only (`reads`). All are Yahoo Finance's continuous front-month series, daily bars.
- Horizon: monthly.
- Signal: `zscore(ratio(ticker(GC), ticker(PL)), window)`, the newest ratio against its mean over `window: 756` daily bars (about three years), in standard deviations.
- Gate: hold ES when the signal is above `zero: 0`, else three-month Treasury bills.
- Sizing: all of the book in ES when the gate is open, with no leverage.
- Benchmark: ES bought and held.
- The abstract calls the variation "persistent", so the window is years, not months. It isn't longer because the Yahoo series start in 2000. The ratio drifted up for years after 2011, and a moving mean keeps the rule from reading only that drift. The window was chosen before the test and isn't tuned.

## The result expected, and what refutes it

Expected: ES is held somewhat more than half the time, with a Sharpe ratio above ES's. The gain should come from holding ES after the falls of 2008 and 2020, when platinum fell more than gold. The drawdown may not be much smaller than ES's, because the rule buys risk when risk is high. The forecast is weak at one month, so the margin should be small.

Refuted: a Sharpe ratio not above ES bought and held, or a mean return of ES in the periods held that isn't above its mean in the periods out.

## The result

The test: `scripts/backtest.py es-gold-platinum`, on Yahoo's daily `ES=F`, `GC=F` and `PL=F` bars, from 2003-10-02 to 2026-12-07 (5,849 periods), rebalanced monthly. Idle cash earned the three-month bill rate. It was run once, with the rule above.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.944 against the level 0.95, over one trial. StepM doesn't reject a zero alpha, and the mean excess over ES bought and held is −0.000163 a period after costs and tax.

| Metric | Strategy, net | ES bought and held |
| --- | --- | --- |
| Total | +293.4% | +651.9% |
| A year | +6.1% | +9.1% |
| Volatility | 16.7% | 18.8% |
| Sharpe ratio | 0.33 | 0.46 |
| Max drawdown | −56.8% | −58.0% |

The rule held ES 71.1% of the time. Costs took 19% of its Sharpe ratio before costs.

**The thesis is refuted, on both of its tests.** The Sharpe ratio is below ES's. From the recorded series, ES earned 8.3% a year over bills in the periods held and 9.5% in the periods out. The difference has a t-statistic of −0.15, so the ratio told nothing about the next month.

**After the source.** The harness splits at 2019-12-31, the year of publication. Before it, the Sharpe ratio was 0.36 against ES's 0.48. After it, over 1,746 periods, it was 0.60 against 0.73, with a mean excess of −0.014% a period. There was no edge on either side to lose.

## The holes in the platinum series

Yahoo's `PL=F` lacks about half its daily bars from 2006 to 2009 (#2219), with gaps of more than 31 days. The harness reads a ticker with no bar for 31 days as ended (#1393), so the rule had no signal at 13 of its 280 monthly decisions, and held bills. The thesis didn't foresee this. At 7 of the 13, the last platinum price known would have opened the gate. Four of them are December 2008 and March, June and September 2009, just when the thesis expected its gain. So the recorded result is worse than the idea deserves.

Two readings, made after the test from the recorded series, show that the holes don't explain the failure. Neither is a trial or changes the verdict:

- **With those 7 months held.** Putting ES's return in those months gives a Sharpe ratio of about 0.41, with no change in costs. It is still below ES's 0.46.
- **From 2010 on, when the series is complete.** The Sharpe ratio was 0.56 against ES's 0.64. ES earned 11.3% a year over bills in the periods held and 10.1% in the periods out, with a t-statistic of 0.14. Until the end of 2012, the three-year mean still reads some of the years with holes.

## What it did without

- **The paper's own text.** Only abstracts were read. The sign, the three-year mean and the on-off gate are this thesis's, not the paper's. So this result refutes this rule, not the paper's regression.
- **A full platinum series before 2010,** as above.
- **Enough history.** The ratio moves slowly, so 23 years hold only a few independent swings of it. Pham and Rudolf's sample starts in 1975.
- **Clean futures returns.** Yahoo's series are front months with unadjusted rolls (#464). Gold and platinum roll in different months, so the ratio reads some roll jumps. Norgate's back-adjusted series would remove them (`wanted`).

## Literature issues opened

- Issue #2216: Huang and Kilic (2019).
- Issue #2217: Pham and Rudolf (2021).
- Issue #2218: Xu, Li and Singh (2022).

## Note, 2026-12-12: protocol version 9

From 2026-12-12 (#2745), the PSR and the DSR allow for the lag-1 autocorrelation of the excess over bills (the 2026 form of López de Prado, Lipton and Zoonekynd). This strategy's $\hat\rho_1$ is −0.108. A negative $\hat\rho_1$ makes the Sharpe ratio more certain. The rerun's DSR is 0.960, against 0.944 before, and the level is 0.95. The old formula on the same returns stays below 0.95, so the formula moves the verdict. The other gating checks don't all pass, so the verdict is candidate, not paper trade.
