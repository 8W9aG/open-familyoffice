# Two calm-market currency rules and a stress-market Treasury rule, daily, under hierarchical risk parity

Draw `draw-1229050558`: an explore draw for a daily portfolio in the fx market. This thesis was written before any test.

## In brief

- **Claim:** Two calm-market currency rules and a stress-market Treasury rule earn in different states, so an HRP mix beats each of them alone.
- **Rule:** Hold `cad-out-in-turbulent`, `fx-liquidity-spread-stock-uptrend` and `govt-vix-stress-flight-to-safety`, reweighted each day by HRP over 252 daily returns, with a 10% buffer.
- **Result:** Sharpe +0.01 against buy and hold's -0.04 from 1996 to 2026, with a drawdown of 26% against 27%; rejected.

## The claim

Two currency rules hold risky currencies in calm markets, and one bond rule holds Treasuries in stressed ones. They earn in different states of the market. So a mix of the three, weighted by hierarchical risk parity (HRP), has a higher Sharpe ratio over bills than each of them alone in the same run.

## The mechanism

- **The calm state.** The Australian, New Zealand and Canadian dollars rise when investors take risk, and the yen and the franc rise when they flee it. Those who hold the havens for safety pay a premium in calm years. `fx-liquidity-spread-stock-uptrend` and `cad-out-in-turbulent` take that premium, and each leaves on its own gauge of stress: a year's fall in US stocks, or a turbulent market condition.
- **The stress state.** Investors who sell risk buy Treasuries. `govt-vix-stress-flight-to-safety` buys them only when the VIX is above 20 and the fund is already rising.
- **The mix.** A member in bills gets no weight, and the others share the capital. So the bond rule takes capital mostly when the Canadian dollar rule has left. When both kinds hold positions, the bond should gain on the days when the currencies fall.

Who loses: holders of the yen and the franc in calm years, and investors who sell risky assets late in a shock.

**The weak points.** All three signals are slow or lagged, so the first days of a shock hit the currency rules before they leave. With no weight on a member in bills, a lone active member gets the whole book, so the mix is often one rule at full size. And the bond rule holds a position only about 9% of the time, so it can hedge little.

## The members, and how they were chosen

The draw suggested four strategies that no portfolio holds: `bitcoin-ether-appetite-weekly`, `cad-out-in-turbulent`, `fx-liquidity-spread-stock-uptrend` and `govt-vix-stress-flight-to-safety`. This portfolio holds the last three.

**Bitcoin is left out for its risk, not its result.** A member in bills has weight 0. So on a day when only the bitcoin rule holds a position, the portfolio would be 100% bitcoin, in a currency portfolio. Its own Sharpe ratio (+0.28) is the highest of the four, so leaving it out does not flatter this test.

No member was chosen for its own record, so the spec does not set `chosen_by_results`. I had read all four records before I wrote this. All three members are rejected alone:

| Member | Acts | What it holds | Sharpe over bills, own record |
| --- | --- | --- | ---: |
| `cad-out-in-turbulent` | daily | `CADUSD` in the two calmest of four market conditions | +0.18 |
| `fx-liquidity-spread-stock-uptrend` | monthly | `AUDUSD`, `NZDUSD`, `USDJPY` and `USDCHF` while SPY is above its level a year ago | +0.07 |
| `govt-vix-stress-flight-to-safety` | monthly | `GOVT` while the VIX is above 20 and the fund's 63-day return is above zero | −0.17 |

## The sources

- López de Prado (2016), [reviewed](../../docs/literature/hierarchical-risk-parity.md): HRP uses the correlations without inverting the covariance matrix. The review notes that the evidence is a simulation, and that with few assets HRP is close to inverse variance.
- Mancini, Ranaldo and Wrampelmeyer (2013), [reviewed](../../docs/literature/fx-liquidity.md): the Australian and New Zealand dollars lose when currency liquidity dries up, and the yen and the franc gain. Its data end in December 2009.
- Menkhoff, Sarno, Schmeling and Schrimpf (2012), [reviewed](../../docs/literature/carry-fx-volatility.md): high-rate currencies lose when global currency volatility jumps.
- Baele, Bekaert, Inghelbrecht and Wei (2020), [reviewed](../../docs/literature/flights-to-safety.md): bonds gain and stocks lose in flights to safety.

No source tests this mix. A portfolio spec has no `source` field, so the run has no split at a source's date.

## What the dependency graph says

Nothing that the rule uses. Section 4 of the reports on `CADUSD`, `AUDUSD`, `USDCHF` and `GOVT` finds no usable edge into those tickers. `NZDUSD` and `USDJPY` have no report. The portfolio names no edge.

## The exact rule

- **Members:** the three strategies above, each with the parameters of its registered spec.
- **Weighting:** `hrp`, the draw's own, with `window: 252`, a year of daily bars and the registry's most common window. No other window is run.
- **Buffer:** 0.1. A held weight stays while its target is within 10% of it. The earlier daily currency portfolio, `fx-daily-risk-regime-invvol`, lost much to small orders at the 2 USD minimum. This is set now, and no other value is run.
- **Horizon:** daily, from `cad-out-in-turbulent`. The other two decide monthly.
- **Costs and defaults:** the harness's defaults. Orders are netted across members before costs.

