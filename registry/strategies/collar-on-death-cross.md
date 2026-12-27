# Collar the S&P 500 during a 50/200-day death cross

## In brief

- **Claim:** Switching `SPY` into `CBOE-CLL` (the 95-110 collar) during a daily 50/200-day death cross cuts drawdown and beats `SPY`'s Sharpe ratio.
- **Rule:** Each day, hold `CBOE-CLL` while `SPY`'s 50-day average is below its 200-day average, and hold `SPY` otherwise.
- **Result:** Sharpe +0.74 against `SPY`'s +0.81 from 2009 to 2026, with a drawdown of 33.8% against 33.8%; candidate.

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

## Result

The harness ran `collar-on-death-cross` from 2009-10-20 to 2026-12-24 (4,325 daily bars) against `SPY` bought and held. The verdict is **candidate**, yet **the thesis failed**.

| Metric | `collar-on-death-cross` (net) | `SPY` buy and hold |
| --- | --- | --- |
| Total return | +505.8% | +772.7% |
| Return a year | +11.1% | +13.4% |
| Annual volatility | 15.5% | 17.1% |
| Sharpe ratio | +0.74 | +0.81 |
| Sortino ratio | 1.03 | 1.14 |
| Maximum drawdown | −33.8% | −33.8% |

- **Statistical checks:** The rule passed the deflated Sharpe ratio (`DSR 0.999` vs `0.95` over 1 trial), the maximum drawdown cap (`33.8%` vs `50%`), and the look-ahead oracle. It failed `excess after costs and tax` with a monthly Sharpe gap over bills of `−0.0881` (one-sided `p = 0.9834` over 207 months) and mean daily excess of `−0.0190%`. It also failed `StepM` on alpha and `pool candidate` (`4,299` in-market periods, exposure-null `p = 1.000`, `0.0` percentile).
- **After the source:** All 4,325 periods lie after the sample end of Brock, Lakonishok and LeBaron (1992) (`1986-12-31`). Over that span, the check reports a Sharpe ratio of `+0.85` against `SPY`'s `+0.91` and mean excess of `−0.010%` a period. The edge did not hold out of sample.
- **Factor regressions:** Against FF5 plus momentum (`4,284` periods), alpha is `−1.19%` a year (`SE 1.18%`) with a `Mkt-RF` loading of `0.85` (`R² = 0.90`). Against Carhart, alpha is `−1.04%` a year (`SE 1.18%`).
- **Costs and turnover:** Daily turnover was `0.0077` and total cost drag was `0.0249` (1% of gross Sharpe). Costs did not cause the underperformance.

## Why the thesis failed

The rule spent 782 of 4,325 days (18.1%) in `CBOE-CLL` across 10 spells. Another 26 sessions had zero exposure where `CBOE-CLL` lacked a bar, giving 99.4% time in market. The strategy lagged `SPY` in 9 of the 10 collar spells:

| Spell | Days | Strategy (net) | `SPY` | Gap |
| --- | --- | --- | --- | --- |
| 2010-07-08 to 2010-10-27 | 79 | +1.8% | +12.1% | −10.3 pp |
| 2011-08-16 to 2011-12-09 | 82 | −1.7% | +5.0% | −6.6 pp |
| 2011-12-13 to 2012-02-03 | 36 | +5.3% | +8.9% | −3.6 pp |
| 2015-09-01 to 2015-12-22 | 79 | +1.3% | +3.9% | −2.6 pp |
| 2016-01-13 to 2016-04-28 | 74 | +4.0% | +7.6% | −3.6 pp |
| 2018-12-10 to 2018-12-24 | 11 | −2.4% | −10.6% | +8.3 pp |
| 2018-12-26 to 2019-04-03 | 68 | +16.9% | +22.7% | −5.7 pp |
| 2020-04-01 to 2020-07-14 | 72 | +13.7% | +24.2% | −10.5 pp |
| 2022-03-16 to 2023-02-07 | 226 | −1.8% | −1.2% | −0.6 pp |
| 2025-04-16 to 2025-07-07 | 55 | +9.3% | +15.7% | −6.4 pp |

- **Fast crashes beat the 50/200 crossover.** During the Covid crash (2020-02-20 to 2020-03-23), the 50-day average stayed above the 200-day average. The rule held `SPY` and took the full `−33.8%` drawdown. The death cross triggered on 2020-04-01, right at the start of the rebound, where `CBOE-CLL` gained `+13.7%` against `SPY`'s `+24.2%`.
- **Rebound drag erased bear-market cushions.** During the 2022 decline (2022-01-03 to 2022-10-12), the collar cut the loss from `−24.2%` to `−18.9%`. Over the full 226-day spell through 2023-02-07, the late exit during the recovery wiped out that cushion (`−1.8%` vs `−1.2%`). The same pattern appeared in 2018–2019 (`+8.3 pp` saved in December 2018, `−5.7 pp` lost in Q1 2019) and in April–July 2025 (`−6.4 pp`).
- **Wrong payoff timing.** Entering a collar after a 50/200 death cross absorbs the first leg of a drop unhedged in `SPY`. It then pays for downside protection and caps monthly upside just as markets bounce.

## What the test lacked

- **Pre-2009 bear markets.** `CBOE-CLL` starts on 2009-10-16, so the backtest covers only the Covid crash and misses the 2000–2002 and 2008–2009 bear markets.
- **Strike reset on entry.** `CBOE-CLL` resets its 95% put on fixed quarterly dates rather than on the day the death cross triggers. Historical option quotes before 2009 (`wanted: spx-option-quotes-before-2009` in the YAML) would test both gaps.

## Literature

- Brock, Lakonishok and LeBaron (1992) is already tracked in open literature issue `#1269`.
- VijayaSai S (2024) is already reviewed in `docs/literature/death-cross-hedge.md`. This experiment opens no new literature issues.
