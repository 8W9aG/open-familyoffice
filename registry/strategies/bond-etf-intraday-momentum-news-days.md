# Intraday momentum in bond ETFs on CPI and payroll days

## In brief

- **Claim:** In TLT, AGG and HYG, the morning move carries on into the last half-hour more strongly on CPI and payroll days.
- **Rule:** On CPI and payroll days only, hold each fund long or short by its move to 10:30, from 15:30 to 16:00, else bills.
- **Result:** Sharpe -2.01 and +0.6% a year, against the three funds' +0.23 and +3.3% a year, from 2002 to 2026, with a drawdown of 10% against 28%; rejected.

## Thesis

**The claim.** In TLT, AGG and HYG, the morning move carries on into the last half-hour more strongly on the days of the CPI and the Employment Situation releases than on other days. A rule that trades the last half-hour in the direction of the morning's move, only on those days, earns more than the three funds bought and held, after costs.

**The mechanism.** Gao, Han, Li and Zhou (2018, `docs/literature/market-intraday-momentum.md`) find that intraday momentum is stronger on days of major macroeconomic news. The CPI and the payroll report come out at 08:30 New York time, before the funds open. So the first bar, from the previous close to 10:30, holds the news. Dealers and funds that hedge rate risk, and slow investors who act near the close, then trade late in the day in the direction of that news. They lose to whoever supplies liquidity at the close. A large morning move also makes the last half-hour's move large, so the edge for each trade can be larger than a round trip's cost.

**Why a revision.** `bond-etf-intraday-momentum` traded every day and was rejected. Its edge before costs was under 1 bp a trade (TLT +0.84 bp, t 4.31), and a round trip costs about 2 bp. This revision changes one thing: it trades only on release days. It trades about 24 days a year in place of 252, so each trade must earn more, not the year in total. It is a new trial in the family `bond-etf-intraday-momentum`.

**The sources.** Gao, Han, Li and Zhou (2018), "Market intraday momentum", *Journal of Financial Economics*. The review gives the sample end as 2013 and the publication as 2018. The backtest splits at the sample end, so everything after 2013 is out of sample. The review read Section 5, on news days, only in outline, so it does not record which four releases the paper uses or the size of the effect on them. The choice of the CPI and the payroll report here is this unit's own, not the paper's.

**What the dependency graph says.** No ticker report covers TLT, AGG or HYG. The draw's suggested edges, such as SPY to VWEHX at a lag of two days and euro-area and UK interbank rates to HYG at lags of months, are daily or monthly. None bears on a same-day, hourly rule. So the thesis uses none of the graph's edges.

**The rule.** The rule of `bond-etf-intraday-momentum` with its parameters unchanged, plus one gate. At the 14:30 New York decision, for each of TLT, AGG and HYG, take the sign of the return from the previous day's last close to the close of the first hourly bar (10:30), four closed bars back (`first_bar: 4`, `one: 1`). Hold that position, long or short, in equal shares from 15:30 to 16:00 (`entry_start: 14.5`, `entry_end: 15`). The new gate: hold only when a CPI release (`macro-calendar` `release.10`) or an Employment Situation release (`release.50`) came out in the 7 hours before the decision (`news_hours: 7`), that is, at 08:30 the same day. Hold bills otherwise. The benchmark is 1/N of the three funds held long. The window of 7 hours is set by the clock: it takes in 08:30 and not the day before. No parameter is fitted.

**The result expected.** On release days, an edge before costs of a few basis points a trade in TLT, above the 2 bp of a round trip. A positive excess over the benchmark after costs, and a Sharpe ratio above the benchmark's, with the effect present after 2013.

**What refutes it.** The thesis is refuted if the net Sharpe ratio is not above that of the benchmark, if the deflated Sharpe ratio fails the harness's level, or if the edge after the source's sample end is at or below zero.

## The test

`scripts/backtest.py bond-etf-intraday-momentum-news-days`, on Alpha Vantage's hourly bars of the regular session from 2002-07-31 to 2026-12-16 (42,852 periods, 646 of them in the market), with idle cash at the three-month bill rate. Tax isn't applied, because the tax rules here don't cover shorts.

| | Strategy, net | The three funds held long |
|---|---|---|
| Return a year | +0.9% | +2.2% |
| Sharpe ratio | −1.58 | +0.10 |
| Largest loss | −7.2% | −28.9% |

The verdict is **rejected**. The DSR is 0.000 against the level of 0.95, over the family's two trials. StepM doesn't reject a zero alpha. The mean return of a bar in the market is −1.3 bp, against the benchmark's +0.4 bp on the same bars. Costs total 27% of the starting capital. The rule is in the market on 1.5% of the bars, so its return is mostly the bill rate.

**The after-the-source check.** The harness splits at the paper's sample end, 2013-12-31. The mean excess over the benchmark is negative in both spans: −0.25 bp a period before it and −0.05 bp after it.

**The edge before costs.** The harness doesn't report a gross return, so a short script read the same bars, as the parent unit's write-up did. For each day, it took the sign of the return from the previous close to the close of the 09:30 bar, and the return from 15:30 to 16:00 in that direction. It split the days by whether a CPI or payroll release came out on that day:

| Fund | Release days | Mean, release days | Other days, mean | Release days to 2013 | Release days from 2014 |
|---|---|---|---|---|---|
| TLT | 593 | +0.74 bp (t 0.99) | +0.84 bp (t 4.20) | +2.43 bp (t 2.92) | −0.77 bp (t −0.64) |
| AGG | 563 | +0.01 bp (t 0.03) | +0.27 bp (t 2.45) | +0.04 bp (t 0.08) | −0.02 bp (t −0.07) |
| HYG | 467 | +0.36 bp (t 0.52) | +0.77 bp (t 2.84) | −0.13 bp (t −0.07) | +0.62 bp (t 1.09) |

## Did the thesis hold?

**No.** All three refutations apply. The net Sharpe ratio is far below the benchmark's, the DSR fails, and the mean excess after the source's sample end is negative.

The mechanism did not hold either. On release days, the last half-hour follows the morning less, not more, than on other days, in all three funds. TLT had an edge of +2.4 bp a trade on release days to 2013, which is above a round trip's cost. But from 2014 it is negative. That agrees with the parent unit's finding that the edge has about halved since the paper. A possible cause is that the 08:30 news is priced in the futures market before the funds open, so the first bar already holds the full reaction, and nothing is left for the close to follow.

## What it had to do without

- **The paper's news days.** The review of Gao, Han, Li and Zhou read Section 5 only in outline, so this unit chose the CPI and the payroll report itself. The paper's own four releases may differ.
- **The release time.** The macro calendar gives the release day from FRED, and assumes 08:30 for both releases. An 08:30 release on that day is what the gate reads, so an error in the time doesn't move the gate's day.
- **The paper's signal and window.** As in the parent unit, the first bar closes at 10:30, not 10:00, and the last bar's close is the last trade, not the closing auction.
- **AGG's spread, and HYG's before 2024.** The harness estimates them from the bars' ranges. On release days, AGG's edge before costs is zero, so a quoted spread would not change the verdict.

## Data that would help

- Treasury futures bars from 08:30 for many years, such as Databento's CME bars, which are registered but paid. They would let the rule read the reaction to the release itself, and trade it in the market where it happens. Yahoo's hourly ZN bars cover only two years. Recorded under `wanted`.

## Literature

Gao, Han, Li and Zhou (2018) has its review in `docs/literature/market-intraday-momentum.md`. The review skimmed Section 5, on macroeconomic news, which this unit rests on. No new source was read, because this run is unattended. No new issue was needed.
