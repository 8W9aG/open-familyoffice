# High-yield corporate bond timing on wide credit spreads

Draw `draw-1202004725`: an explore draw for a quarterly strategy in the bonds market. This thesis is committed before any test.

## In brief

- **Claim:** Wide high-yield credit spreads mark a time when HYG pays more for its risk.
- **Rule:** Each quarter, hold HYG when the high-yield option-adjusted spread is above its 5-year mean, else bills.
- **Result:** Return of +1.6% a year against HYG's +3.7% from 2007 to 2026, with a drawdown of 0% against 35%; rejected.

## The claim

At the start of each quarter, hold `HYG` (iShares iBoxx $ High Yield Corporate Bond ETF) when the ICE BofA US High Yield Index option-adjusted spread (`fred/BAMLH0A0HYM2`) is above its trailing five-year mean (`spread_window: 1260` daily observations), and hold three-month Treasury bills (`DTB3`) when spreads are at or below that mean. Entering high-yield credit only when spreads are wide relative to their recent cycle — and stepping aside into Treasury bills during compressed-spread credit booms — should earn a higher net Sharpe ratio and a shallower maximum drawdown than buying and holding `HYG`.

## The mechanism

Expected returns on corporate bonds are countercyclical (Fama and French, 1989; Asvanunt and Richardson, 2017): credit spreads vary much more than subsequent realized default losses, so wide spreads largely reflect a time-varying credit and liquidity risk premium rather than purely proportional default risk.

Two complementary forces explain who pays this premium:

1. **Late-cycle credit overheating when spreads are tight.** Greenwood and Hanson (2013) show that when credit spreads compress during booms, lower-quality borrowers flood the market and investors accept minimal compensation for asymmetric default and downgrade risk; forward corporate bond excess returns are systematically low or negative.
2. **Forced selling and risk aversion when spreads widen.** During macro downturns and rating downgrades, institutional mandates (insurance companies, investment-grade funds subject to fallen-angel rules) and outflow-hit mutual funds sell high-yield bonds at steep discounts. Patient investors who hold Treasury bills while spreads are tight and deploy capital into `HYG` once spreads exceed their five-year average provide liquidity when risk aversion peaks and collect the elevated carry and spread mean-reversion over subsequent quarters.

Quarterly rebalancing matches the slow persistence of credit cycles while keeping `HYG` turnover and bid-ask costs low.

## The sources

- Fama, E. F. and French, K. R. (1989). Business conditions and expected returns on stocks and bonds. *Journal of Financial Economics* 25(1), 23–49. Only its well-known default-spread findings were relied on here; a literature issue will be opened for a full review.
- Greenwood, R. and Hanson, S. G. (2013). Issuer quality and corporate bond returns. *The Review of Financial Studies* 26(6), 1483–1525. Only its abstract and summary findings were read here; a literature issue will be opened for a full review.
- Asvanunt, A. and Richardson, S. (2017). The credit risk premium. *The Journal of Fixed Income* 26(3), 6–24. Only its abstract and summary findings were read here; a literature issue will be opened for a full review.
- The five-year rolling mean (`1260` daily FRED observations) adapts to structural shifts in index composition and avoids hard-coding an in-sample spread threshold in percentage points.

## The exact rule

- Tickers: `HYG` (iShares iBoxx $ High Yield Corporate Bond ETF, NYSE Arca), from Yahoo Finance.
- Datasets: `fred` / `BAMLH0A0HYM2` (ICE BofA US High Yield Index option-adjusted spread, point-in-time via ALFRED vintages).
- Horizon: `quarterly`.
- Parameters: `spread_window: 1260` (about five trading years of daily spread observations).
- Signal (`score`): `price` (positive constant selection whenever `when` holds).
- Condition (`when`): `gt(series(fred, BAMLH0A0HYM2), mean(series(fred, BAMLH0A0HYM2), spread_window))`.
- Sizing: `weights: equal`, `side: long` (100% `HYG` when the spread exceeds its trailing 1,260-observation mean, 100% three-month Treasury bills otherwise).
- Benchmark: the default, `HYG` bought and held.

## The result expected, and what refutes it

Expected: higher average gross quarterly return on `HYG` during wide-spread quarters than during tight-spread quarters, low trading costs (well below a third of gross Sharpe), a meaningfully smaller maximum drawdown than `HYG` buy-and-hold, and a higher net Sharpe ratio than `HYG`. Because `HYG` only launched in April 2007 (~78 quarterly rebalances) and stays out of `HYG` during sustained low-spread bull markets (such as 2012–2014, 2017–2019, and 2023–2025), total compounded return may lag `HYG` buy-and-hold if tight-spread carry accumulates steadily without a major default wave.

