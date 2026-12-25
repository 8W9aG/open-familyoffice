# A covered call unless banks tighten on net and its trend is down

Draw `draw-1225102938`: a revise draw for a quarterly strategy in the options market, on `covered-call-lending-standards`. I commit this thesis before any test. It is the second trial of the family `covered-call-lending-standards`.

## What failed in the unit that this revises

`covered-call-lending-standards` holds `CBOE-BXMD` when the Federal Reserve's Senior Loan Officer Opinion Survey (FRED `DRTSCILM`) reports lower net tightening than in the survey before, and Treasury bills otherwise. Its verdict was `candidate`, with a Sharpe ratio of +0.601 against `CBOE-BXMD`'s +0.598 from 1990 to 2026.

Two things failed there:

1. **Too many false exits.** The survey moves 11.6 points a quarter with an autocorrelation of only 0.196 (`docs/tickers/DRTSCILM.md`). A small rise in net tightening often happens while banks still ease on net or while equities rise. The rule left `CBOE-BXMD` for 30 spells and stayed out 48% of the time. `CBOE-BXMD` trailed bills in only 6 of those spells. Outside 2007-07-01 to 2009-12-31, the rule's Sharpe ratio fell to +0.51 against +0.64 for `CBOE-BXMD`.
2. **Early re-entry in a slow contraction.** From 1998 to 2002 the rule's Sharpe ratio was −0.22 against +0.04, and its 32.0% maximum drawdown came from those years. Net tightening dipped for single quarters while banks still tightened heavily on net. Stocks kept falling, so the change rule went back in too soon.

This revision replaces the noisy quarterly change with the level of net tightening (above zero). It also requires confirmation from `CBOE-BXMD`'s own 12-month trend before leaving for bills.

## The claim

At the start of each quarter, hold `CBOE-BXMD` unless two conditions hold at once. First, the net share of US banks tightening standards on commercial and industrial loans (`DRTSCILM`, read as public then) is above zero. Second, `CBOE-BXMD`'s total return over the last 252 trading days is zero or less. Hold three-month Treasury bills only when both hold.

From 1990 to 2026, this earns a higher net Sharpe ratio over bills than `CBOE-BXMD` bought and held, with a smaller maximum drawdown. Unlike the first trial, the gain in Sharpe ratio also holds outside 2007-07-01 to 2009-12-31 and after 2009.

## The mechanism

- **Credit cycles and short-put risk.** By put-call parity, a covered call (`CBOE-BXMD`) holds equity exposure and a short-volatility exposure (Israelov and Nielsen, 2015), with downside risk like a short put. Merton (1974) models risky corporate debt as riskless debt less a put on firm assets. Lown and Morgan (2006) use the level of net tightening in their model. They find that tighter lending standards lead lower business loans and lower real output. When banks tighten on net, refinancing gets harder and downside risk rises.
- **Why level plus trend fixes both errors.** Reading the level (`DRTSCILM > 0`) instead of the quarterly change prevents early re-entry in a drawn-out contraction such as 2000 to 2002. A single-quarter pause in tightening no longer pulls the strategy back into `CBOE-BXMD`. Requiring a non-positive 12-month return (`return(252) <= 0`, Moskowitz, Ooi, and Pedersen, 2012) stops exits during normal expansions when banks tighten slightly while prices rise. It also lets the rule re-enter after a crash once the 12-month trend turns positive, without waiting for banks to ease on net.
- **Who loses.** Covered-call sellers who stay invested through a credit tightening that equity and option prices have already started to reflect. Because the call premium is steady, passive sellers absorb the large left-tail losses of sustained contractions.

Against it: the 12-month return turns negative only after a decline is underway. So the rule bears the first leg of every crash, and it can miss a fast rebound before a quarter boundary. A covered call is also mostly equity, so the combined signal may time only the stock leg and add nothing specific to the sold call.

## The sources

