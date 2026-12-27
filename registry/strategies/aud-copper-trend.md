# The Australian dollar while copper rises

Draw `draw-1205000659`: a revise draw for a daily strategy in the fx market, of `aud-calm-filter`. This thesis was written before any test.

## In brief

- **Claim:** Hold AUDUSD only while copper's price is rising, and it beats holding AUDUSD, as the Australian dollar follows the metals that Australia exports.
- **Rule:** Each day, hold AUDUSD long while copper's front-month close rose over the last 63 days, else bills.
- **Result:** Sharpe +0.24 against AUDUSD's +0.08 from 2006 to 2026, with a drawdown of 31% against 39%; rejected.

## The claim

The Australian dollar follows the prices of the metals that Australia exports. Commodity prices trend. So hold AUDUSD long while copper's price rose over the last 63 daily bars, and bills while it fell. This rule has a higher Sharpe ratio than AUDUSD bought and held.

## What failed in `aud-calm-filter`

`aud-calm-filter` held AUDUSD while the VIX was low. It was rejected: Sharpe ratio -0.22 against AUDUSD's +0.08, over bills. The rule held AUDUSD from 2012 to 2015 and in 2021, when the VIX was low but the Australian dollar fell. Its write-up said that the large moves of the Australian dollar come from rates and commodity prices, which the VIX does not measure. This revision replaces the VIX with a commodity price. It keeps the rest: one pair, long or bills, a daily check.

## The mechanism

Metals and energy are most of Australia's exports. When their prices rise, Australia's terms of trade improve, more dollars flow in to buy its exports, and the Australian dollar rises. Chen and Rogoff (2003) found that world commodity prices in US dollars explain much of the real exchange rate of the Australian and New Zealand dollars. Commodity futures prices also trend: time-series momentum earns money in commodities (Moskowitz, Ooi and Pedersen 2012). If copper's trend persists, and the Australian dollar follows copper, copper's past trend tells when to hold the Australian dollar. The ones who lose are holders of the Australian dollar who stay in when metal prices fall, such as in 2008, 2011 to 2015 and 2022.

Copper is a proxy. Iron ore is Australia's largest export, and no registered dataset prices it. Copper is the base metal with the longest daily series here (COMEX front month, `HG=F` on Yahoo), and it moves with industrial demand from China, as iron ore does.

## The sources

