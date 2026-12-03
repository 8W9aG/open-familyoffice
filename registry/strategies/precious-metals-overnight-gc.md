# Overnight session hold in COMEX gold futures (GC)

Draw `draw-1203104938`: a revise draw for `precious-metals-overnight` (`strategies`, `commodities`, `hourly`). This unit is trial 3 of `family: precious-metals-overnight`. `precious-metals-overnight` and `precious-metals-overnight-gld` stay published unchanged. This thesis is committed before any test.

## In brief

- **Claim:** Gold futures earn their return over the night, so holding GC only from 17:00 to 08:00 ET beats bills.
- **Rule:** Hold COMEX gold futures from the 17:00 ET close to the 08:00 ET close each day, else bills.
- **Result:** Sharpe -0.35 and -2.9% a year, against bills' +4.2% a year, from 2024 to 2026, with a drawdown of 28%; rejected.

## What failed in the family

- **Trial 1, `precious-metals-overnight`** (`GLD` and `SLV`): rejected. `SLV` cost too much and added volatility. Costs took 43% of the Sharpe ratio before costs.
- **Trial 2, `precious-metals-overnight-gld`** (`GLD` only): rejected. Net Sharpe ratio +0.87, costs 22% of the Sharpe ratio before costs, DSR 0.888 against 0.95. It lost to `GLD` bought and held (the competitor check).
- **A problem in both trials: the "overnight" bar is not overnight.** `GLD` trades only from 09:30 to 16:00 ET. So the held position runs from the 16:00 close to the 10:30 close. It holds the US opening hour, and the 08:30 ET US macro releases go into the opening price. The test can't separate the night from the open.

## The claim

Gold earns its return outside US trading hours. COMEX gold futures (`GC`) trade almost 24 hours a day, so a hold can be put on the real night: from the 17:00 ET close to the 08:00 ET close. This window has the Asian and London sessions, and it stops before the 08:30 ET US releases and the US day. Held only in this window, `GC` beats bills after costs and tax.

## The mechanism

Blose, Gondhalekar and Kort (2018) find that the return of gold and of gold-related assets comes overnight, not in the US day. The proposed causes are physical demand in Asia, the London price auctions, and a premium for holding risk while US markets are shut. In the US day, hedgers sell COMEX futures, and US macro news moves gold both ways. The losers are traders who hold gold only in US hours, and hedgers who pay to move risk in those hours.

A futures contract also lets the hold leave out the US open, which the `GLD` trials could not do. The futures are deeper than the ETF, so a fill should cost less.

## The sources

- Blose, L. E., Gondhalekar, V. and Kort, A. (2018). Overnight versus day returns in gold and gold related assets. *Journal of Economics and Finance* 42(3), 526–549. <https://doi.org/10.1007/s12197-017-9403-0>. The publisher's page could not be read (it asks for a login), and no open copy was found. So this thesis gives no sample end and no publication day, only the year of the issue. Literature issue #1165 asks for a full review.
- Lou, D., Polk, C. and Skouras, S. (2019). A tug of war: Overnight versus intraday expected returns. *Journal of Financial Economics* 134(1), 192–213 (`docs/literature/overnight-intraday-tug-of-war.md`): daily round trips are sensitive to costs.
- `precious-metals-overnight` and `precious-metals-overnight-gld` (this registry): trials 1 and 2 of the family.

## The exact rule

