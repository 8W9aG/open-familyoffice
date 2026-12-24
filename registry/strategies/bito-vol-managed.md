# Daily volatility-managed Bitcoin futures ETF (BITO)

Draw `draw-1202091724`: an explore draw for a daily strategy in the crypto market (the first strategy in the registry to trade `BITO` and the first volatility-managed crypto strategy). This thesis is committed before any test.

## In brief

- **Claim:** Scaling BITO down when its volatility is high beats holding BITO.
- **Rule:** Each day, hold BITO at the weight min(1.0, 0.30 / its 21-day annualized volatility), with the rest in bills.
- **Result:** Sharpe -0.13 against BITO's -0.01 from 2021 to 2026, with a drawdown of 53% against 78%; rejected.

## The claim

At the start of each trading day, hold `BITO` (ProShares Bitcoin Strategy ETF, regulated NYSE Arca) at weight `min(1.0, 0.30 / σ_21)`, where `σ_21` is `BITO`'s trailing 21-bar (one-month) annualized daily volatility, parking the remaining capital in three-month US Treasury bills (`DTB3`). Because the book is unlevered (capped at 1.0), it never levers up during calm spells — it only scales down exposure when Bitcoin volatility spikes above 30% annualized.

Over `BITO`'s 2021–2026 history (spanning the 2022 crypto winter and the 2023–2026 bull cycle), daily volatility targeting should curb crypto crash drawdowns, reduce realized volatility roughly in half, keep daily rebalance costs inside Carver's one-third limit, and earn a higher net Sharpe ratio and positive excess return after IBKR costs and UK tax relative to buying and holding `BITO`.

## The mechanism

Volatility targeting rests on two well-established empirical properties of risky assets — especially pronounced in cryptocurrencies (Moreira & Muir 2017; Harvey, Hoyle, Korgaonkar, Rattray, Sargaison & Van Hemert 2018; Liu & Tsyvinski 2021):