- Chen and Rogoff (2003), "Commodity currencies", Journal of International Economics 60(1), doi:10.1016/S0022-1996(02)00072-7. It finds a contemporaneous link of commodity prices and the exchange rate, not a forecast. The trend is this test's addition. Its sample is quarterly data that ends before the backtest starts in 2006, so all of the backtest is after it. The spec gives no `source`, because the rule is not the paper's.
- Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`: commodity futures trend.
- Chen, Rogoff and Rossi (2010), #1587, found the opposite direction: commodity currencies forecast commodity prices. `commodity-currencies-lead-commodities` tested that direction and was rejected. If the currency leads, copper's trend may come too late to help.
- `aud-calm-filter`, the unit that this revises.

## The exact rule

- Ticker: AUDUSD, with its quoted spread and its two short rates (#1081).
- Signal: copper's front-month close (`yahoo-finance` `HG=F`, read as a series, not held) rose over the last `lookback: 63` daily bars, which is about one quarter. 63 bars is the window of `commodity-currencies-lead-commodities`, chosen so that it is not tuned here.
- Sizing: the whole book long AUDUSD while the signal holds, else bills.
- Benchmark: the default, AUDUSD bought and held.
- Family: `aud-calm-filter`. This is the family's second trial.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above AUDUSD's, with a smaller drawdown, since copper fell in 2008, from 2011 to 2015 and in 2022.

Refuted if the net Sharpe ratio is at or below AUDUSD's, or the deflated Sharpe ratio is below the harness's level.

## The result

**Note, 2026-12-16 (#2983): the rerun on 2026-12-13 reads copper back-adjusted at its rolls.** Protocol 10 (#2836) back-adjusts Yahoo's continuous futures, such as `HG=F`, at each roll. This rule reads `HG=F` only through a `series:` operand, so the protocol 10 rerun skipped it (#3176). The protocol 11 rerun was its first run on the adjusted copper. The signal changed on 951 days, and AUDUSD's returns did not change. The Sharpe ratio is +0.25, against +0.21, and the drawdown is 30.6%. The verdict stays rejected: the DSR is 0.64 over the family's 3 trials.

**Note, 2026-12-10:** the numbers below come from a run before #2391, which moved Yahoo's daily FX bars before 2010-08-04 to their correct day. On the rerun for `aud-copper-own-trend` (draw `draw-1210095817`), this unit has a Sharpe ratio of +0.20 against AUDUSD's +0.08, a drawdown of 30.5% against 39.4%, and costs that take 13% of its Sharpe ratio, within Carver's limit. The verdict stays rejected: the deflated Sharpe ratio is 0.60 over the family's 3 trials, against the level of 0.95. The faults below, a late signal and costs of 89%, do not hold on the current record. The summary above gives the current record.

Rejected. Run on 2006-05-17 to 2026-12-04, 5,346 daily periods, with IBKR's FX commission (#1189) and each pair's carry (#1081). The Sharpe ratios are of the return over bills.

| Metric | Strategy, net | AUDUSD bought and held |
| --- | --- | --- |
| A year | +0.1% | +2.0% |
| Volatility | 7.9% | 12.4% |
| Sharpe ratio | -0.16 | +0.08 |
| Max drawdown | -51.9% | -39.4% |

- The deflated Sharpe ratio is 0.20 over the family's 2 trials, against the level of 0.95. StepM does not reject it, and its mean excess over AUDUSD held is negative.
- It held AUDUSD 55% of the days. Its costs take 89% of its Sharpe ratio before costs, over Carver's limit of a third. The signal switches often around a 63-day return of zero, and each switch pays the spread and IBKR's minimum commission.
- The filter did what it should in 2008: +9.1% against AUDUSD's -15.1%. In 2009 it gained 42.5% against 30.5%.
- After 2010 it failed. It trailed AUDUSD in 11 of the 16 years from 2011 to 2026, and trailed it most in 2011 (-12.2% against +4.3%), 2016, 2017 and 2021. Its worst drawdown, -51.9%, ran from March 2011 to April 2025. A likely reason is that copper's quarter trend came after the Australian dollar's move, not before it. The years were measured; the lag was not.
- The family's first trial, `aud-calm-filter`, was rerun so that its record counts two trials. Its verdict stays rejected.

Refuted: the net Sharpe ratio is below AUDUSD's, and the drawdown is larger, not smaller. The result fits Chen, Rogoff and Rossi (2010) (#1587): the commodity currency leads the commodity price, so copper's past trend is too late a signal for the Australian dollar. The two trials of the family both fail. Neither the VIX nor a commodity trend timed the Australian dollar here.

## What it had to do without

- Iron ore, Australia's largest export, has no registered daily price, so copper stands in for it. The spec lists it under `wanted`.
- Copper is Yahoo's continuous front month (`HG=F`), with roll jumps that a 63-day return reads as price moves (#464).

## Literature

Chen and Rogoff (2003) is not in `docs/literature/` and no open issue covers it, so this PR opens #2059. Chen, Rogoff and Rossi (2010) already has #1587, and Moskowitz, Ooi and Pedersen (2012) has `docs/literature/time-series-momentum.md`.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +3.33% | +3.25% |
| Sharpe ratio, net | +0.253 | +0.242 |
| Maximum drawdown | -30.6% | -31.3% |
| Costs, of capital | 13.9% | 16.5% |
| Deflated Sharpe ratio | 0.643 | 0.630 |

The verdict does not change.
