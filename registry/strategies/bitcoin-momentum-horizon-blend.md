# Bitcoin time-series momentum, equal blend of 1-, 3- and 12-month horizons

Draw `draw-1215094754`: a revise draw for `bitcoin-momentum-180d` (weekly, crypto). It is a new trial in the family of `crypto-momentum`, whose members stay published. This thesis was written before any test of the rule.

## In brief

- **Claim:** Blending 1-, 3- and 12-month Bitcoin trend signals cuts the 180-day rule's drawdown and lifts its Sharpe ratio.
- **Rule:** Each week, hold BTC-USD in thirds (0, 1/3, 2/3 or 1) by how many of its 30-, 91- and 365-day returns exceed zero, else bills.
- **Result:** Sharpe +1.06 against BTC-USD's +0.95 from 2016 to 2026 on Coinbase's prices, with a drawdown of 73% against 84%; rejected.

## What failed in `bitcoin-momentum-180d`

It holds BTC-USD each week while its 180-day return is above zero, and three-month Treasury bills otherwise. On Coinbase Exchange's daily prices from 2016-01-19 to 2026-12-12 (3,981 periods), it is rejected:

- **Its Sharpe ratio barely matches buy and hold.** Net Sharpe is +1.01 against BTC-USD's +1.00 held; its Sharpe ratio over bills trails the benchmark by −0.003844 a period, and its mean excess over BTC-USD is −0.0412% a period (+50.9% a year against +55.4%). Over 11 trials in `crypto-momentum`, its deflated Sharpe ratio is 0.857 against the level of 0.95.
- **Its drawdown is still 71.5%,** against BTC-USD's 83.8%. A single 180-day binary threshold is slow to exit after a multi-month rally: BTC-USD can lose half its value from a peak and still sit above its price 180 days earlier, so the rule holds 100% through the opening leg of a crash.
- **It is also slow to re-enter after a trough.** After a deep bear market, BTC-USD can rally for months while still below its price 180 days earlier, leaving the book 100% in bills. Before 2022, its Sharpe ratio trailed BTC-USD held (+1.33 against +1.51, mean excess −0.067% a period).
- **Volatility targeting did not solve the risk-return trade-off.** `bitcoin-momentum-180d-vol-target` already tested scaling BTC-USD to 40% volatility on 90 days; it cut drawdown to 51%, but Baur and Dimpfl (2018, reviewed in `docs/literature/asymmetric-volatility-cryptocurrencies.md`) show Bitcoin lacks the equity leverage effect, so scaling by total volatility trims exposure in high-volatility rallies just as much as in crashes.

## The claim

Replacing the single 180-day binary switch of `bitcoin-momentum-180d` with an equal blend of 1-, 3- and 12-month (30-, 91- and 365-day) long-only time-series momentum signals—holding 0, 1/3, 2/3 or 1 of the book in BTC-USD depending on how many horizons are positive—cuts the maximum drawdown and lifts the net Sharpe ratio above both `bitcoin-momentum-180d` and BTC-USD bought and held, while keeping trading costs within a third of the gross Sharpe ratio.

## The mechanism

Hurst, Ooi and Pedersen (2017, reviewed in `docs/literature/century-of-trend-following.md`) blend 1-, 3- and 12-month time-series momentum equally across a century of markets so that faster and slower horizons diversify timing risk. Applied long-only to a single volatile coin, stepping the allocation in thirds addresses both sides of a single binary lookback's failure:

1. **Earlier de-risking at peaks:** When an uptrend breaks, the 30-day and 91-day returns turn negative well before a slow lookback does, cutting exposure to two-thirds and then one-third instead of holding 100% through the initial crash.
2. **Earlier participation in recoveries:** After a severe drawdown, the 30-day and 91-day returns turn positive before a 6- or 12-month return recovers, re-entering at one-third and two-thirds rather than waiting entirely in bills.
3. **Smaller flips around zero:** Each horizon controls one-third of the book, so a noisy boundary crossing trades one-third of capital rather than the entire book.

**Who loses to it:** Buy-and-hold investors who stay fully invested through multi-month reversals, and single-lookback trend followers who stay 100% long until a slow window flips or sit 100% flat during early recoveries.

**The evidence against it:**