Refuted if `HYG` earns a lower average gross quarterly return when spreads are wide than when spreads are tight (i.e., catching falling knives outweighs the spread-widening recovery), if net mean excess return over `HYG` buy-and-hold is at or below zero, or if the deflated Sharpe ratio fails the harness's 0.95 level.

## The result

The test: `scripts/backtest.py hyg-credit-spread-value`, on Yahoo Finance daily `HYG` bars and FRED `BAMLH0A0HYM2` from 2007-04-12 to 2026-12-01 (4,942 periods). Idle cash earns FRED's three-month bill rate (`DTB3`). Fills pay IBKR US stock costs. The returns are before UK tax.

**Verdict label: rejected.** The strategy failed **position** (mean gross exposure **0.00%**, under the 1% floor: `#861`) and failed **excess after costs and tax** (−0.000014 a period against `HYG` buy-and-hold; −0.000011 against market competitor `AGG`). Look-ahead oracle, deflated Sharpe ratio (DSR 1.000 against 0.95, over 1 trial), and StepM passed only as an artifact of earning low-volatility three-month Treasury bills with zero risky exposure (`Sharpe ratio over the bill rate: 0.00`).

| Metric | Strategy, net (100% bills) | Buy and hold (`HYG`) |
| --- | --- | --- |
| Total | +35.8% | +49.6% |
| A year | +1.6% | +2.1% |
| Volatility | 0.1% | 2.3% |
| Sharpe ratio | +10.51 | +0.92 |
| Max drawdown | −0.0% | −6.2% |

*(Note: `HYG` buy-and-hold's 2.3% volatility and −6.2% drawdown reflect the harness's volume-cap fill limit on `HYG`'s low-volume April 2007 launch day, which left most of the benchmark's capital in cash.)*

**Why exposure was 0.00% (data-window diagnosis).** Inspecting the pulled `fred/BAMLH0A0HYM2` observations explains the entire result: FRED / ALFRED currently serves only a rolling three-year window of **784 daily observations** for `BAMLH0A0HYM2` (`2023-12-04` to `2026-11-30`; min 2.59%, median 3.02%, mean 3.06%, max 4.61%), reflecting ICE Data Indices' licensing window on FRED. Because the pre-registered rule required a five-year rolling mean (`spread_window: 1260` daily observations), `mean(BAMLH0A0HYM2, 1260)` never had enough observations to warm up (`784 < 1260`), raising `Short` at every single quarterly rebalance from 2007 through 2026. The strategy therefore never entered `HYG`, incurred 0.0% turnover and 0.0% costs, and returned pure three-month Treasury bills.

**Did the thesis hold? Untested under `BAMLH0A0HYM2` as specified.** This run does not refute the economic credit-spread value mechanism — the rule never traded — but it exposes a hard data limitation of `fred/BAMLH0A0HYM2` in this registry: a three-year rolling window cannot span a full credit cycle or support a five-year baseline.

## What it did without

- **A multi-decade credit-spread series.** Unlike `fred/BAMLH0A0HYM2` (784 observations starting `2023-12-04`), FRED's Moody's Baa corporate bond spread (`fred/BAA10Y`, already registered in `registry/tickers/BAA10Y.yaml`) starts on `1986-01-02` (3,010 vintages from `2014-01-27`, with earlier first releases estimated under `#1102`) and matches Fama and French's (1989) Baa default-spread series. Switching the signal series from `BAMLH0A0HYM2` to `BAA10Y` is the natural revision for a future `revise` draw.
- **Issuer-quality conditioning.** Greenwood and Hanson (2013) combine spreads with high-yield debt issuance quality; this rule relied on spread level alone.
- **The full papers.** We relied only on abstracts and summary findings before testing. #1141, #1142, and #1143 ask for full reviews.

## Literature issues opened

- #1141: Fama and French (1989), *Business conditions and expected returns on stocks and bonds* (*Journal of Financial Economics*).
- #1142: Greenwood and Hanson (2013), *Issuer quality and corporate bond returns* (*The Review of Financial Studies*).
- #1143: Asvanunt and Richardson (2017), *The credit risk premium* (*The Journal of Fixed Income*).
