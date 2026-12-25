---
ticker: DEXBZUS
written: 2026-12-24T01:47:00Z
quarter: 2026Q4
data_through: 2026-12-18
driver: ""
summary: >-
  The number of Brazilian reals that buy one US dollar at noon in New York, from the Federal
  Reserve's H.10 release as FRED gives it, from 1995. A higher number is a weaker real. Nobody
  can trade the series, and a value becomes known only four to nine days after its date. The
  project reads it as a signal for coffee, sugar and Petrobras, and each rule that reads it was
  rejected. The rate rose 7.9% on 2026-10-26, the day after Brazil's presidential runoff.
sources:
  - "Registry dataset fred, series DEXBZUS (8,016 daily values, 1995-01-02 to 2026-12-18, with ALFRED's vintages from 2014-03-19)"
  - "Registry dataset yahoo-finance, series EWZ, EEM, PBR, DX-Y.NYB, SB=F, KC=F and CL=F"
  - "Registry dataset macro-calendar, series fomc.statement"
  - registry/tickers/DEXBZUS.yaml
  - registry/datasets/fred.yaml
  - registry/graphs/all.json
  - open_familyoffice/store/vintages.py
  - open_familyoffice/evaluation/conditions.py
  - "backtests/*.json for the strategies in section 6"
  - "scripts/ticker_news.py EWZ, run on 2026-12-24 for the sessions in section 7"
  - "PBR.md, section 7, for Brazil's presidential runoff of 2026-10-25"
  - "GLD.md, section 7, for the FOMC decision of 2026-12-09 (from Kitco, 2026-12-09)"
  - docs/literature/fred-api-point-in-time.md
  - docs/literature/political-uncertainty-risk-premia.md
  - docs/literature/carry.md
  - docs/literature/carry-fx-volatility.md
  - docs/literature/currency-momentum.md
---

## 1. What it is

`DEXBZUS` is the number of Brazilian reals that buy one US dollar, at the noon buying rate in New York, from the Federal Reserve's H.10 release (`registry/tickers/DEXBZUS.yaml`). FRED, of the Federal Reserve Bank of St. Louis, republishes it, and the `fred` dataset reads it from there.

**Read the sign with care.** The series counts reals for each dollar. So when it rises, the real gets weaker. `DEXUSEU` counts the other way, in dollars for each euro.

**Definition and method.** It is a rate at one time of day, noon in New York (`registry/datasets/fred.yaml`). It is not a close and not an average of the day. It is a price, so it has no seasonal adjustment.

**No venue, cost, carry or tax.** The registry marks the series `tradable: false`. It is a rate that the Fed records, not a price at which anybody deals. The registry has no instrument on the real itself. The nearest are `EWZ`, a fund of Brazilian stocks in dollars, and `PBR`, the American receipt of Petrobras. Both carry stock risk too.

**Release calendar, as the store shows it.** From March 2014 the store has a true vintage date for each value. Of these values, 2,778 became known on a Tuesday at 00:00 UTC, 398 on a Wednesday and 14 on a Thursday. They came in batches, 522 of them with five values and 128 with four. So FRED posts a week's values together, after the week ends. This report read no page of the Fed on the release's day or hour. So these are the dates that the store saw, not a published calendar.

**Revisions.** Two dates have a second vintage, and one of them changed the value (section 3).

## 2. Who runs it

Not applicable. The series is untradable. The Federal Reserve publishes it on its H.10 release, and FRED republishes it (section 1).

## 3. The data

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `fred` (`DEXBZUS`) | The H.10 noon rate, each business day from 1995-01-02 | Known four to nine days after its date, with true vintages only from 2014-03-19 |
| `yahoo-finance` (`EWZ`) | Brazilian stocks in dollars, daily from 2000-07-14 | Holds stock risk as well as the real |
| `gdelt` | No series for `DEXBZUS` or `EWZ` | No news count for this report |

- **History:** 8,016 daily values from 1995-01-02 to 2026-12-18. The profile finds no gap over 7 days. The longest is 6 days, from 1995-12-27 to 1996-01-02.
- **Point in time before 2014.** ALFRED's first vintage of the series is 2014-03-19. It holds 4,825 values, up to 2014-03-14. For those values the store has no record of the true release. The harness estimates it, as the value's date plus the usual lag for its weekday (`open_familyoffice/store/vintages.py`). So 60% of the history rests on a model of the release, not on a record. The estimate takes the first vintage's value as the value first published. A revision before March 2014 would not show ([review](../literature/fred-api-point-in-time.md)).
- **The release lag.** From March 2014, 3,175 of 3,190 values became known 4 to 9 days after their date. The longest lag was 15 days, for 2015-05-18. So a daily rule that reads the series sees the rate of about a week before.
- **The lag was long when it mattered this quarter.** The values of 2026-11-24, 2026-11-25 and 2026-11-27 all became known on 2026-12-08. The 5.0% fall of 2026-11-27 was 11 days old when a rule could first read it.
- **Revisions.** The value of 2026-08-03 went from 5.1041 to 5.0769 in a later vintage, a change of 0.5%. The value of 2020-08-28 got a second vintage with no change. The value of 1995-04-10 was missing from the first vintage, and came in July 2014.
- **The profile's units.** The series is untradable, so `scripts/ticker_profile.py` reads its daily changes in reals, not in percent. The rate was 0.84 in 1995 and 5.67 in 2026. So a change of 0.03 real was 3.6% then, and is 0.5% now. The profile's standard deviation, tails and calendar tables therefore give more weight to recent years.