- Hurst, Ooi and Pedersen (2017) tested 67 traditional futures (commodities, equities, bonds and FX), long and short, volatility-targeted and rebalanced monthly—not a single long-only cryptocurrency rebalanced weekly.
- Adding a 30-day and a 91-day leg trades more often than a 180-day rule. In this family, the 7-day rule (`crypto-momentum`) was destroyed by whipsaws and trading costs. Under Coinbase Exchange's taker fees (`coinbase-advanced-us`) and range-estimated spreads (#1175), the faster legs could lose more to false breaks and costs in sideways markets than they save at turning points.
- Re-entering at one-third when the 30-day return turns positive during a bear market also exposes the book to bear-market rallies that fail.

## The sources

- Hurst, Ooi and Pedersen (2017), "A century of evidence on trend-following investing", *Journal of Portfolio Management* 44(1), 15–29, doi:10.3905/jpm.2017.44.1.015. Reviewed in `docs/literature/century-of-trend-following.md`. Its sample runs from 1880 to 2016 (`sample_end: 2016`), and it was published in 2017 (`published: 2017`). The harness splits the backtest at `2016-12-31` for the `after the source` check, putting 2017 to 2026 out of sample.
- Liu and Tsyvinski (2021), for cryptocurrency time-series momentum, as `bitcoin-momentum-180d` cites it (#1158).
- Baur and Dimpfl (2018), "Asymmetric volatility in cryptocurrencies", *Economics Letters* 173, 148–151, reviewed in `docs/literature/asymmetric-volatility-cryptocurrencies.md`, for why Bitcoin lacks the equity leverage effect behind volatility targeting.
- `bitcoin-momentum-180d`'s published record (`backtests/bitcoin-momentum-180d.json`), read before choosing this revision.

## What the dependency graph says

No research report exists yet for `BTC-USD` in `docs/tickers/`, and `registry/graphs/suggested-edges.json` holds no suggested edges for `BTC-USD`. This rule uses no edge of the dependency graph.

## The exact rule

At the start of each ISO week, for `BTC-USD` alone (`family: crypto-momentum`):

- **Three trend horizons:** trailing returns on daily closes over `fast: 30` daily bars (one month), `medium: 91` daily bars (three months) and `slow: 365` daily bars (twelve months). These are Hurst, Ooi and Pedersen's 1-, 3- and 12-month lookbacks in calendar days for a 24/7 market (matching `time-series-momentum-crypto-blend`), fixed in advance and not tuned.
- **Allocation:** each horizon with a return strictly above zero contributes one-third of the book (`0`, `1/3`, `2/3` or `1` in `BTC-USD`). The remainder stays in three-month Treasury bills (DTB3).
- **Benchmark:** `BTC-USD` bought and held, the default for one ticker.

Because the slowest leg needs 365 daily bars instead of 180, the run starts about six months later than `bitcoin-momentum-180d` (mid-2016 rather than January 2016).

## The result expected, and what refutes it

**Expected:** a maximum drawdown under 65% (improving on `bitcoin-momentum-180d`'s 71.5%), a net Sharpe ratio above both `bitcoin-momentum-180d` on the family rerun and `BTC-USD` bought and held on the same window, trading costs within Carver's one-third speed limit, and a higher Sharpe ratio than buy and hold after the source's 2016 sample end.

**Refuted if:** the maximum drawdown is 65% or deeper, or the net Sharpe ratio does not beat both `bitcoin-momentum-180d` (on the same rerun) and `BTC-USD` bought and held, or trading costs take more than a third of the Sharpe ratio before costs. Because this is the 12th trial in `crypto-momentum`—where all 11 prior members are currently rejected by the deflated Sharpe ratio—a harness verdict of `rejected` on DSR is likely even if the blend improves on `bitcoin-momentum-180d`.

## The result

The test: `scripts/backtest.py bitcoin-momentum-horizon-blend --family`, on Coinbase Exchange's daily `BTC-USD` from 2016-07-26 to 2026-12-13 (3,793 periods). Idle cash earns FRED's three-month bill rate (`DTB3`), and the run pays `coinbase-advanced-us` fees and range-estimated spreads. The returns are before UK tax. The rule was run once with the fixed 30-, 91- and 365-day lookbacks.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.901 against the level of 0.95 over the family's 12 trials, StepM does not reject a zero alpha, and the unit does not qualify for the shared pool (exposure null p = 0.168 against 0.05). Unlike `bitcoin-momentum-180d`, however, it passes the `excess after costs and tax` check: its Sharpe ratio over bills beats buy and hold by +0.000861 a period (against `bitcoin-momentum-180d`'s −0.003844). Its arithmetic mean excess over `BTC-USD` is −0.0416% a period, while its compounded return (+52.0% a year) exceeds buy and hold (+50.8%) because volatility is 18 points lower.

| Metric | This revision, net | `bitcoin-momentum-180d`, net (full run) | `BTC-USD` bought and held (blend window) |
| --- | --- | --- | --- |
| Window | 2016-07-26 to 2026-12-13 | 2016-01-19 to 2026-12-13 | 2016-07-26 to 2026-12-13 |
| A year | +52.0% | +50.9% | +50.8% |
| Volatility | 49.1% | 54.6% | 67.4% |
| Sharpe ratio | +1.07 | +1.01 | +0.95 |
| Sortino ratio | +1.62 | +1.55 | +1.41 |
| Max drawdown | −73.0% | −71.5% | −83.8% |
| Deflated Sharpe ratio | 0.901 | 0.861 | |
| Mean gross exposure | 61.6% | 65.9% | 100% |
| Time in market | 88.4% | 65.9% | 100% |
| Turnover a period | 1.52% | 0.70% | |
| Costs' share of Sharpe ratio | 13% | 6% | |

On the common window from 2016-07-26 to 2026-12-13 (dropping the first six months of 2016, before the 365-day leg is ready), `bitcoin-momentum-180d` earned +46.5% a year at 54.7% volatility (excess Sharpe +0.92, max drawdown −71.5%), so the horizon blend outperformed it by +5.5 points a year at 5.6 points lower volatility on identical dates.

**The thesis is refuted by its own test on drawdown, even though risk-adjusted return improved.**

- **Drawdown failed the pre-registered bar:** the maximum drawdown was −73.0%, worse than the 65% ceiling and 1.4 points deeper than `bitcoin-momentum-180d`'s −71.5%. The trough ran from 2017-12-16 to 2019-02-14. Two forces named in the thesis's counter-evidence drove it: after 2017's parabolic rise, the 365-day leg stayed positive far longer into 2018 than a 180-day leg, keeping at least a third of the book exposed; and the 30-day leg re-entered at one-third during bear-market rallies that failed (keeping time in market at 88.4% against `bitcoin-momentum-180d`'s 65.9%).
- **Later bear markets and recovery behaved as claimed:** the blend hit its 2018–2020 trough over a year earlier than `bitcoin-momentum-180d` (2019-02-14 against 2020-05-24) and was down only 15.2% from December 2017 to May 2020 against `bitcoin-momentum-180d`'s 36.0%. In the 2021–2022 bear market (2021-11 to 2023-01), its drawdown was −41.1% against `bitcoin-momentum-180d`'s −48.1% and `BTC-USD`'s −76.7%.
- **Sharpe ratio and trading speed passed:** net Sharpe rose to +1.07 (above `bitcoin-momentum-180d`'s +1.01 and buy and hold's +0.95), and costs took 13% of gross Sharpe, well within Carver's one-third limit despite more than doubling turnover.

