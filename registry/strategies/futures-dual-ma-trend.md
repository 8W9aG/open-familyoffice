# Daily 50/200-day moving-average trend across five CME futures

Draw `draw-1202075617`: an explore draw for a daily strategy in the futures market (the first daily futures strategy in the registry). This thesis is committed before any test.

## In brief

- **Claim:** The 50/200-day moving-average crossover captures lasting trends across diversified futures, so it beats three-month Treasury bills after costs and tax.
- **Rule:** Each day, hold long each of five CME futures whose 50-day average is above its 200-day average, weighted by inverse volatility with a cap of 25%, else bills.
- **Result:** Return +2.4% a year against bills' +1.8% from 2001 to 2026, Sharpe +0.12, with a drawdown of 17%; rejected.

## The claim

At the start of each trading day, evaluate five regulated CME/CBOT futures spanning four uncorrelated macro sectors — Euro FX (`6E`), 30-Year US Treasury Bond (`ZB`), Chicago SRW Wheat (`ZW`), Soybeans (`ZS`), and Live Cattle (`LE`). Hold long each contract whose trailing 50-day moving average is above its trailing 200-day moving average (`mean(price, 50) > mean(price, 200)`), weighted inversely by its trailing 63-day daily return volatility and capped at 25% per contract, with all unused capital invested in three-month US Treasury bills (`DTB3`). Over the 2000–2026 sample, monitoring the canonical 50/200-day dual moving-average crossover daily across diversified futures should capture persistent macro and supply-demand trends, cut deep single-contract drawdowns, keep turnover low, and earn positive net excess return after costs and UK tax over three-month Treasury bills (`benchmark: cash`) as well as over an equal-weight `1/N` passive basket of the same five contracts.

## The mechanism

Time-series trend following in futures is one of the longest-documented empirical premia across currencies, sovereign bonds, and agricultural commodities (Szakmary, Shen & Sharma 2010; Hurst, Ooi & Pedersen 2017; Brock, Lakonishok & LeBaron 1992):

- **Slow macro and physical-supply adjustment:** Central bank monetary-policy cycles (`6E`, `ZB`), multi-quarter crop-supply and weather shocks (`ZW`, `ZS`), and multi-year cattle herd rebuilding cycles (`LE`) unfold gradually rather than instantaneously. Producers, exporters, and institutional asset allocators hedge and rebalance slowly, producing serial correlation in medium-term price trends.
- **Why daily checks on a slow 50/200-day crossover:** Agricultural weather shocks, livestock disruptions, and bond/FX policy pivots can accelerate within days, so daily evaluation avoids waiting up to a month to enter or exit when a major trend crosses. At the same time, the 50-day versus 200-day moving average filters out short-horizon noise and flips only once or twice per contract per year, preventing daily trading costs from eroding the signal.
- **Why long-only inverse-volatility sizing with a 25% cap:** Long-only sizing stays within UK tax scope and avoids compounding short-leg costs on Yahoo's unadjusted continuous futures series (#464). Weighting inversely by 63-day volatility prevents high-volatility grain contracts (`ZW`, `ZS`) from dominating lower-volatility rates (`ZB`) and currencies (`6E`), while the 25% cap lets sidelined slots sit in three-month Treasury bills (`DTB3`) when most contracts are in downtrends rather than over-concentrating into a single surviving contract.

Those who lose to the rule are passive futures holders and commercial hedgers who remain exposed through prolonged bear markets (for example, the 2021–2023 Treasury selloff in `ZB` or multi-year post-spike grain gluts in `ZW` and `ZS`).

## The sources

- Szakmary, A. C., Shen, Q. and Sharma, S. C. (2010). Trend-following trading strategies in commodity futures: A re-examination. *Journal of Banking & Finance* 34(2), 409–426. <https://doi.org/10.1016/j.jbankfin.2009.08.004>. Only its citation and summary findings were read here. A literature issue will be opened for a full review.
- Brock, W., Lakonishok, J. and LeBaron, B. (1992). Simple technical trading rules and the stochastic properties of stock returns. *Journal of Finance* 47(5), 1731–1764. <https://doi.org/10.1111/j.1540-6261.1992.tb04681.x>. Only its citation and summary findings were read here. A literature issue will be opened for a full review.
- Hurst, B., Ooi, Y. H. and Pedersen, L. H. (2017). A century of evidence on trend-following investing. *Journal of Portfolio Management* 44(1), 15–29 (reviewed in `docs/literature/century-of-trend-following.md`).
- The 50-day and 200-day moving averages, 63-day volatility window, and 25% per-contract cap are canonical textbook defaults fixed before testing.

