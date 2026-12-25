# Covered Calls Uncovered

**Citation.** Roni Israelov and Lars N. Nielsen (AQR Capital Management). "Covered Calls Uncovered". *Financial Analysts Journal* 71(6), November/December 2015, pp. 44–57. The article as AQR hosts it shows no DOI. Crossref gives [doi.org/10.2469/faj.v71.n6.1](https://doi.org/10.2469/faj.v71.n6.1). The issue's citation is correct. The authors "manage option portfolios and covered calls at AQR Capital Management and may have a commercial interest in the topics discussed in this article." The data are from AQR, OptionMetrics, the CBOE and Standard & Poor's.

**Status.** **Planned.** #425 lists "covered call, or a hedged variance-selling overlay" as a candidate strategy, and #482 would backtest option positions. No code in the repo uses this paper yet.

**Read.** Read on 2026-11-29 from the published article, 14 pages, which AQR hosts on its own site. I extracted it with `pdftotext` in reading order and in its column layout. A subagent read it in full, and I checked 18 of its quotes and table rows against the text. The equations came through flattened, so the formulas below come from the prose and the one clean identity. The figures came through as axis labels only, so I use no number from a figure.

## Summary

**Claim.** A covered call holds three exposures: passive equity, short volatility, and equity timing. Only the first two earn a premium. Equity timing comes from the option's changing delta, and it adds risk with no return. Hedging it with index futures keeps the return, cuts the volatility and lowers the downside beta.

**Method.**

- **The strategies:** backtests that mimic two CBOE indexes, 25 March 1996 to 31 December 2014:
  - **BXM:** long the S&P 500 and short a one-month at-the-money call, sold on each expiration date and held to expiry.
  - **BXY:** the same with a call 2% out of the money.

  On expiry, the index settles the call at the Special Opening Quotation, and sells a new one at the day's close.
- **The identity:** covered call = (1 − the initial call delta) × equity, which is passive equity. Then less (the call − its delta × equity), which is short volatility. Then plus (the initial call delta − the call's delta now) × equity, which is equity timing.
- **The three returns, each day, over three-month LIBOR:**
  - passive equity: the strategy's full-sample average delta times the index's excess return.
  - equity timing: the day's delta less that average, times the same return.
  - short volatility: the return of a daily delta-hedged short call, with Black–Scholes deltas from OptionMetrics.
- **The hedged covered call:** "Each day, we compute its equity exposure according to the Black–Scholes model. We hedge the active equity exposure using S&P 500 futures." The futures position holds the delta at its target, 0.5 at the money and 0.7 for 2% out of the money.
- **The statistics:** annualised excess returns, and volatility, skew and betas from overlapping 21-day returns. A component's risk contribution is its covariance with the strategy over the strategy's variance.

**Findings, as the source reports them.** Annual excess returns over three-month LIBOR, 1996 to 2014, before costs.

| Setting | Measure | Number |
| --- | --- | --- |
| Table 1, at-the-money backtest, covered call / passive equity / short volatility / equity timing | simple excess return | 5.9% / 3.5% / 1.9% / 0.5% |
| The same | volatility | 11.4% / 8.5% / 1.9% / 4.8% |
| The same | Sharpe ratio | 0.52 / 0.41 / 0.98 / 0.10 |
| The same | share of the strategy's risk | 100% / 67% / 7% / 26% |
| The same | downside beta | 0.86 / 0.53 / 0.09 / 0.25 |
| The same, equity timing | t-statistic of its return | 0.4 |
| Table 3, 2% out-of-the-money backtest, the same four | share of the strategy's risk | 100% / 83% / 5% / 12% |
| Table 6, S&P 500 / BXM / hedged BXM / BXY / hedged BXY | volatility | 16.4% / 11.4% / 9.2% / 13.3% / 12.4% |
| The same | Sharpe ratio, geometric | 0.32 / 0.37 / 0.52 / 0.41 / 0.46 |
| The same | downside beta | 1.00 / 0.85 / 0.60 / 0.89 / 0.78 |
| Table 5, at the money, short volatility | Sharpe ratio, 1996–2001 / 2002–2008 / 2009–2014 | 1.49 / 0.40 / 1.39 |

The paper reports no drawdown, no turnover and no cost. Its one statement on costs is that "The hedged covered call will necessarily have higher trading costs than the unhedged covered call."

## Where the claims go beyond the evidence

**Every return is before costs.** BXM and BXY are index returns, with no bid-ask spread on the calls. The hedged versions add a futures overlay that trades each day, also at no cost. The Sharpe ratio rises from 0.37 to 0.52 before costs. A daily futures hedge and a monthly at-the-money call both cost money, and the paper doesn't say how much of the gain survives.

**The split depends on the delta model.** The authors state this: "A different model for delta would necessarily shift return between passive equity, short volatility, and equity timing". They use Black–Scholes deltas, which ignore the smile. A delta from the smile (`volatility-smile.md`) would move risk between the parts.

**One test statistic.** The paper's only significance test is that equity timing's return has t = 0.4. Short volatility's Sharpe ratio of 0.98 has no error, and over 19 years of overlapping 21-day returns its interval is wide. It fell to 0.40 in 2002 to 2008.

**The backtest and the index disagree.** The at-the-money backtest earns 5.9% against the real BXM's 4.9%. The authors trace the gap to the BXM's settlement at the opening quotation, "an interval that has historically seen strongly negative returns on average." So a strategy that follows the index rule loses about a point a year to the roll's timing.

**The abstract rounds up.** It says short volatility "contributed only 10% of the risk", but Table 1 gives 7% and Table 3 gives 5%.

**Equity timing as noise, not as a bet.** The authors call the timing "path-dependent and arbitrary", and its alpha is −0.0%. That is a fair reading of one sample. But the timing exposure loads on the down market (downside beta 0.25), so it isn't harmless noise either.

## Use in this repo

**A model for explaining a strategy (point 2).** The paper splits a return into parts by a stated identity, not by a regression. The repo explains a strategy in two ways now:

- `betas.py` (#593) gives the beta against the strategy's benchmark and against the market, and the down-market and up-market betas.
- The tearsheet gives a portfolio's contribution to return and to risk from each holding (`portfolios.contributions`), with the same covariance share that the paper uses.

For an option strategy, the paper's three parts would be a third explanation: passive equity, short volatility and equity timing, from the position's deltas. That needs deltas for each day, which optionsDX's chains carry (`registry/datasets/optionsdx.yaml`). #482 marks and hedges option positions, and it is where the split belongs.

**The strategy, for #425 (point 3).** A strategy rule (#612) can't yet trade an option, because the grammar has no operator for one. Two candidates follow from the paper:

- **The covered call:** long SPY and short a one-month at-the-money SPY call, rolled at each expiry.
- **The hedged covered call:** the same, with a daily index hedge that holds the delta at 0.5.

Both need #482's option backtest, with chains from optionsDX, 2010 to 2023. That sample is shorter than the paper's, and it starts after the financial crisis. So it lacks the years 2002 to 2008, when short volatility's Sharpe ratio was 0.40.

**Costs (point 3).** The cost model (`open_familyoffice/costs/costs.py`, #9) has no venue for options. An option trade pays its quoted half-spread, which optionsDX gives for each strike and day. The repo's option backtest should charge the quoted spread at each roll, and the futures or SPY spread at each hedge. Then the hedged version's gain can be measured net of its extra trades, which the paper doesn't do.

**Crash risk (#219).** The covered call's skew is −1.7, and its downside beta of 0.86 is above its beta of 0.62. So the strategy falls more in down markets than its beta says. The stress report's crisis windows, and the down-market beta of `betas.py`, are the checks that catch it. The hedge lowers the downside beta to 0.60, but short volatility's own downside beta stays positive.

**Covered-call ETFs as a benchmark (point 4).** The paper says "most covered call funds" "do not hedge the time-varying equity exposure arising from option convexity." So BXM, and an ETF that tracks it, carries the uncompensated timing risk. Such an ETF is a fair benchmark for a covered call built here, because it is what an investor can buy. It isn't registered yet. The passive benchmarks of #261 are buy-and-hold and 1/N of the strategy's own tickers. For an option overlay, SPY's buy-and-hold is the second benchmark, and the downside betas compare the two.

**Carr and Wu (#414).** Their variance risk premium is the premium that the short-volatility part collects. That review will give the size of the premium and its crash losses, from variance swaps rather than covered calls.

**Trials to count (#7).** These choices count as trials in the ledger:

- the strike: at the money or 2% out of it.
- the maturity and the roll date.
- the delta model, Black–Scholes or the smile.
- the hedge's frequency and its target delta.
