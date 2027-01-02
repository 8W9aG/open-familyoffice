# Carry between the franc and the yen only when the rate gap is wide

Draw `draw-0102074438`: a revise draw for `haven-fx-carry-spread`, a monthly strategy in the fx market. This is a new trial in the `haven-fx-carry-spread` family, not a replacement of the original unit. This thesis was committed before any spec or backtest was run.

## In brief

- **Claim:** Restricting Swiss-franc-versus-yen carry to months with a rate gap of at least 1.0 percentage point beats bills and cuts drawdown.
- **Rule:** Each month, hold the higher-carry one of CHFUSD and JPYUSD long and the other short when their 3-month rate gap is at least 1.0 point, else bills.
- **Result:** +2.3% a year against bills' +1.8% a year from 2003 to 2026, Sharpe +0.21, drawdown 14.8%, DSR 0.586; rejected.

## The claim

In `haven-fx-carry-spread`, holding the higher-rate haven of the Swiss franc and the Japanese yen long and the other short at all times lost to three-month Treasury bills (Sharpe -0.20, return +0.5% a year against bills' +1.8%, max drawdown 36.9%). Requiring the absolute gap between the Swiss and Japanese three-month interbank rates to be at least 1.0 percentage point—and holding three-month Treasury bills whenever the gap is narrower—avoids the low-carry zero-lower-bound years and earns a positive excess return over bills with a smaller maximum drawdown than the parent.

## The mechanism

- **What failed in the parent.** `haven-fx-carry-spread` was always invested in equal long/short halves of `CHFUSD` and `JPYUSD`, even when both Switzerland and Japan sat near or below zero rates (2009 to 2022). During that stretch, the rate gap was only a few tenths of a percentage point, so half the book earned roughly 0.2% to 0.4% a year in carry while bearing 5% to 6% annualised spot volatility and central-bank regime shifts (including the Swiss National Bank's 2015 floor removal).
- **Why a minimum spread should help.** Carry traders and reserve hedgers only have an incentive to fund in one haven and lend in the other when the interest-rate differential is large enough to matter relative to spot volatility and transaction costs. When both currencies sit at the zero lower bound, the carry incentive vanishes and the cross is driven by policy surprises and relative safe-haven flows rather than carry. Requiring at least a 1.0 percentage point rate gap (at least 0.5% a year of carry on the half-and-half book) keeps the strategy in three-month Treasury bills when carry is negligible and deploys capital only when the rate differential is meaningful.
- **Who loses.** Hedgers and reserve managers who hold the lower-yielding haven for safety even when its rate lags the other haven by at least a full percentage point.
- **Why it may still fail.** Even with a wide rate gap, a single currency pair offers very few independent macro cycles over 23 years, and a sharp flight-to-safety divergence between the yen and the franc can still overwhelm a 1% to 2% rate gap.

## The sources

- Koijen, Moskowitz, Pedersen and Vrugt (2018), "Carry" (`docs/literature/carry.md`). The working paper's currency carry sample ends on 30 September 2012 and was published in 2018. The spec sets `sample_end: 2012-09-30` and `published: 2018`, matching the parent, so the span after September 2012 is out of sample.
- Menkhoff, Sarno, Schmeling and Schrimpf (2012), "Carry Trades and Global Foreign Exchange Volatility" (`docs/literature/carry-fx-volatility.md`), which documents the common FX-volatility risk that pairing two havens aims to cancel.

No web search was used. Both sources are already reviewed in `docs/literature/`.

## What the dependency graph says

The report on [USDCHF](../../docs/tickers/USDCHF.md) finds no usable edge into that pair in the latest build. `CHFUSD` and `JPYUSD` have no ticker reports. This rule uses no dependency-graph edge.

## The exact rule

- **Tickers:** `CHFUSD` and `JPYUSD`.
- **Datasets:** FRED's three-month interbank rates for Switzerland (`IR3TIB01CHM156N`) and Japan (`IR3TIB01JPM156N`), read point-in-time as known at each bar.
- **Rebalance:** monthly, on daily bars.
- **Gate (`when`):** active only when `|IR3TIB01CHM156N - IR3TIB01JPM156N| >= min_spread` with `min_spread` = `1.0` percentage point (`difference(series(fred.IR3TIB01CHM156N), series(fred.IR3TIB01JPM156N)) >= $min_spread or difference(series(fred.IR3TIB01JPM156N), series(fred.IR3TIB01CHM156N)) >= $min_spread`). Otherwise hold three-month Treasury bills (`cash`).
- **Score:** `carry`, the currency's three-month interbank rate less the US rate as known at the bar.
- **Sizing:** `side: long_short`, `top: 1`, equal weights (half the book long the higher-carry haven and half short the lower-carry haven when the gate is open).
- **Benchmark:** `cash` (three-month Treasury bills).
- **Family:** `haven-fx-carry-spread` (second trial in the family).
- **Parameters:** `top: 1` (carried from parent) and `min_spread: 1.0` (100 bps, chosen before any test with no search).

## The result expected, and what refutes it

Expected: staying in bills during the narrow-spread zero-lower-bound years cuts the parent's 36.9% maximum drawdown substantially and raises the net Sharpe ratio above both the parent (-0.20) and zero.

Refuted if the net Sharpe ratio over bills is at or below zero, if the maximum drawdown is not smaller than the parent's 36.9%, or if the harness rejects the rule.

## The test

`uv run python scripts/backtest.py haven-fx-carry-spread-wide --family` ran the pure-YAML spec from `2003-10-02` to `2026-12-30` (`6,046` daily periods) with FX carry, quoted spreads, and IBKR FX commissions. One parameter set (`top: 1`, `min_spread: 1.0`) was tested, with no search.

The family (`haven-fx-carry-spread`) now has two trials. Rerunning `haven-fx-carry-spread` through `2026-12-30` (`6,046` periods) left its return (`+0.5%` a year), Sharpe ratio (`-0.20`), and drawdown (`36.9%`) unchanged, lowered its deflated Sharpe ratio from `0.162` to `0.050`, and kept its verdict at `rejected`.

## The result

**Rejected.** The strategy returned `+2.3%` a year (`+71.3%` total) net of costs and before tax, ahead of three-month bills' `+1.8%` a year (`+52.1%` total) and well above the parent's `+0.5%` a year. Annualised volatility was `3.9%`, the Sharpe ratio was `+0.21` (up from `-0.20`), the Sortino ratio was `+0.30`, and the maximum drawdown fell by more than half to `14.8%` (against the parent's `36.9%`).

- **Gating checks.** The rule passed `look-ahead oracle`, `maximum drawdown` (`14.8%` against the `50%` cap), `position` (`23.26%` mean gross exposure), `crisis windows` (covers the financial crisis and Covid crash), `trading speed` (costs took `1%` of pre-cost Sharpe), and `FX carry`. It failed the statistical gates:
  - `deflated Sharpe ratio`: `0.586` against `0.95` over `2` trials.
  - `StepM`: did not reject zero alpha at a `10%` family-wise error rate.
  - `excess after costs and tax`: monthly Sharpe over bills beat the benchmark by `+0.1518` (one-sided `p = 0.1036` over `279` months, just above the `10%` threshold; per-period gap `+0.009443`, mean excess `+0.000023`).
  - `pool candidate`: failed (`1,408` in-market periods, null `p = 0.277` vs `0.05`, in-market PSR `0.848` vs `0.95`).
- **Active spells.** The gate was open on `1,408` of `6,046` bars (`23.3%`), spanning three main macro regimes and three one-month spells in 2015–2016:

| Spell | Bars | Strategy | Bills |
| --- | --- | --- | --- |
| 2006-04-04 to 2009-01-01 | 712 | +8.8% | +10.0% |
| 2015-04-02 to 2015-05-03 | 22 | -2.0% | +0.0% |
| 2015-11-02 to 2015-12-01 | 22 | +1.0% | +0.0% |
| 2016-01-04 to 2016-02-01 | 21 | +0.8% | +0.0% |
| 2023-03-02 to 2024-10-01 | 414 | +18.6% | +8.7% |
| 2026-03-02 to 2026-12-30 | 217 | +8.3% | +3.3% |

Sitting in bills through the narrow-spread zero-lower-bound years avoided the parent's long 2009–2022 drawdown and captured two profitable wide-spread cycles in 2023–2024 and 2026. Because the sample contains only three sustained wide-spread regimes over 23 years, statistical power remains too low to clear the harness's gates.

## Did the thesis hold?

**Partially in direction, refuted on proof.** The gate did what the mechanism predicted—cutting maximum drawdown from `36.9%` to `14.8%`, flipping the Sharpe ratio from `-0.20` to `+0.21`, and beating bills overall—but the pre-test criterion states that a harness rejection refutes the claim.

**After the source.** Split at `2012-09-30` (end of Koijen, Moskowitz, Pedersen and Vrugt's currency sample), the `after the source` check **passed** over `3,708` subsequent periods with a mean excess return of `+0.004%` a period (against the parent's `-0.006%` a period).

## What it had to do without

- **Daily Swiss short rate.** FRED's monthly OECD series (`IR3TIB01CHM156N`) had a publication gap from February 2022 to January 2024, filled by estimated release lags (`#2764`). Daily Swiss National Bank policy rates or SARON would determine exact gate opening dates in 2022–2023. Recorded in `wanted`.
- **Additional haven or peer-pair crosses.** With only one currency pair, wide rate gaps occur in only a few multi-year cycles per quarter-century, limiting statistical power.

## Literature issues

None opened. Both cited sources—Koijen, Moskowitz, Pedersen and Vrugt (2018) and Menkhoff, Sarno, Schmeling and Schrimpf (2012)—are already reviewed in `docs/literature/`.
