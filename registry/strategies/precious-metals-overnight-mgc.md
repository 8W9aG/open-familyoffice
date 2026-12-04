# Overnight session hold in COMEX micro gold futures (MGC), with a quoted spread

Draw `draw-1204134626`: a revise draw for `precious-metals-overnight` (`strategies`, `commodities`, `hourly`). This unit is trial 4 of `family: precious-metals-overnight`. The three earlier members stay published unchanged. This thesis is committed before any test.

## In brief

- **Claim:** Gold futures earn their return over the night, so holding micro gold only from 17:00 to 08:00 ET beats bills at a realistic spread.
- **Rule:** Hold COMEX micro gold futures from the 17:00 ET close to the 08:00 ET close each day, else bills.
- **Result:** Sharpe +1.09 and +23.2% a year, against bills' +4.2% a year, from 2024 to 2026, with a drawdown of 14%; rejected.

## What failed in the family

- **Trial 1, `precious-metals-overnight`** (`GLD` and `SLV`): rejected. `SLV` cost too much, and the ETF's "night" held the US open.
- **Trial 2, `precious-metals-overnight-gld`** (`GLD` only): rejected. It still held the US open, and its DSR was too low.
- **Trial 3, `precious-metals-overnight-gc`** (`GC`, 17:00 to 08:00 ET): rejected on costs only. Before costs, the held night bars made +0.79 bps a bar (`t` +2.58), and the US-day bars lost −0.29 bps a bar. So the mechanism held. But costs took 105% of the Sharpe ratio before costs, about 12 bps a round trip. That cost is the harness's CHL estimate from hourly ranges, which is mostly volatility (#1175, #1659). `GC` has no quoted spread in `registry/tickers/`. A real COMEX gold spread is near one tick.

So trial 3 tested the cost model more than the strategy. This trial addresses that, and only that.

## Why a new ticker, and not a spread on `GC`

A `spread` on `registry/tickers/GC.yaml` would change the costs, and so the records, of the 25 other strategies and 2 portfolios that hold `GC`. That change belongs to #1659, which asks for quoted spreads on futures as a whole. This trial uses COMEX micro gold futures (`MGC`, 10 troy ounces) as a new ticker with its own quoted spread. No other unit holds `MGC`, so no other record changes.

`MGC` is also the contract that a family office can size. One `GC` contract is 100 ounces, about USD 370,000 at today's price. One `MGC` contract is about USD 37,000. The harness fills fractional contracts, so this matters for the live trade, not for the test.

## The claim

Gold earns its return outside US trading hours. Held only from the 17:00 ET close to the 08:00 ET close each day, COMEX micro gold futures beat bills after a realistic spread, IBKR's fees and UK tax.

## The mechanism

As in trial 3: Blose, Gondhalekar and Kort (2018) find that the return of gold comes overnight, not in the US day. The proposed causes are physical demand in Asia, the London price auctions, and a premium for holding risk while US markets are shut. US-hours hedgers and traders who hold gold only in US hours are the losers. `MGC` tracks the same COMEX gold price as `GC`, so it has the same night return.

## The sources

- Blose, L. E., Gondhalekar, V. and Kort, A. (2018). Overnight versus day returns in gold and gold related assets. *Journal of Economics and Finance* 42(3), 526–549. <https://doi.org/10.1007/s12197-017-9403-0>. No open copy was found, so this thesis gives no sample end and no publication day, only the year of the issue. Literature issue #1165 asks for a full review.
- Lou, D., Polk, C. and Skouras, S. (2019). A tug of war: Overnight versus intraday expected returns (`docs/literature/overnight-intraday-tug-of-war.md`): daily round trips are sensitive to costs.
- CME Group's Micro Gold and Silver futures overview (<https://www.cmegroup.com/education/courses/understanding-micro-futures-contracts-at-cme-group/micro-gold-and-silver-futures/micro-gold-and-micro-silver-futures-product-overview.html>): the contract is 10 troy ounces, quoted in USD 0.10 steps, so one tick is USD 1. CME's site refuses automated reads, so this was read from a search engine's excerpt of the page on 2026-12-04. NinjaTrader's MGC page also gives a tick of 0.1, worth USD 1.00.
- `precious-metals-overnight`, `precious-metals-overnight-gld` and `precious-metals-overnight-gc` (this registry): trials 1 to 3 of the family.

## The exact rule