**What our copy cannot show, and better sources:**

- **A tradable price of the real** (real futures, `6L`, from CME through Databento, paid, high): a rule could hold the real, not only read it. `brl-leads-coffee-sugar-weekly` already lists this source under `wanted`.
- **A Brazilian short rate** (source not yet chosen, high): the registry has short rates for the G10 currencies only. Without one, no rule can count the carry of the real. A return on the spot rate alone is not what an investor gets.
- **A rate known on its day** (a daily quote from a price provider, free, medium): a rule could read it at once. It would not wait a week.
- **Brazilian consumer prices** (source not yet chosen, medium): they would give the real exchange rate, which a value rule needs.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py DEXBZUS` through 2026-12-18. The yearly moves, the percent changes and the largest days come from the same store. They describe the past and test nothing.

- **Level:** the rate went from 0.844 on 1995-01-02 to 5.6691 on 2026-12-18. So the real lost 85% of its value in dollars in 32 years. The low is 0.832, on 1995-02-13, and the high 6.2021, on 2024-12-27.
- **Changes:** the mean daily change is 0.0006 real, with a standard deviation of 0.0330. In percent, the standard deviation is 0.98% a day.
- **Largest fall of the rate:** 2.4075 reals, from 3.945 on 2002-10-10 to 1.5375 on 2011-07-26. This was a gain for the real. The rate took 1,518 days to come back to the peak. The profile calls this the "largest loss", but a holder of reals lost in the other direction. From 2011-07-26 to 2024-12-27 the real lost 75% of its value in dollars.
- **Shape:** the skew is 0.15 and the kurtosis 13.33, against 3 for a normal distribution. The tail exponents are 2.40 ± 0.12 for falls and 2.36 ± 0.12 for rises. Both are below 3, so the tails are heavy. In percent, the skew is 0.60 and the kurtosis 16.9, so the large moves lean towards a weaker real.
- **Autocorrelation:** at lags 1, 5 and 21 the daily change shows 0.011, −0.033 and 0.008, against a standard error of 0.011. Only lag 5 passes two standard errors. That error assumes a constant variance, which this series does not have. Absolute changes show 0.393, 0.364 and 0.308, so volatility clusters strongly. Part of that comes from the rise of the level, as section 3 says.
- **Calendar:** the largest means are +0.002 on Mondays and +0.003 in September, each with a standard error of 0.001. They are two of 17 means.
- **Market conditions:** condition 1 is the calmest and condition 4 the most turbulent, by `VIXCLS` and `T10Y2Y`. The mean change is within two standard errors of zero in all four at the profile's precision. The standard deviation is 0.029, 0.038, 0.024 and 0.032. So the real's own volatility does not rise in step with US market turbulence.
- **Benchmarks:** the correlation is −0.196 with `SPY` (beta −0.55 ± 0.05), −0.148 with `GLD`, −0.083 with `BTC-USD` and −0.072 with `AGG`. The signs are negative because the series rises when the real falls. So the real tends to rise with US stocks and with gold.
- **Brazilian assets:** on the days that both have, the correlation of daily log changes is −0.575 with `EWZ` and −0.465 with `PBR`. Over spans of five days it is −0.791 and −0.627. Noon in New York and the close are different times, so the daily numbers understate the link.
- **Dollar and commodities:** over spans of five days the correlation is 0.257 with the dollar index. It is −0.244 with coffee, −0.212 with crude oil and −0.205 with sugar. The dollar index explains little of the real, so most of its moves are its own.
- **Dependency graph:** the latest build, of 2026-12-15, holds `DEXBZUS` and finds no usable edge into or out of it. The build as of 2020-01-01 suggests none either (`registry/graphs/suggested-edges.json`). It does suggest edges from `EWZ` into coffee and silver, at a lag of one day.

**Regimes and the largest moves.** The data give the dates. No source in this project gives the causes before 2026, so this report names none.

- **1995 to 1998, a managed path:** the rate rose 7% to 8% in each of 1996, 1997 and 1998. The daily standard deviation was 0.10% in 1998. No later year is close to that.
- **1999, the break:** the rate rose 9.1% on 1999-01-13 and 12.1% on 1999-01-15, the largest rise in the series. It went from 1.21 to 2.20 by 1999-03-03, and ended the year up 49.7%. Six of the twelve largest rises came from January to March 1999.
- **2001 and 2002, a second fall of the real:** the rate rose 18.5% and then 53.1%, the largest yearly rise. The peak of 3.945 came on 2002-10-10.
- **2003 to July 2011, the long gain of the real:** the rate fell in seven of the eight full years, to 1.5375. The exception is 2008, up 30.0%. October 2008 alone holds three of the twelve largest rises and three of the twelve largest falls.
- **August 2011 to 2015, the long loss:** the rate rose in each year, by 49.1% in 2015.
- **2016 to 2026, a wide range with a rising level:** the yearly moves go from −17.8% (2016) to +29.2% (2020). The rate rose 9.1% on 2017-05-18. It rose 27.4% in 2024 to its record, fell 11.4% in 2025, and is up 3.5% in 2026 to 2026-12-18.

**Hindsight.** The regimes above were drawn after the fact, from the finished chart. No rule could have named them at the time.

## 5. What drives it

- **Political and fiscal risk.** Pástor and Veronesi model a risk premium for political uncertainty, which is larger when the economy is weak ([review](../literature/political-uncertainty-risk-premia.md)). Their tests use the United States, not Brazil. The move of 2026-10-26, after the presidential runoff, fits the idea (section 7). One event does not test it.
- **Carry and crash risk.** Koijen, Moskowitz, Pedersen and Vrugt find that carry predicts returns in currencies, among other markets ([review](../literature/carry.md)). Menkhoff, Sarno, Schmeling and Schrimpf sort 48 currencies on carry. They find that the high-rate side loses when global FX volatility jumps ([review](../literature/carry-fx-volatility.md)). Our copy has no Brazilian short rate, so it can't say how much carry the real paid. The review of Brunnermeier, Nagel and Pedersen on carry trades and crashes is open (#1612).
- **Momentum in minor currencies.** Currency momentum earns most in currencies with high costs and high country risk, and little on liquid pairs after costs ([review](../literature/currency-momentum.md)). The paper warns that such currencies may not be tradable at the quoted price.
- **Commodities.** Brazil grows about a third of the world's coffee and exports more sugar than any other country (`brl-leads-coffee-sugar-weekly`). Chen, Rogoff and Rossi ask if the currencies of commodity exporters forecast commodity prices. Their review is open (#1587).
- **The dollar and risk appetite.** The real tends to gain when US stocks and emerging-market stocks rise (section 4). The link with the dollar index is weaker than the link with Brazilian stocks.

This report opens no new literature issue. The open issues above cover the sources that it names and that `docs/literature/` does not review.

## 6. What the project knows

No unit trades `DEXBZUS`: it is untradable. Two strategies read it, and no portfolio holds either. The numbers come from `backtests/`:

| Unit | Rule | A year | Sharpe | Benchmark | Verdict |
| --- | --- | ---: | ---: | --- | --- |
| `brl-leads-coffee-sugar-weekly` | Each week, `KC` and `SB` long after the real rose over five values, short after it fell | −25.1% | −1.06 | bills, +2.0% a year | rejected |
| `pbr-brl-fx-regime` | Each week, `PBR` when the real and `PBR` both rose over 63 values, else bills | +3.7% | +0.18 | `PBR` held, +9.5% a year, Sharpe +0.39 | rejected |

- **The lead into coffee and sugar was not there.** Costs took most of the loss. Before costs, the Sharpe ratio was only about +0.1 (the unit's write-up). After the source's publication in August 2010, the net Sharpe ratio was −1.39.
- **The gate on Petrobras cut the risk but not enough.** The drawdown fell from 95.4% to 50.6%, just over the harness's cap of 50%. The rule held `PBR` on 39% of days and missed much of its return. After 2010 its Sharpe ratio was +0.04, against +0.29 for `PBR` held.
- **Both rules read a rate about a week old.** The Petrobras rule uses a window of 63 values, so the lag matters little there. The coffee and sugar rule uses five values, so most of its window was in the past before it could act.
- **Related units that don't read the series.** `pbr-ewz-brazil-beta-spread` uses `EWZ` in place of the real, and was rejected with a Sharpe ratio of +0.01. `commodity-currencies-lead-commodities` tests the same lead with the Australian, New Zealand and Canadian dollars. It was rejected, also at +0.01.

**Earlier draws.** This is the first research draw on `DEXBZUS`. The explore draw `draw-1210044103` registered the series, for coffee and sugar. The project's fx draws have used the G10 currencies, because the registry has prices and short rates for those. None has traded the real.

## 7. This quarter

### The quarter's news

From 2026-09-30 to 2026-12-18 `DEXBZUS` rose 9.4%, from 5.1818 to 5.6691, so the real lost value. The quarter had three parts. The rate fell below 5 in early October, jumped after the election, and rose to 5.9847 on 2026-11-23, its highest value of 2026. Then it fell back part of the way.

| Noon rate of | Change | `EWZ` that session | `EWZ` less `SPY` |
| --- | ---: | ---: | ---: |
| 2026-10-05 | −4.49% | +12.54% | +11.87% |
| 2026-10-26 | +7.94% | −19.82% | −20.53% |
| 2026-10-27 | −1.95% | +0.44% | −0.12% |
| 2026-11-16 | +2.21% | −4.03% | −2.12% |
| 2026-11-27 | −5.02% | +9.81% | +8.19% |
| 2026-12-08 | +1.67% | −1.06% | −1.51% |

- **2026-10-26, after the runoff:** Luiz Inácio Lula da Silva won a fourth term over Flávio Bolsonaro on Sunday 2026-10-25 ([PBR](PBR.md), section 7). The markets were closed, so the session of Monday 2026-10-26 took the news. The rate rose 7.94%, from 5.0410 to 5.4415. That is the sixth largest daily rise since 1995, and the largest since 2017-05-18.
- **2026-10-05 and 2026-11-27:** these were the two largest gains of the real in the quarter, and `EWZ` rose on both days. The rate of 2026-11-27 is measured against 2026-11-25, because the series has no value for 2026-11-26. No source in this project gives the news of either day.
- **2026-10-28, the FOMC:** the statement came at 14:00 ET (`fomc.statement`), after the noon rate. The noon rate of 2026-10-29 rose 0.32%.
- **2026-12-09, the FOMC:** the FOMC raised its rate by 25 basis points, to 4.00% to 4.25% ([GLD](GLD.md), from Kitco, 2026-12-09). The statement came at 14:00 ET, after the noon rate. The noon rate of 2026-12-10 rose 0.98%.

The changes of the rate come from the store's values. The returns of `EWZ` come from `uv run python scripts/ticker_news.py EWZ`, with one `--event` for each session. **Sentiment:** not applicable. `gdelt` has no series for `DEXBZUS` or `EWZ`.

### Ahead

- **The release:** the store expects each week's values in one batch, after the week ends. A holiday can add a week to the lag, as in late November. So the last values of 2026 may not be known before the second week of January 2027.
- **Brazil:** the new presidential term begins on 2027-01-01 ([PBR](PBR.md), section 7).
- **The FOMC:** the next scheduled statements are on 2027-01-27 and 2027-03-17 (`fomc.statement`). The `macro-calendar` dataset has no decisions of Brazil's central bank.
- **The report:** it goes stale after 2026Q4, and a later research draw renews it.

## 8. Ideas

These are ideas to test, not edges. Each is in-sample to `data_through` and counts as a trial in its family when an explore draw builds it.

- **Brazilian stocks when the real's trend is up.** Each month, hold `EWZ` when `DEXBZUS`, as known then, fell over the last 126 values. Hold bills otherwise. The slow window makes the lag of a week matter less. Source: Pástor and Veronesi ([review](../literature/political-uncertainty-risk-premia.md)) and `pbr-brl-fx-regime`, which failed on one stock. Refuted if its Sharpe ratio after costs is not above that of `EWZ` held, or if the same rule on `EWZ`'s own price does as well. `data_through: 2026-12-18`.
- **Brazilian stocks sized by the real's volatility.** Each week, hold `EWZ` with a weight that falls as the 21-value volatility of `DEXBZUS` rises. Volatility clusters in this series (section 4). Source: Menkhoff and others on FX volatility ([review](../literature/carry-fx-volatility.md)). Refuted if it does not beat the same rule with `EWZ`'s own volatility on net Sharpe ratio. In that case the real adds nothing. `data_through: 2026-12-18`.
- **Brazilian stocks after a shock to the real.** When `EWZ` falls more than four of its own trailing standard deviations in a day and `DEXBZUS` later confirms a rise as large, hold `EWZ` for 21 sessions. Source: the premium for political uncertainty ([review](../literature/political-uncertainty-risk-premia.md)), and the move of 2026-10-26. The rule must wait until the rate is known, about a week on. Refuted if the mean return after such days is not above that of random 21-day spans (permutation test). There are few such days, so the test has little power. `data_through: 2026-12-18`.
- **The carry of the real in calm FX markets.** Hold the real against the dollar when global FX volatility is low, and bills otherwise. Source: Menkhoff and others ([review](../literature/carry-fx-volatility.md)). It needs `6L` futures or a Brazilian short rate first (section 3). Refuted if its Sharpe ratio after spreads is not above zero. Also refuted if one fall, such as that of 2015 or 2020, removes the carry earned before it. `data_through: 2026-12-18`.