**After the source.** The harness splits at the end of Hurst, Ooi and Pedersen's sample, 2016-12-31. Across the 3,634 periods from 2017 to 2026, the Sharpe ratio is +1.08 against `BTC-USD`'s +0.96, matching the full-sample Sharpe advantage, though arithmetic mean excess is −0.027% a period (so the `after the source` warning still flags). Before 2017 (159 periods), it was +2.73 against +2.59.

## Its family's trials

This trial makes 12 in the family of `crypto-momentum`, so all 11 earlier members were rerun on data to 2026-12-13. One verdict changed: `crypto-momentum-180d-correction-capped` moved from `rejected` to `candidate`, as adding a 12th trial with a Sharpe of +1.07 slightly narrowed the spread of the family's Sharpe ratios and lifted its deflated Sharpe ratio from 0.949 to 0.951 against the level of 0.95. A dated note has been added to its write-up. The other 10 earlier members stay `rejected`.

## What it did without

- **Quoted crypto spreads.** `BTC-USD`'s spread is estimated from daily price ranges (#1175), not observed order-book quotes (`wanted`: `crypto-quoted-spreads`).
- **A cross-section with dead coins.** One surviving coin (`BTC-USD`) rather than a survivorship-free crypto universe (#663).
- **Shorting and multi-asset breadth.** Hurst, Ooi and Pedersen's (2017) rule is long-short across 67 futures markets at monthly rebalance; this long-only single-asset crypto test isolates horizon blending alone.

## Literature issues opened

None new. `docs/literature/century-of-trend-following.md` and `docs/literature/asymmetric-volatility-cryptocurrencies.md` already review Hurst, Ooi and Pedersen (2017) and Baur and Dimpfl (2018), and #1158 covers Liu and Tsyvinski (2021).