- Family: `precious-metals-overnight` (trial 4).
- Ticker: `MGC` (Yahoo's continuous front month `MGC=F`), registered in this PR with a quoted spread of 1 bp. The tick is USD 0.10 an ounce. Gold was above USD 2,400 for the whole sample, so 1 bp is at least 0.24 dollars, more than two ticks. No page that could be read states a typical spread, so 1 bp is a bound of two ticks or more, not a measured spread.
- Horizon: `hourly`. Benchmark: `cash` (three-month bills, `DTB3`).
- Parameters: `open_hour: 16`, `exit_hour: 7`, the same as trial 3. They were not fitted.
- Condition (`when`): `clock(America/New_York) >= $open_hour or clock(America/New_York) < $exit_hour`. It acts at the 16:00 bar, so it buys at the 17:00 close. It sells at the 08:00 close.
- Sizing: `weights: equal`, `side: long`. Out of the window, the capital earns bills.

## The result expected, and what refutes it

Expected: costs fall from about 12 bps to under 2 bps a round trip. The night return before costs is as in trial 3. So the net return is more than bills, and costs take less than a third of the Sharpe ratio before costs.

Refuted as a strategy if the net excess return over `cash` is zero or less, if costs take more than a third of the Sharpe ratio before costs, or if DSR over the family's 4 trials is less than 0.95. Refuted as a revision if its net Sharpe ratio is not more than trial 2's (+0.59 on the refreshed record).

A risk known before the test: 2.4 years of hourly bars, all in a gold bull market, give a DSR test little power over 4 trials. A pass on costs with a fail on DSR would say that the strategy needs a longer sample (`databento-cme`), not that it fails.

## The result

The test: `scripts/backtest.py precious-metals-overnight-mgc`, on Yahoo Finance hourly `MGC=F` bars from 2024-07-15 to 2026-12-04 (13,750 hourly periods, 2.4 years). Idle cash earns FRED's three-month bill rate (`DTB3`), which is also the benchmark. Fills pay IBKR's USD 0.85 a contract and half of the 1 bp quoted spread. UK tax applies.

**Verdict label: rejected.** The look-ahead oracle, excess after costs and tax (+0.000031 a period over bills), position (mean gross exposure 60.7%), trading speed (costs take 12% of the Sharpe ratio before costs, within Carver's third), risk-free rate, UK tax, regulated venues and survivorship passed. These failed: **deflated Sharpe ratio** (DSR 0.000 against 0.95, over 4 trials) and **StepM** (it does not reject zero alpha at a family-wise error of 10%). Warnings: unadjusted futures rolls (#464), no crisis window, a heavy lower tail (exponent 2.11), and 9 suspect moves in the bars.

| Metric | Strategy, net | Bills (`DTB3`) |
| --- | --- | --- |
| Total | +64.6% | +10.3% |
| A year | +23.2% | +4.2% |
| Volatility | 16.6% | 0.2% |
| Sharpe ratio | +1.09 | — |
| Sortino ratio | +1.57 | — |
| Max drawdown | −14.1% | 0.0% |

Costs took 9.6% of capital over about 600 round trips: about 1.6 bps a round trip, against trial 3's 12 bps. Turnover was 8.8% a rebalance, and the position was in the market 60.8% of the time.

**Did the thesis hold? Yes on costs and net return, no on the verdict.** With a realistic spread, the night hold beat bills by about 19 points a year, and costs took 12% of the Sharpe ratio before costs, not 105%. So trial 3 failed on the cost model, not on the night return. Its net Sharpe ratio (+1.09) is more than every earlier member's, so as a revision it is not refuted. (The thesis named trial 2's +0.59, from the record that trial 3 read. On `main` today, trial 2's record is −7.47.) But it did not pass the multiple-testing checks. The `after the source` check has no span before the split (2018-12-31): the whole sample is after the source, with a net Sharpe ratio of +1.34 there.

**Why the DSR is 0.** The DSR counts the variance of the Sharpe ratios across the family's trials. On `main`, trials 1 and 2 already read Alpha Vantage's hourly `GLD` and `SLV` history from 2004 (#1360), and there they lose almost all capital (net Sharpe ratios −11.7 and −7.5, costs over 120% of capital). This PR did not change them. Those two values make the variance of the family's Sharpe ratios very large, so the expected best of 4 trials is far above +1.09. On 2.4 years of bars, StepM also has little power. Both say that a longer sample is needed (`databento-cme`), as the thesis expected.

## The family, rerun over 4 trials

`scripts/backtest.py precious-metals-overnight-mgc --family` reran each member so that each counts 4 trials. No verdict changed. The records of trials 1 to 3 changed only by the newest bars.

| Member | Sample | Net Sharpe ratio | Costs (share of capital) | DSR over 4 trials | Verdict |
| --- | --- | --- | --- | --- | --- |
| `precious-metals-overnight` (`GLD`, `SLV`) | 2004–2026 | −11.66 | 129.7% | 0.000 | rejected |
| `precious-metals-overnight-gld` (`GLD`) | 2004–2026 | −7.47 | 124.0% | 0.000 | rejected |
| `precious-metals-overnight-gc` (`GC`) | 2024–2026 | −0.37 | 73.3% | 0.000 | rejected |
| `precious-metals-overnight-mgc` (`MGC`) | 2024–2026 | +1.09 | 9.6% | 0.000 | rejected |

## What it did without

- **A measured spread.** No page that could be read states a typical `MGC` spread, and CME's site refuses automated reads. The 1 bp is a bound of more than two ticks at every price in the sample, read from the tick, not a quoted median. The night session is thinner than the US day, so a night fill can cost more than one tick. `databento-cme` quotes are recorded under `wanted`.
- **A long sample.** Yahoo keeps about 730 days of hourly bars, all in a gold bull market (gold went from about USD 2,400 to 5,600).
- **Adjusted rolls.** Yahoo's continuous series puts one contract after another with no adjustment (#464).
- **The full paper.** #1165 asks for a full review of Blose, Gondhalekar and Kort (2018).
- **A correction after the claim.** The claim commit cited CME's contract-specifications page for the tick. That page could not be read, so the source line now cites CME's micro gold overview, read from a search excerpt. The rule did not change.

## Literature issues opened

None. #1165 already covers Blose, Gondhalekar and Kort (2018), and Lou, Polk and Skouras (2019) is reviewed in `docs/literature/overnight-intraday-tug-of-war.md`.