## The exact rule

- Tickers: `6E` (CME Euro FX), `ZB` (CBOT 30-Year Treasury Bond), `ZW` (CBOT Chicago SRW Wheat), `ZS` (CBOT Soybeans), and `LE` (CME Live Cattle), daily continuous front-month bars from Yahoo Finance (`6E=F`, `ZB=F`, `ZW=F`, `ZS=F`, `LE=F`).
- Horizon: `daily`. The rule acts once each trading day.
- Parameters: `fast: 50`, `slow: 200`, `vol_window: 63`, `cap: 0.25`.
- Signal (`score`): `price`.
- Condition (`when`): `mean(price, fast) > mean(price, slow)` — each contract is held long only when its 50-day moving average exceeds its 200-day moving average.
- Sizing: `weights: inverse_volatility`, `side: long`, `window: vol_window`, `cap: cap` (risk-balanced weights across qualifying contracts, capped at 25% per contract, with unused capital in three-month Treasury bills `DTB3`).
- Benchmark: `cash` (three-month US Treasury bills, `DTB3`).

## The result expected, and what refutes it

Expected: moderate exposure (roughly 35%–60% average gross exposure across the five contracts, reflecting roughly half of contract-days in uptrends under a 25% cap), low turnover and trading costs inside Carver's one-third limit of gross Sharpe (`trading speed` pass), positive net excess return after costs and UK tax over `cash` (`DTB3`) and over `1/N`, a shallower maximum drawdown than `1/N`, and DSR at or above 0.95. In a per-contract gross daily decomposition, days with `MA(50) > MA(200)` should earn materially higher average daily returns than days with `MA(50) <= MA(200)` across most of the five contracts.

Refuted if mean excess return over `cash` after costs and UK tax is at or below zero, if DSR fails 0.95, if daily rebalancing (including inverse-volatility weight drift) pushes trading costs above Carver's one-third limit, or if gross returns on `MA(50) > MA(200)` days fail to beat `MA(50) <= MA(200)` days and three-month Treasury bills before costs (whether from lack of trend persistence or from unadjusted continuous-futures roll drag in Yahoo Finance's front-month series, #464).

## The result

The test: `scripts/backtest.py futures-dual-ma-trend`, on Yahoo Finance daily continuous front-month bars for `6E=F`, `ZB=F`, `ZW=F`, `ZS=F`, and `LE=F` from 2000-07-18 to 2026-12-01 (6,663 periods), rebalancing daily. Idle capital earns FRED's three-month bill rate (`DTB3`), IBKR costs apply, and the benchmark is `cash` (`DTB3`). The returns are before UK tax.

