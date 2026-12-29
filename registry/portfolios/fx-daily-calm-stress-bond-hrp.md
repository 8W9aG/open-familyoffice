# Two calm-market currency rules and a stress-market Treasury rule, daily, under hierarchical risk parity

Draw `draw-1229050558`: an explore draw for a daily portfolio in the fx market. This thesis was written before any test.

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