- Family: `precious-metals-overnight` (trial 3).
- Ticker: `GC` (COMEX gold futures, Yahoo's continuous front month `GC=F`). Yahoo's hourly `GC` bars start on the hour, from 18:00 ET to 16:00 ET. There is no bar from 17:00 to 18:00.
- Horizon: `hourly`. Benchmark: `cash` (three-month bills, `DTB3`).
- Parameters: `open_hour: 16`, `exit_hour: 7`. The numbers were chosen before any test, from the session times above. They were not fitted.
- Condition (`when`): `clock(America/New_York) >= $open_hour or clock(America/New_York) < $exit_hour`.
  - The rule acts at the 16:00 bar, so it buys at the 17:00 close and holds from the 18:00 reopen.
  - The last bar that it acts on is the 06:00 bar, so it holds the 07:00 bar. At the 07:00 bar the gate is off, so it sells at the 08:00 close.
  - Over a weekend, the Friday 16:00 gate holds the position to the Sunday reopen, as the `GLD` trials did.
- Sizing: `weights: equal`, `side: long`. Out of the window, the capital earns bills.

## The result expected, and what refutes it

Expected: the gross return of `GC` in the held window is larger per bar than in the US-day bars (08:00 to 16:00 ET bars). After costs and UK tax, the net return is more than bills.

Refuted as a mechanism if the gross return per bar in the held window is not more than in the US-day bars. Refuted as a strategy if the net excess return over `cash` is zero or less, if costs take more than a third of the Sharpe ratio before costs, or if DSR over the family's 3 trials is less than 0.95. Refuted as a revision if its net Sharpe ratio is not more than trial 2's +0.87.

A risk known before the test: `GC` has no quoted spread in `registry/tickers/`, so the harness estimates its spread from the bars' ranges. That estimate is mostly the bar's volatility (#1175). With about 250 round trips a year, the estimated costs can be much more than a real spread of one tick (USD 0.10, less than 1 bp).

## The result

The test: `scripts/backtest.py precious-metals-overnight-gc`, on Yahoo Finance hourly `GC=F` bars from 2024-07-11 to 2026-12-03 (13,708 hourly periods, 2.4 years). Idle cash earns FRED's three-month bill rate (`DTB3`), which is also the benchmark. Fills pay IBKR's futures costs and a spread estimated from the bars' ranges. UK tax applies.

**Verdict label: rejected.** The look-ahead oracle, position (mean gross exposure 60.7%), risk-free rate, UK tax and regulated venues and survivorship (a fixed set of tickers, #1058) passed. These failed: **deflated Sharpe ratio** (DSR 0.132 against 0.95, over 3 trials), **StepM** (it does not reject zero alpha at a family-wise error of 10%), and **excess after costs and tax** (−0.000010 a period over bills). Costs took **73.1% of capital** and **105%** of the Sharpe ratio before costs (trading speed, over Carver's limit of a third).

| Metric | Strategy, net | Bills (`DTB3`) |
| --- | --- | --- |
| Total | −6.8% | +10.4% |
| A year | −2.9% | +4.2% |
| Volatility | 16.5% | 0.2% |
| Sharpe ratio | −0.35 | — |
| Max drawdown | −28.5% | 0.0% |

**The signal before costs.** The bars below are Yahoo's hourly `GC=F` closes from 2024-07-15 to 2026-12-03, read on 2026-12-03 outside the harness. Each return is close to close, so the 18:00 bar's return starts at the 16:00 bar's close. The roll jumps are in both groups, because the series is not adjusted (#464).

| Bars (New York start hour) | Role | Bars | Mean gross (bps a bar) | `t`-stat | Hit rate | Compounded |
| --- | --- | --- | --- | --- | --- | --- |
| 18:00 to 07:00 | Held (the night) | 8,331 | +0.79 | +2.58 | 51.2% | +87.0% |
| 08:00 to 16:00 | Bills (the US day) | 5,387 | −0.29 | −0.62 | 50.9% | −17.0% |

**Did the thesis hold? Yes as a mechanism, no as a strategy.** Before costs, all of gold's gain in this sample came in the night window, and the US day lost money. This is the split that Blose, Gondhalekar and Kort (2018) report, and the window is now clean of the US open and of the 08:30 ET releases. The `after the source` check has no span before the split (2018-12-31), so the whole sample is after the source: the net Sharpe ratio after it is negative.

The strategy failed on costs. About 600 round trips cost 73% of capital, about 12 bps a round trip. That is the harness's spread estimate from hourly ranges, which is mostly volatility. One COMEX gold tick is USD 0.10, under 0.3 bp at prices near USD 4,000. So this test measures the cost model at least as much as the strategy. #1659 asks for a quoted spread on futures, as #1175 did for FX pairs. The net Sharpe ratio (−0.35) is less than trial 2's (+0.59 on the refreshed record), so as a revision it is refuted too.

## The family, rerun over 3 trials

`scripts/backtest.py precious-metals-overnight-gc --family` reran each member so that each counts 3 trials. No verdict changed.

| Member | Net Sharpe ratio | Costs (share of capital) | DSR over 3 trials | Verdict |
| --- | --- | --- | --- | --- |
| `precious-metals-overnight` (`GLD`, `SLV`) | +0.27 | 28.2% | 0.394 | rejected |
| `precious-metals-overnight-gld` (`GLD`) | +0.59 | 13.4% | 0.608 | rejected |
| `precious-metals-overnight-gc` (`GC`) | −0.35 | 73.1% | 0.132 | rejected |

## What it did without

- **A real spread for `GC`.** The harness estimates the spread from the bars' ranges (#1659). `databento-cme` quotes are recorded under `wanted`.
- **A long sample.** Yahoo keeps about 730 days of hourly bars, all in a gold bull market. The night split can't be tested across gold's 2011–2015 bear market without `databento-cme`.
- **Adjusted rolls.** Yahoo's continuous series puts one contract after another with no adjustment (#464).
- **The full paper.** The publisher's page asks for a login, and no open copy was found. #1165 asks for a full review.

## Literature issues opened

None. #1165 already covers Blose, Gondhalekar and Kort (2018), and Lou, Polk and Skouras (2019) is reviewed in `docs/literature/overnight-intraday-tug-of-war.md`. #1659 (not a literature issue) asks for quoted spreads on futures.