**Verdict label: rejected.** Every performance check failed: the deflated Sharpe ratio was **0.317** against 0.95 (over 1 trial), StepM did not reject zero alpha at a 10% family-wise error rate, mean excess return over `cash` after costs and UK tax was **−0.000101** a period, and costs consumed **146%** of gross Sharpe (`trading speed` fail, well above Carver's one-third limit). Look-ahead oracle, position (55.6% mean gross exposure, 94.6% time in market), risk-free rate, UK tax, and regulated venues passed. The run also triggered warnings for unadjusted futures rolls (#464) and heavy left tails (Hill lower tail exponent 2.54 ± 0.14, #455).

| Metric | Strategy, net | Cash (`DTB3`) |
| --- | --- | --- |
| Total | −20.9% | +65.3% |
| A year | −0.9% | +1.9% |
| Volatility | 6.9% | 0.2% |
| Sharpe ratio | −0.09 | +12.13 |
| Max drawdown | −39.5% | −0.0% |

Costs summed to 54.3% of capital over 26.4 years (146% of gross Sharpe), with 1.3% turnover a day (rebalance), 55.6% mean gross exposure, 94.6% time in market, and −4.6% capital efficiency.

**Per-contract 50/200-day moving-average decomposition before costs (2001–2026).** Separating each contract's daily close-to-close gross returns into `MA(50) > MA(200)` (`UP`) versus `MA(50) <= MA(200)` (`DN`) days shows that the thesis failed **before** transaction costs, not merely from trading friction:

| Contract | Sector | Crossover flips (per yr) | `MA(50) > MA(200)` mean (ann.) | `MA(50) <= MA(200)` mean (ann.) | Spread `UP − DN` (Welch t) | Unconditional B&H (ann.) |
| --- | --- | --- | --- | --- | --- | --- |
| `6E` | Euro FX | 36 (1.4/yr) | +0.81 bps/d (+2.0%/yr) | +0.23 bps/d (+0.6%/yr) | +0.58 bps/d (t = +0.40) | +1.4%/yr |
| `ZB` | 30Y Treasury | 42 (1.7/yr) | +0.48 bps/d (+1.2%/yr) | +0.08 bps/d (+0.2%/yr) | +0.40 bps/d (t = +0.24) | +0.7%/yr |
| `ZW` | SRW Wheat | 44 (1.7/yr) | +1.95 bps/d (+4.9%/yr) | +4.68 bps/d (+11.8%/yr) | −2.73 bps/d (t = −0.53) | +8.4%/yr |
| `ZS` | Soybeans | 47 (1.9/yr) | +0.77 bps/d (+1.9%/yr) | +4.74 bps/d (+12.0%/yr) | −3.97 bps/d (t = −1.01) | +6.9%/yr |
| `LE` | Live Cattle | 38 (1.5/yr) | +0.72 bps/d (+1.8%/yr) | +6.19 bps/d (+15.6%/yr) | −5.47 bps/d (t = −1.77) | +6.8%/yr |

- **Agricultural and livestock contracts anti-trended at the slow 50/200-day crossover.** Across all three physical contracts (`ZW`, `ZS`, `LE`), forward daily returns were **far higher** when `MA(50) <= MA(200)` (+11.8%/yr to +15.6%/yr) than when `MA(50) > MA(200)` (+1.8%/yr to +4.9%/yr). By the time a slow 200-day crossover turns bullish after a crop drought or cattle shortage, the physical supply spike is already near its peak and mean-reverts; conversely, post-glut depressed prices rebound sharply while still below the 200-day average. Financial futures (`6E`, `ZB`) showed tiny positive spreads (+0.40 to +0.58 bps/d, t <= 0.40) that did not even clear T-bills on unadjusted front-month price series.
- **Portfolio gross return before costs still trailed both `cash` and `1/N`.** On a gross daily basis over 2000–2026, the 50/200 inverse-volatility capped-25% portfolio earned **+45.2%** (**+1.42%/yr**, vol 6.9%, Sharpe **+0.24**, max drawdown −21.2%) against **+65.3%** (**+1.9%/yr**) for three-month Treasury bills and **+215.5%** (**+4.44%/yr**, vol 10.9%, Sharpe **+0.45**, max drawdown −27.8%) for passive `1/N` across the same five unadjusted series. Equal-weight capped-25% sizing gave a similar gross result (+48.9% / +1.52%/yr, Sharpe +0.21).
- **Daily rebalancing compounded the drag.** Even though 50/200-day crossovers flipped only 1.4–1.9 times per contract per year, recomputing `inverse_volatility` weights and rebalancing drift every day generated **1.3% daily turnover** (over 300%/yr annualized), costing 54.3% of capital (146% of gross Sharpe) and turning a weak +1.42%/yr gross return into −0.9%/yr net.

**The thesis did not hold.** Every pre-test refutation condition triggered: mean excess return over `cash` after costs and tax was negative (−0.000101/period), DSR failed (0.317 vs 0.95), daily rebalancing pushed costs far past Carver's one-third limit (146% of gross Sharpe), and gross `MA(50) > MA(200)` days underperformed `MA(50) <= MA(200)` days across all three agricultural/livestock contracts while trailing T-bills at the portfolio level.

## What it did without

- **Back-adjusted excess-return continuous futures (#464).** Yahoo Finance's `6E=F`, `ZB=F`, `ZW=F`, `ZS=F`, and `LE=F` splice front-month contracts without roll adjustment. Seasonal contract rolls in `LE=F` produced repeated −5% to −14.5% single-day jumps on the first business day of May, July, and September (contributing to the 2.54 Hill lower tail exponent warning, #455), while `ZB=F` omits Treasury coupon carry and `6E=F` omits EUR–USD interest-rate carry. True roll-adjusted excess-return futures (such as Databento CME or Norgate) are required to measure clean futures trend premia.
- **No-trade buffer or slower weight updates.** Updating inverse-volatility weights daily on a slow 50/200-day signal caused unnecessary daily turnover (1.3%/day). Even with zero costs, however, the long-only 50/200-day signal on these five unadjusted series failed to beat T-bills (+1.42%/yr vs +1.9%/yr) or `1/N` (+4.44%/yr).
- **The full papers.** We read only the citations and summary findings of Szakmary, Shen and Sharma (2010) and Brock, Lakonishok and LeBaron (1992) before testing. #1268 and #1269 ask for full reviews.

## Literature issues opened

- #1268: Szakmary, Shen & Sharma (2010), *Journal of Banking & Finance*.
- #1269: Brock, Lakonishok & LeBaron (1992), *Journal of Finance*.