- **Volatility clusters more strongly than expected returns:** Realized Bitcoin volatility is highly persistent over days and weeks, whereas expected returns do not scale proportionally with short-term variance during stress episodes (such as the May 2022 Terra/Luna collapse, the November 2022 FTX failure, or sudden deleveraging cascades). Scaling exposure inversely with trailing 21-day volatility cuts position size as crisis volatility builds and restores full exposure as markets stabilize.
- **Why daily rebalancing on `BITO`:** Unlike equity indices where monthly volatility management (`volatility-managed-spy`) tracks slower business-cycle volatility shifts, crypto volatility regimes can double within a few trading days. Checking `σ_21` daily responds promptly to sudden volatility surges while the 21-day rolling window keeps day-to-day weight adjustments gradual.
- **Why regulated `BITO` over spot `BTC-USD`:** `BITO` trades on regulated NYSE Arca under standard US equity IBKR execution and UK tax rules, avoiding the unregulated crypto-venue warning and stock-venue fee mismatch (#1189) affecting spot `BTC-USD`. Its monthly futures-roll and Treasury-collateral distributions are credited cleanly in total returns (`actions.total_returns`).

Those who lose to the rule are passive buy-and-hold Bitcoin holders who carry full 100% exposure through 70%+ high-volatility crypto drawdowns.

## The sources

- Harvey, C. R., Hoyle, E., Korgaonkar, R., Rattray, S., Sargaison, M. and Van Hemert, O. (2018). The impact of volatility targeting. *Journal of Portfolio Management* 45(1), 14–33 (reviewed in `docs/literature/impact-of-volatility-targeting.md`).
- Moreira, A. and Muir, T. (2017). Volatility-managed portfolios. *Journal of Finance* 72(4), 1611–1644 (reviewed in `docs/literature/volatility-managed-portfolios.md`).
- Cederburg, S., O'Doherty, M. S., Wang, F. and Yan, X. (2020). On the performance of volatility-managed portfolios. *Journal of Financial Economics* 138(1), 95–117 (reviewed in `docs/literature/volatility-managed-portfolios-reply.md`, cautioning that out-of-sample alpha from volatility scaling without look-ahead target calibration is often modest).
- Liu, Y. and Tsyvinski, A. (2021). Risks and returns of cryptocurrency. *Review of Financial Studies* 34(6), 2689–2727 (literature issue #1158).
- Liu, Y., Tsyvinski, A. and Wu, X. (2022). Common risk factors in cryptocurrency. *Journal of Finance* 77(2), 1133–1172 (reviewed in `docs/literature/crypto-risk-factors.md`).
- The 21-bar (one-month) volatility window matches `volatility-managed-spy`, and the 30% annualized target volatility (roughly half of Bitcoin's historical ~60% volatility) is an un-tuned choice fixed before testing.

## The exact rule

- Ticker: `BITO` (ProShares Bitcoin Strategy ETF, NYSE Arca), daily bars from Yahoo Finance.
- Horizon: `daily`. The rule acts once each trading day.
- Parameters: `window: 21`, `target_vol: 0.30`.
- Signal (`score`): `price` (`dividends: reinvested`, positive constant selection every day).
- Sizing: `weights: equal`, `side: long`, `window: window`, `target_volatility: target_vol` (holds `BITO` at `min(1.0, 0.30 / σ_21)` each trading day, where `σ_21` is the annualized volatility of the last 21 daily price changes, and invests the remainder in three-month US Treasury bills `DTB3`).
- Benchmark: the default, `BITO` bought and held.

## The result expected, and what refutes it

Expected: realized annualized volatility near or below 30% (versus ~55%–65% for `BITO` buy-and-hold), a much shallower maximum drawdown than `BITO`, higher net Sharpe ratio than `BITO`, positive mean excess return over `BITO` after costs and UK tax, trading costs inside Carver's one-third limit of gross Sharpe (`trading speed` pass), and DSR at or above 0.95. In a gross daily regime decomposition across trailing 21-day volatility quantiles, calmer regimes (`σ_21 <= 30%` or lowest volatility tercile) should earn higher risk-adjusted daily total returns than extreme high-volatility stress regimes.

Refuted if net Sharpe ratio fails to beat `BITO` buy-and-hold, if mean excess return over `BITO` after costs and UK tax is at or below zero, if DSR fails 0.95, if daily volatility-target rebalancing pushes trading costs above Carver's one-third limit, or if high-volatility regimes earn equal or higher risk-adjusted forward daily `BITO` returns than low-volatility regimes (showing that volatility scaling adds no return-to-risk edge in `BITO` over 2021–2026).

## The result

The test: `scripts/backtest.py bito-vol-managed`, on Yahoo Finance daily `BITO` bars from 2021-10-21 to 2026-12-01 (1,283 trading days, 5.1 years), rebalancing daily. Idle cash earns FRED's three-month bill rate (`DTB3`), fills pay IBKR US stock costs, and the benchmark is `BITO` bought and held. The returns are before UK tax, with `BITO`'s monthly cash distributions net of the tax withheld at source.

**Verdict label: rejected.** Look-ahead oracle, position (61.25% mean gross exposure, 98.3% time in market), risk-free rate, UK tax, and regulated venues passed. Every performance gate failed: the deflated Sharpe ratio was **0.491** against 0.95 (over 1 trial), StepM did not reject zero alpha at a 10% family-wise error rate, mean arithmetic excess return over `BITO` after costs and UK tax was **−0.000067** a period (and **−0.000585** a period over market competitor `BTC-USD`), and trading costs took **110%** of gross Sharpe (`trading speed` fail, above Carver's one-third limit). The run also triggered a Hill lower tail-exponent warning (2.43 ± 0.30, #455).

| Metric | Strategy, net | Buy and hold (`BITO`) |
| --- | --- | --- |
| Total | −25.2% | −42.6% |
| A year | −5.5% | −10.3% |
| Volatility | 32.7% | 53.7% |
| Sharpe ratio | −0.01 | +0.07 |
| Max drawdown | −52.8% | −77.9% |

Costs summed to 17.1% of capital across 5.1 years (110% of gross Sharpe), with 2.4% turnover a day, 61.2% mean gross exposure, 98.3% time in market, and −6.8% capital efficiency.

**Why compounded wealth beat `BITO` by +17.4 percentage points while net Sharpe and mean excess failed.** Volatility targeting delivered its promised risk reduction — cutting realized volatility from 53.7% to 32.7% (close to the 30% target) and trimming max drawdown by 25.1 percentage points (−52.8% vs −77.9%). By subperiod (net): `2021–2022 bear` **−51.9%** vs **−75.9%** `BITO`; `2023–2024 bull` **+159.3%** vs **+333.2%**; `2025–2026` **−40.0%** vs **−45.0%**. Because variance drag (`σ² / 2`) was 14.4%/yr on `BITO` buy-and-hold versus 5.3%/yr on the vol-targeted book, compounded total return beat `BITO` (−25.2% vs −42.6%) even though daily rebalance costs pushed mean arithmetic return slightly below `BITO` (Sharpe −0.01 vs +0.07).

**Gross daily total-return and volatility-regime decomposition before costs and UK dividend tax (2021-11 to 2026-12):**

| Gross daily rule (evaluated on `Adj Close` total return) | Total | CAGR | Arith. mean (ann.) | Vol. | Sharpe | Max DD |
| --- | --- | --- | --- | --- | --- | --- |
| `BITO` buy-and-hold (gross total return) | −19.3% | −4.20% | +10.17% | 53.8% | +0.19 | −74.1% |
| Vol-target `min(1, 0.30/σ_21)` on `Close` (harness `_volatility`) | +1.7% | +0.33% | +5.60% | 32.5% | +0.17 | −47.7% |
| Vol-target `min(1, 0.30/σ_21)` on `Adj Close` (total-return vol) | +3.8% | +0.75% | +6.27% | 33.2% | +0.19 | −47.7% |

| Trailing 21-day volatility tercile (`Adj Close` `σ_21`) | Days | Arith. mean (ann.) | Realized vol. | Sharpe (t-stat) | Hit rate |
| --- | --- | --- | --- | --- | --- |
| Low vol (`<= 42.9%`) | 421 | +6.9%/yr | 42.9% | +0.16 (t = +0.21) | 47.7% |
| Mid vol (`42.9%–55.6%`) | 420 | +19.5%/yr | 54.8% | +0.36 (t = +0.46) | 49.3% |
| High vol (`> 55.6%`) | 421 | +4.1%/yr | 62.1% | +0.07 (t = +0.09) | 47.0% |

- **No gross Sharpe lift over `BITO` before costs.** Extreme high-volatility days (`> 55.6%`) indeed earned the worst forward Sharpe (+0.07), explaining the big 2021–2022 bear-market drawdown savings. However, the strongest Bitcoin rally episodes occurred in the *middle* volatility tercile (`42.9%–55.6%`, +19.5%/yr, Sharpe +0.36), where a 30% volatility cap had already scaled exposure down to 55%–65%. As a result, gross Sharpe stayed flat at +0.17 to +0.19 versus +0.19 for `BITO` buy-and-hold — consistent with Cederburg et al. (2020)'s caution.
- **Daily turnover and range-estimated spreads erased gross Sharpe.** Updating `min(1, 0.30/σ_21)` every trading day produced 2.4% daily turnover (~600%/yr annualized). Because `BITO` has no quoted spread in the registry, `spreads.py` estimated wide spreads from `BITO`'s large daily high-low ranges, charging 17.1% of capital (110% of gross Sharpe).
- **`BITO` vehicle and withheld-tax drag vs `BTC-USD`.** Over 2021-10-20 to 2026-11-30, spot `BTC-USD` fell −9.8% (USD 65,993 to USD 59,536), whereas `BITO` fell −19.3% gross (futures roll contango plus 0.95% fee) and −42.6% net of the 15% US tax withheld on USD 53.56/share of monthly cash distributions across 46 ex-dates. Those 46 ex-dividend price drops also slightly inflated `Close`-based `σ_21` (52.6% vs 51.2% on `Adj Close`).

**The thesis did not hold.** Four pre-test refutation conditions triggered: net Sharpe (−0.01) trailed `BITO` (+0.07), mean arithmetic excess over `BITO` was negative (−0.000067/period), DSR failed (0.491 vs 0.95), and daily rebalancing pushed costs past Carver's one-third limit (110% of gross Sharpe). Volatility targeting materially reduced variance drag and cut max drawdown from −77.9% to −52.8%, but added zero gross Sharpe (+0.17–0.19 vs +0.19) before costs.

## What it did without

- **Weekly or monthly volatility rebalancing (or a no-trade band).** Rebalancing `min(1, 0.30/σ_21)` daily generated 600%/yr turnover without improving gross Sharpe. Slower rebalancing plus a published quoted spread for `BITO` (#841) would slash costs, though the gross decomposition (+0.19 vs +0.19 Sharpe) shows it would still fail DSR and StepM on this five-year window.
- **Total-return volatility in `_volatility` (#1251).** While `score` used `price: {dividends: reinvested}`, `sizing.target_volatility` reads raw `Close` changes, so `BITO`'s 46 monthly ex-dividend drops slightly overstated `σ_21` (52.6% vs 51.2%, costing ~0.4%/yr gross).
- **Spot Bitcoin ETFs without futures contango or heavy monthly distributions.** `BITO` launched at the October 2021 cycle peak and distributes large monthly futures/T-bill income taxed under UK dividend rules, lagging spot `BTC-USD` by more than 30 percentage points net.

## Literature issues opened

- None: Harvey et al. (2018), Moreira and Muir (2017), Cederburg et al. (2020), and Liu, Tsyvinski and Wu (2022) are already reviewed in `docs/literature/`, and Liu and Tsyvinski (2021) is already tracked in #1158.
