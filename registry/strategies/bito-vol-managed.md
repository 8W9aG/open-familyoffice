# Daily volatility-managed Bitcoin futures ETF (BITO)

Draw `draw-1202091724`: an explore draw for a daily strategy in the crypto market (the first strategy in the registry to trade `BITO` and the first volatility-managed crypto strategy). This thesis is committed before any test.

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
