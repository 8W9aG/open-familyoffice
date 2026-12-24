# Weekly risk-adjusted rotation across bond ETFs, always invested

Draw `draw-1213105848`: a revise draw for a weekly strategy in the bonds market, on `bond-etf-risk-adj-momentum`. This unit is the fourth trial in that family. This thesis is committed before any test.

## In brief

- **Claim:** Dropping the family's trend gate keeps the bond coupons that bills lost, so the risk-adjusted rank of four bond ETFs beats holding them all.
- **Rule:** Each week, hold the top two of AGG, IEF, HYG and TLT by six-month total return over volatility, 50% each, always fully invested.
- **Result:** Sharpe +0.20 against buy and hold's +0.21 from 2003 to 2026, with a drawdown of 28% against 26%; rejected.

## The claim

Each week, rank `AGG`, `IEF`, `HYG` and `TLT` by six-month total return over six-month volatility, both on prices with dividends reinvested, and hold the top two at 50% each. There is no absolute trend gate, so the book is always fully in bonds. The relative rotation between duration and credit should beat buy and hold of the four funds after costs and UK tax.

## What failed before

The family has three trials, and each one is `rejected`:

- `bond-etf-risk-adj-momentum`: Sharpe +0.14 against buy and hold's +0.21, with a drawdown of 12% against 26%.
- `bond-etf-risk-adj-momentum-tr`: the same rule on total return (#1251). Sharpe +0.20 against +0.21, with a drawdown of 14% against 26%.
- `bond-etf-tsmom-12m`: every fund whose 12-month total return beats bills. Sharpe +0.20 against +0.23, with a drawdown of 17% against 26%.

Each trial cut the drawdown, but each one failed the deflated Sharpe ratio, StepM and the excess after costs and tax. Each trial has an absolute gate: a fund with a negative trend goes to bills. The bills earn less than the funds' coupons, so the book loses carry when it is out of the market. The parent's slot decomposition showed this. The funds that the gate excluded earned +7.58 bp a week before costs, near the +8.30 bp of the funds that the rule selected. The gate cut risk, but it did not find losers. Bills earned only +4.63 bp a week.

This revision removes the gate. It keeps the part of the rule that can find a difference between funds: the relative rank of duration against credit.

## The mechanism

Duration (`IEF`, `TLT`) and credit (`HYG`) move in opposite directions in a flight to safety (Baele, Bekaert, Inghelbrecht and Wei 2020). Bond and credit returns show medium-term trends (Moskowitz, Ooi and Pedersen 2012; Asness, Moskowitz and Pedersen 2013; Jostova, Nikolova, Philipov and Stahel 2013). So the segment with the better six-month risk-adjusted trend should keep the lead for some weeks. When credit sells off, the rank moves the book to Treasuries. When rates rise and credit holds, it moves the book to credit and aggregate bonds. Volatility scaling stops `TLT`, with three times the volatility of `AGG`, from winning the rank on size alone.

The book always holds bonds, so it keeps the coupon carry that the gated trials lost. Those who lose to it are holders of a fixed mix who keep long duration through a rate rise, or high yield through a credit sell-off.

## The sources

- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum. *Journal of Financial Economics* 104(2), 228–250. Reviewed in `docs/literature/time-series-momentum.md`. It is cited for the persistence of bond trends, not for this rule, so the spec sets no `source` split.
- Asness, C. S., Moskowitz, T. J. and Pedersen, L. H. (2013). Value and momentum everywhere. *Journal of Finance* 68(3), 929–985. Reviewed in `docs/literature/value-momentum-everywhere.md`. It reports cross-sectional momentum across government bonds.
- Jostova, Nikolova, Philipov and Stahel (2013), *Review of Financial Studies*, and Baele, Bekaert, Inghelbrecht and Wei (2020), *Review of Financial Studies*. Only their citations and summary findings were read, for the parent. #1249 and #1250 ask for full reviews.
- No source states this exact rule. The 126-bar window, the top two and the weekly cadence are the parent's, and are not tuned here.

## What the dependency graph says

There is no research report on `AGG`, `IEF`, `HYG` or `TLT` in `docs/tickers/`. The thesis uses no edge of the graph and sets no `edges`.

## The exact rule

- Tickers: `AGG`, `IEF`, `HYG` and `TLT`, daily bars from Yahoo Finance.
- Horizon: `weekly`.
- Parameters: `window: 126`, `top: 2`.
- Score: `ratio(return(price(dividends: reinvested), window), volatility(price(dividends: reinvested), window))`.
- Condition: none.
- Sizing: `weights: equal`, `side: long`, `top: top`. So the top two funds each hold 50%. Before `AGG` lists, the book holds `IEF` and `TLT`.
- Benchmark: the default, buy and hold of the four funds, and `1/N`.

## The result expected, and what refutes it

Expected: a mean excess over buy and hold after costs and UK tax above zero, a net Sharpe ratio above buy and hold's, and a deflated Sharpe ratio of at least 0.95 over the family's four trials. The drawdown should be smaller than buy and hold's, but larger than the gated trials' 12% to 17%, because the book stays in bonds through 2022.

Refuted if the mean excess over buy and hold after costs and tax is at or below zero, or the net Sharpe ratio is not above buy and hold's. In that case, the relative rank of these four funds adds no return beyond holding all of them, and the family's drawdown cut came only from time in bills.

## The result

The test: `scripts/backtest.py bond-etf-risk-adj-rotation`, on Yahoo Finance daily bars for `AGG`, `IEF`, `HYG` and `TLT` from 2003-02-04 to 2026-12-11 (6,003 periods), with a weekly rebalance. IBKR costs apply. The returns are before UK tax. The benchmark is buy and hold, which holds `IEF` and `TLT` from the start and buys `AGG` and `HYG` at their listings (#1184, #1422). The Sharpe ratios are over the bills. Then `--family` reran the three earlier trials, so that each record counts the family's four trials. Each one is still `rejected`.

**Verdict label: rejected.** It failed three gating checks:

- **Deflated Sharpe ratio:** DSR 0.801 against 0.95, over 4 trials.
- **StepM:** at a family-wise error of 10%, it does not reject zero alpha.
- **Excess after costs and tax:** −0.000046 a period against buy and hold.

It passed position (100% mean gross exposure and time in market) and trading speed (costs took 13% of the Sharpe before costs, inside Carver's third). It failed the competitor warning, with a mean excess over `AGG` of −0.000028 a period.

| Metric | This unit, net | `-tr` (gated), net | Buy and hold | `1/N` |
| --- | --- | --- | --- | --- |
| Total | +103.0% | +95.6% | +103.6% | — |
| A year | +3.0% | +2.9% | +3.0% | +2.7% |
| Volatility | 6.9% | 6.0% | 6.8% | — |
| Sharpe ratio, over bills | +0.20 | +0.20 | +0.21 | +0.17 |
| Max drawdown | −28.1% | −14.2% | −25.7% | −26.3% |
| Time in market | 100% | 89.0% | — | — |
| DSR, over 4 trials | 0.801 | 0.793 | — | — |

Net return by period, against buy and hold (from the `series` in each record):

| Period | This unit | `-tr` (gated) | Buy and hold |
| --- | --- | --- | --- |
| 2003–2007 | +21.0% | +7.6% | +21.5% |
| 2008–2009 | +24.6% | +22.4% | +7.4% |
| 2010–2020 | +53.2% | +37.2% | +78.1% |
| 2021–2023 | −18.4% | +1.9% | −15.5% |
| 2024–2026 | +7.7% | +6.2% | +3.7% |

**The thesis is refuted.** With the gate removed, the book got back the carry that the gated trials lost before 2008: +21.0% against the gated trial's +7.6%. But the rank itself added nothing. Over the whole span, the unit's return and Sharpe ratio are those of buy and hold, and its mean excess after costs and tax is below zero. The rank helped in 2008–2009, when it moved the book from `HYG` to Treasuries. It lost in 2010–2020, when it often held `AGG` or `HYG` in place of the long Treasuries that rose most. In 2021–2023, it lost more than buy and hold, because every fund fell and the rank must hold two of them. The drawdown, 28%, is larger than buy and hold's. So the family's drawdown cut came from its time in bills, as the thesis named for a refutation. The relative rank of these four funds does not find the better funds after costs.

The four trials together show a trade-off with no free part. A gate cuts the drawdown and loses the carry. No gate keeps the carry and loses the drawdown cut. No trial beats buy and hold on its mean excess after costs and tax.

## What it did without

- **A full four-fund history before 2007 (#1184).** `AGG` lists in September 2003 and `HYG` in April 2007. Before April 2007, the top two of two or three funds is almost buy and hold.
- **A safe asset with carry.** The registry has no short-duration Treasury fund, such as `SHY`. With one, a gate could move the book to two-year notes in place of bills, and keep part of the term carry in a rate rise. This run did not add a ticker, because it was unattended.
- **The full papers** of Jostova et al. (2013) and Baele et al. (2020). #1249 and #1250 ask for their reviews.
- **A source date.** No source gives this rule, so there is no span after a source's sample end. The parent's slot decomposition was known before this trial, so the trial is not blind to it.

## Literature issues opened

None. Each source the thesis cites has a review in `docs/literature/` or an open issue (#1249, #1250).