- Lown, C. and Morgan, D. P. (2006). The credit cycle and the business cycle: new findings using the loan officer opinion survey. *Journal of Money, Credit and Banking* 38(6), 1575–1597. Read in abstract only (#1628). The abstract states no sample end. Published: 2006.
- Moskowitz, T. J., Ooi, Y. H., and Pedersen, L. H. (2012). Time series momentum. *Journal of Financial Economics* 104(2), 228–250. Reviewed in `docs/literature/time-series-momentum.md`. Sample end: 2009. Published: 2012. These dates go in the spec's `source`, so the harness splits the test at 2009-12-31. The paper tests futures contracts, not a covered-call index.
- Israelov, R. and Nielsen, L. N. (2015). Covered Calls Uncovered. *Financial Analysts Journal* 71(6), 44–57. Reviewed in `docs/literature/covered-calls-uncovered.md`.
- Merton, R. C. (1974). On the pricing of corporate debt: the risk structure of interest rates. *Journal of Finance* 29(2). Cited from general knowledge for its structural model (#3898).

**Hindsight.** This is not a blind test. I read the full-sample results of `covered-call-lending-standards`, `docs/tickers/DRTSCILM.md`, and the `hyg-lending-standards` family (including `vwehx-lending-standards-trend`) before writing this thesis. The choice to pair the survey level with a 12-month trend filter comes directly from those failure modes. That is why this unit counts as the second trial in the `covered-call-lending-standards` family.

## What the dependency graph says

`CBOE-BXMD` has no report in `docs/tickers/`. The report on `DRTSCILM` (`docs/tickers/DRTSCILM.md`, section 4, `data_through: 2026-10-01`) states that the latest build has no usable edge for `DRTSCILM`. So this thesis uses no edge from the dependency graph, and the spec sets no `edges`.

## The exact rule

- Ticker: `CBOE-BXMD`. Benchmark: `CBOE-BXMD` bought and held (the default).
- Rebalance: quarterly, on daily bars. The harness reads closes through the prior day and fills at the close.
- Signal: `series(fred.DRTSCILM) <= $zero or return(price(all, reinvested), window) > $zero`. Hold 100% `CBOE-BXMD` when true, and 100% three-month Treasury bills when false.
- Parameters: `zero: 0` (the survey's balance point between tightening and easing) and `window: 252` (12 months of trading days, from Moskowitz, Ooi, and Pedersen, 2012). I do not tune either parameter, and this draw tests no other values.
- Survey timing: the store reads ALFRED vintages since April 2010. Before that, it estimates each release as the survey date plus the median lag since 2010.
- Costs: the registry's roll cost (1.1 bps a month) and entry/exit spread (3.2 bps) for `CBOE-BXMD`, measured from 2008 to 2026 option quotes.

## The result expected, and what refutes it

Expected: held in `CBOE-BXMD` far more of the time than the first trial (roughly 75% to 90% instead of 52%), with fewer switches. The annual return should stay closer to `CBOE-BXMD` bought and held. The rule should still avoid the worst of 2000 to 2002, 2008, and 2022, lifting the Sharpe ratio above `CBOE-BXMD` and cutting the maximum drawdown.

Refuted if any of these holds:

- The net Sharpe ratio over bills is at or below that of `CBOE-BXMD` bought and held.
- The maximum drawdown is not smaller than that of `CBOE-BXMD` bought and held.
- With the days from 2007-07-01 to 2009-12-31 removed, the net Sharpe ratio over bills is at or below that of `CBOE-BXMD` on the same days.
- After 2009-12-31 (the sample end of Moskowitz, Ooi, and Pedersen, 2012), the net Sharpe ratio over bills fails to beat `CBOE-BXMD`.

As a separate mechanism check, I will compare the Sharpe gain of this signal on `CBOE-BXMD` against the same signal on `SPY` over their shared span. This tests whether the option overlay adds anything beyond timing equities.