## The result expected, and what refutes it

Expected: a Sharpe ratio over bills between 0 and +0.3, a drawdown near the liquidity rule's 27% because only `USDJPY` has bars before 2003, and the verdict `rejected`.

The claim is refuted if either of these is true:

1. The portfolio's Sharpe ratio over bills is not above that of every member alone in the same run, over the whole sample.
2. The same comparison fails from the first day that `GOVT` can be held, 2012-06-04. Before it the portfolio has no stress member, so this span is the real test of the mechanism.

I will also report the daily correlation of the bond rule with each currency rule. The mechanism needs it to be below zero. The rule will not change after the test, whatever the result.

## The test

`uv run python scripts/backtest_portfolios.py --only fx-daily-calm-stress-bond-hrp`, once, on 2026-12-29, on a store of its own. The run covers 1996-11-01 to 2026-12-28 (8,595 daily periods). The record is `backtests/portfolios/fx-daily-calm-stress-bond-hrp.json`, and it counts 1 trial. The returns, Sharpe ratios and drawdowns below are net of costs and before UK tax.

## The result

**Rejected.** The deflated Sharpe ratio is 0.518 against the level of 0.95. StepM at a family-wise error of 10% does not reject a zero alpha. The monthly Sharpe ratio over bills beats the benchmark's by only 0.012 (one-sided p 0.38). Random exposure of the same size did as well on 19% of draws.

The table comes from the record's daily series. Each member runs alone on the same days. The Sharpe ratios are over bills.

| | Whole run: a year | Sharpe | Max drawdown | From 2012-06-04: a year | Sharpe | Max drawdown |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **The portfolio** | **+2.2%** | **+0.01** | **−25.5%** | **+2.3%** | **+0.13** | **−9.3%** |
| `cad-out-in-turbulent` alone | +2.9% | +0.16 | −10.6% | +1.5% | −0.06 | −10.6% |
| `fx-liquidity-spread-stock-uptrend` alone | +2.7% | +0.08 | −26.6% | +2.6% | +0.20 | −9.7% |
| `govt-vix-stress-flight-to-safety` alone | +2.2% | −0.10 | −5.1% | +1.5% | −0.14 | −5.1% |
| Buy and hold | +1.8% | −0.04 | −27.1% | +0.3% | −0.37 | −17.3% |
| Bills | +2.3% | | | +1.8% | | |

**The claim is refuted, by both of its tests.**

1. Over the whole run, the portfolio's Sharpe ratio is +0.01. Two of the three members do better alone.
2. From 2012-06-04, when all three can trade, it is +0.13, below the liquidity rule's +0.20.

The other expectations held: a Sharpe ratio between 0 and +0.3, a drawdown near 27%, and the verdict.

**Why it failed:**

- **There was little to diversify.** The portfolio held one member alone on 51% of days, none on 18%, and all three on 1.2%. HRP needs at least two active members to do anything. The result is mostly the liquidity rule, which had a mean weight of 0.68.
- **The hedge was too weak and too rare.** Over the whole run, the bond rule's daily correlation with each currency rule is −0.01, because it is seldom in the market. On the days when both hold positions, it is −0.18 with the Canadian dollar rule (138 days) and −0.05 with the liquidity rule (225 days). The sign is the one that the mechanism needs, but the size is close to zero.
- **The two currency rules are one bet in part.** Their correlation is +0.40 from 2012 on the days when both hold positions.
- **Full size for a lone member costs return for risk.** Before September 2003 the portfolio could hold only `USDJPY`. The whole drawdown of 25.5% comes from there, from August 1998 to November 1999. Alone, the Canadian dollar rule was in bills in those years. That is a large part of its higher Sharpe ratio over the whole run, so the span from 2012 is the fairer comparison.

**The two crises since 2008.** From August 2008 to March 2009 every member was in bills, so the portfolio lost nothing while the benchmark lost 18%. `GOVT` did not exist yet, so the signals did this and not the hedge. From mid-February to April 2020 the bond rule gained, but the liquidity rule was still in the market and lost up to 6.8%. The portfolio's drawdown was 4.8%, against the benchmark's 5.8%.

**Costs** took 5% of the Sharpe ratio before costs, and the turnover was 1.0% a day. So the buffer did its work, and costs are not the reason for the result.

## What it had to do without

- **Treasuries before 2012.** `GOVT` lists in 2012, so the stress member missed 2008, the largest flight to safety in the sample.
- **Every currency pair but `USDJPY` before September 2003, and `AUDUSD` before May 2006.** So the liquidity rule was not dollar-neutral until then.
- **The yen's short rate** in 1,074 of the 6,510 held periods of `USDJPY`, before the rate was known (#1081).

The members' own specs list the datasets that would make them better. The portfolio adds no `wanted` entry, because its failure is one of design: three members that are seldom in the market together.

## Literature

No new issue. All four sources have reviews in `docs/literature/`.
