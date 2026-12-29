# REITs while stocks are calm, long Treasuries while they are turbulent and still a hedge, hourly

Draw `draw-1229165751`: an explore draw for an hourly strategy in the real estate market. This thesis was written before any test.

## The claim

REITs earn their premium while US stocks are calm. Long-term Treasuries earn the flight to quality while stocks are turbulent, but only while bonds move against stocks. So a book that holds `VNQ` in calm hours, `TLT` in turbulent hours with a negative stock-bond correlation, and bills in other turbulent hours earns a higher Sharpe ratio than `VNQ` and `TLT` bought and held. Its largest drawdown is also smaller.

## Why this test

[`hyg-tlt-rotation-spy-volatility-hourly`](hyg-tlt-rotation-spy-volatility-hourly.md) made the same claim for high-yield bonds. It is a `candidate`: its Sharpe ratio was +0.55 against +0.22. If its mechanism is general, it should also work on another asset that sells off when stocks are turbulent. So this unit moves the rule to `VNQ` and changes no parameter. It is a test of whether that result carries over. It revises no unit, so it names no `family`.

I knew these results before I wrote this thesis:

- `vnq-vol-target-hourly` scales `VNQ` to a 12% volatility on a week of hourly bars. Its Sharpe ratio was +0.46 against +0.31, and it was rejected. It missed most of the recovery of 2009, because volatility was still high then.
- `vnq-tlt-while-treasuries-hedge` holds half `VNQ`, and half `TLT` while their correlation is negative. Its Sharpe ratio was +0.35 against +0.32.
- `vnq-tlt-property-duration-equal-risk` and `vnq-tlt-property-duration-barbell` hold both funds at equal risk, or the stronger one. Both were below 1/N.
- `vnq-sell-on-stress-and-downtrend` and `vnq-baa-stress-exit` leave `VNQ` in stress. Both were below `VNQ`.
- `commodity-gold-rotation-spy-volatility-hourly` has the same volatility state on commodities. Its Sharpe ratio was +0.33 against +0.30, and it was rejected.

**Hindsight.** I chose this rule because it did well on `HYG` and `TLT`, over almost the same years. The `TLT` half of the book is the same trade in the same hours, so it is not new evidence. Only the `VNQ` half is. No bar of this backtest is out of sample, and the harness's count of one trial is too low. A fair count has at least three: the commodity unit, the high-yield unit and this one.

## The mechanism

- **Calm.** Property companies borrow against their buildings, and their shares pay a premium for that risk. Over short spans, REITs move with stocks. In calm markets the holder collects the rent and the premium.
- **Turbulent.** When stocks turn volatile, funds with risk limits sell what moves with stocks, and buy Treasuries. Volatility clusters, so the selling can last longer than the week that starts it. The holders who cut their risk late lose to the rule.
- **The end of a crisis.** The signal compares a week with a year, not with a fixed level. In a long crisis the year's volatility rises too, so the state turns calm while volatility is still high in absolute terms. So the rule can buy `VNQ` early in a recovery, where a volatility target can't.
- **The correlation.** Treasuries gain from the flight when the shock is about growth. When it is about inflation or the central bank's rate, stocks, REITs and bonds fall together. The sign of the correlation tells which one is in charge.

**What speaks against it.** `VNQ` is about three times as volatile as `HYG`, and its largest gains come in turbulent weeks after a fall. A rule that waits for calm can miss them. The commodity unit failed in this way.

## The sources

No paper states this rule. These sources bear on it:

- **Baele, Bekaert, Inghelbrecht and Wei (2020)**, [`docs/literature/flights-to-safety.md`](../../docs/literature/flights-to-safety.md): on flight-to-safety days, bonds beat stocks by about 2.7%, and the days cluster when stocks are under stress. But they are under 2% of days, and are known only afterwards.
- **Campbell, Sunderam and Viceira (2017)**, [`docs/literature/campbell-sunderam-viceira-bonds.md`](../../docs/literature/campbell-sunderam-viceira-bonds.md): the covariance of stocks and bonds moves over time and changes sign.
- **Hoesli and Oikarinen (2012)**, [`docs/literature/reits-real-estate-or-stocks.md`](../../docs/literature/reits-real-estate-or-stocks.md): over short spans, REITs move with the stock market. So the stock market's volatility is a fair signal for them.
- **Harvey et al. (2018)**, [`docs/literature/impact-of-volatility-targeting.md`](../../docs/literature/impact-of-volatility-targeting.md): less exposure in volatile times raises the Sharpe ratio of stocks and credit. The paper does not test REITs.

The direct source is the record of the high-yield unit, which read the data to 2026-12-24. The spec's `source` names it with `sample_end: 2026-12-24`.

## What the dependency graph says

Section 4 of [`docs/tickers/VNQ.md`](../../docs/tickers/VNQ.md) and of [`docs/tickers/TLT.md`](../../docs/tickers/TLT.md) say that the latest build has no usable edge for either fund. This rule uses no edge.

## The exact rule

- **Tickers:** `VNQ` and `TLT`, on hourly bars from `alpha-vantage-intraday`. The rule reads `SPY` and never holds it.
- **The volatility signal:** the standard deviation of `SPY`'s last 35 hourly returns (five sessions of 7 bars), over that of its last 1,764 (252 sessions), less 1.
- **Turbulent:** the state starts when the signal is above 0.25. It ends when the signal is at or below 0, or when the last bar above 0.25 is 147 bars (21 sessions) old.
- **The correlation signal:** the correlation of the hourly returns of `TLT` and `SPY` over the last 147 bars is negative when the volatility of `SPY` ÷ `TLT` is above that of `SPY` × `TLT`.
- **The book:** `VNQ` at 100% while the state is calm. `TLT` at 100% while it is turbulent and the correlation is negative. Bills otherwise.
- **How the rule tells the funds apart:** the volatility of each fund's price over `VNQ`'s is exactly 0 for `VNQ` only. The high-yield unit tests that the price ratio is 1. That is not safe here, because the prices of `VNQ` and `TLT` cross.
- **Parameters:** `short: 35`, `long: 1764`, `open: 0.25`, `close: 0` and `hold: 147`, those of the high-yield unit. I run this one version only.
- **Benchmark:** `VNQ` and `TLT` bought and held.

## The result expected, and what refutes it

Expected: a Sharpe ratio about 0.1 above the benchmark's, and a drawdown near 40%.

The thesis is refuted if the net Sharpe ratio is at or below the benchmark's, or if the largest drawdown is not smaller. If both hold but the exposure null does not reject, the claim about timing is not supported. I expect the check after costs and UK tax to fail, as it did for the high-yield unit, because each switch realises a gain that is taxed as income.
