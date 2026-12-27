# Collar the S&P 500 during a 50/200-day death cross

## Claim

Hold unhedged `SPY` while its 50-day simple moving average is at or above its 200-day simple moving average. Switch to `CBOE-CLL` (the Cboe S&P 500 95-110 Collar Index, copied with listed options) while the 50-day average is below the 200-day average. Checked daily, this rule earns a higher net Sharpe ratio and a smaller maximum drawdown than `SPY` bought and held.

## Mechanism

- **Regime persistence in equity volatility and drawdowns.** Prolonged equity bear markets exhibit high realised volatility and negative return clustering. A 50-day moving average below a 200-day moving average marks sustained downward momentum rather than a brief dip.
- **Why a collar instead of cash.** Moving to Treasury bills during a death cross (`docs/literature/death-cross-hedge.md`) cuts drawdowns in slow bear markets. However, it exits late after fast crashes and misses sharp rebounds while waiting for the 50-day average to cross back up. `CBOE-CLL` stays invested in the S&P 500 throughout the death-cross regime. It captures rebounds up to +10% a month while the quarterly three-month 95% put limits further downside.
- **Why a collar instead of a naked monthly put.** Buying a one-month 95% put (`CBOE-PPUT`) after a downtrend starts pays elevated front-month implied volatility. `CBOE-CLL` buys a three-month 95% put once a quarter and sells a one-month 110% call each month. That short call harvests elevated implied volatility during stressed regimes and funds part of the put.
- **Why unhedged `SPY` in uptrends.** While the 50-day average is at or above the 200-day average, the rule holds unhedged `SPY`. That avoids both the ongoing net option premium drag and the +10% monthly upside cap.
- **Who is on the other side.** During bear-market rallies, investors pay up for out-of-the-money upside calls to chase rebounds or cover short positions, funding part of the collar's three-month put. Meanwhile, put sellers accept crash exposure during a downtrend in exchange for option premium.
- **Limits of the mechanism.**
  - **Lagged entry and exit.** A 50/200 crossover turns only after a large drop. The collar is therefore off during the first leg of a fast crash such as February–March 2020. It also stays on during the early stage of a V-shaped recovery, when a +10% monthly rally can hit the short 110% call strike.
  - **Fixed quarterly put strikes.** `CBOE-CLL` resets its 95% put once a quarter rather than on the day the death cross triggers. The existing put may already sit far out of the money or near expiry when the rule switches in.
  - **Short sample without 2008.** `CBOE-CLL` starts on 2009-10-16 (`registry/datasets/cboe-indices.yaml`), so the sample misses the 2000–2002 and 2008–2009 bear markets where slow trend filters historically added the most value.

## Sources

- **Brock, Lakonishok and LeBaron (1992).** William Brock, Josef Lakonishok and Blake LeBaron, "Simple Technical Trading Rules and the Stochastic Properties of Stock Returns", *Journal of Finance* 47(5), December 1992, pp. 1731–1764 (`doi:10.1111/j.1540-6261.1992.tb04681.x`, open literature issue `#1269`). Sample: daily Dow Jones Industrial Average closes from 1897 to 1986 (`sample_end: 1986-12-31`, `published: 1992-12-01`). The paper tests daily moving-average crossovers including `(50, 200)` on US equities. It does not test option overlays. The entire `CBOE-CLL` sample from 2009-10-16 forward is out of sample relative to this paper.
- **VijayaSai S (2024), reviewed in `docs/literature/death-cross-hedge.md`.** That review tests the daily 50/200 moving-average crossover on `SPY` into three-month Treasury bills from November 1993 to November 2026. It recorded 31 switches and 22.7% time out of stocks. The post leaves the defensive asset open.
- **Cboe S&P 500 95-110 Collar Index Methodology** (`registry/tickers/CBOE-CLL.yaml`). Defines the index rule copied by `CBOE-CLL`: long S&P 500, long a quarterly three-month 95% put, and short a monthly one-month 110% call, with `roll_bps: 1.5` and `spread.bps: 4.0`.

**Hindsight.** I know from `docs/literature/death-cross-hedge.md` that a 50/200 switch into cash missed the 2020 Covid crash and lagged the 2020 rebound. I also know that 2009–2026 was mostly a bull market with downturns in 2011, 2015–2016, 2018, 2020 and 2022. I have not computed any return or Sharpe ratio of `CBOE-CLL` before writing this thesis.

## Dependency graph

Neither `CBOE-CLL` nor `SPY` has a report in `docs/tickers/`. The 2020-01-01 suggested-edges build (`registry/graphs/suggested-edges.json`) lists no edges for either ticker. This thesis uses no edge from the dependency graph.

## Rule

- **Universe:** `CBOE-CLL` and `SPY`.
- **Benchmark:** `SPY` bought and held.
- **Horizon:** Daily, evaluated at each daily close and traded at the next close.
- **Parameters:** `fast = 50`, `slow = 200`, `one = 1`.
- **Signal:** Compare `mean(ticker(SPY), 50)` with `mean(ticker(SPY), 200)` using `SPY`'s total-return series so ex-dividend drops do not distort the moving averages.
- **Allocation:**
  - When `mean(ticker(SPY), 50) < mean(ticker(SPY), 200)`: hold 100% `CBOE-CLL`.
  - When `mean(ticker(SPY), 50) >= mean(ticker(SPY), 200)`: hold 100% `SPY`.
- **Costs:** The harness charges `SPY`'s spread (`1.0 bp`) and `CBOE-CLL`'s spread (`4.0 bps`) on switches, plus `CBOE-CLL`'s monthly option roll cost (`1.5 bps` on each third Friday held).

## Expected and refuting results

- **Expected:** Over the common `CBOE-CLL` / `SPY` sample (2009-10-16 to 2026-12), the rule spends roughly 15% to 25% of days in `CBOE-CLL`. Turnover stays low at about 1 to 2 switches per year. It reduces maximum drawdown relative to `SPY` and achieves a net Sharpe ratio above `SPY` bought and held.
- **Refuting:** The thesis fails if the rule's net Sharpe ratio does not beat `SPY` bought and held. It also fails if `CBOE-CLL` does not outperform `SPY` during the death-cross spells, or if the harness rejects the strategy on statistical checks.
