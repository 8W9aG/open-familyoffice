# G10 five-year currency value, held only when carry agrees

Draw `draw-1203100431`: a revise draw for a quarterly strategy in the FX market, revising `fx-g10-value-band` (trial 4 in the `fx-five-year-value` family). This unit is trial 5 in the family. All earlier members (`fx-five-year-value`, `eurusd-real-value`, `eurusd-real-value-band` and `fx-g10-value-band`) stay published unchanged. This thesis is committed before any test.

## What failed in `fx-g10-value-band`

`fx-g10-value-band` held each of seven G10 dollar pairs when its five-year spot change was outside ±10%. It had the family's best net Sharpe ratio (+0.44) and DSR (0.944 over 4 trials). But it was `rejected`: its excess over `cash` after costs was below zero (+1.8% a year against bills' +2.3%), the DSR was below 0.95, and StepM did not reject zero alpha.

Its write-up found the cause. In the outer band, spot reversion earned +0.19% a quarter, but carry cost −0.16% a quarter (`t = −6.08`). So carry took 84% of the spot edge. Six of the seven pairs paid carry on their value trades. A currency that fell more than 10% over five years usually has the lower short rate. The write-up said that a later FX value test must condition on carry.

## The claim

Five-year currency value earns more than bills when a pair is held only where its value signal and its carry agree. That is, hold the base currency long when it fell more than 10% over five years and its short rate is above the quote currency's. Hold it short when it rose more than 10% over five years and its short rate is below the quote currency's. Do not hold a pair whose value signal and carry disagree.

## The mechanism

Value bets on the slow return of real exchange rates toward purchasing power parity (Asness, Moskowitz and Pedersen 2013), and the return is faster for large misalignments (Taylor, Peel and Sarno 2001). Carry is the interest that a held pair earns or pays each day (Lustig, Roussanov and Verdelhan 2011; Koijen, Moskowitz, Pedersen and Vrugt 2018). The two factors are negatively correlated in currencies, so a pure value book pays carry most of the time. A pair where both agree earns the spot reversion and also earns carry while it waits. So the filter removes the trades whose carry cost took the edge.

Who loses: holders of high-rate currencies that are already expensive, who pay for their carry with a later fall in the exchange rate, and investors who extrapolate long currency trends.

The filter also removes most of the nominal `USDJPY` shorts. These shorts lost the most in `fx-g10-value-band` (−0.35% a quarter): the yen has the lower rate, so a short `USDJPY` trade pays carry and the filter skips it.

## The sources

- `fx-g10-value-band` (this registry), trial 4 in family `fx-five-year-value`: its carry decomposition gives the reason for this revision.
- Asness, C. S., Moskowitz, T. J. and Pedersen, L. H. (2013). Value and momentum everywhere. *Journal of Finance* 68(3), 929–985 (`docs/literature/value-momentum-everywhere.md`).
- Taylor, M. P., Peel, D. A. and Sarno, L. (2001). Nonlinear mean-reversion in real exchange rates. *International Economic Review* 42(4), 1015–1042 (#1241).
- `fx-majors-tsmom-carry-agree` (this registry) uses the same carry-agreement filter on currency trend.

The rule is this registry's own revision, not a rule from one source, so the spec has no `source` and no out-of-sample split date.

## The exact rule

- Tickers: `EURUSD`, `USDJPY`, `GBPUSD`, `AUDUSD`, `NZDUSD`, `USDCAD`, `USDCHF`.
- Horizon: `quarterly`. Family: `fx-five-year-value`. Benchmark: `cash` (`DTB3`).
- Parameters: `window: 1260`, `vol_window: 252`, `zero: 0`, `upper_band: 0.10`, `lower_band: -0.10`, `cap: 0.25`. All are the values of `fx-g10-value-band`. No parameter is new.
- Score: `0 − return(price, 1260)`, the negative five-year spot return.
- Condition: (`score > 0.10` and `carry > 0`) or (`score < −0.10` and `carry < 0`). `carry` is the base currency's three-month rate less the quote currency's, as known at the bar (#1415).
- Sizing: `inverse_volatility` over 252 bars, `side: sign`, with a 25% cap per pair. The rest earns `DTB3`. Each held pair earns or pays its carry (#1081).

## The result expected, and what refutes it

Expected: fewer held pair-quarters than `fx-g10-value-band`, and positive carry on the held pairs in total. Net return a year above bills, and a net Sharpe ratio above +0.44.

Refuted if the net excess over `cash` after costs is zero or below, if the DSR over the 5 family trials stays below 0.95, or if StepM does not reject zero alpha. Also refuted if the held pairs' spot return is below zero, so that the unit earns only carry and not value.
