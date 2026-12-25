# Fade a large weekend gap in the major currency pairs

## In brief

- **Claim:** A major currency pair that opens after the weekend more than 0.2% from its Friday close moves back toward it over the next day.
- **Rule:** For the first 24 hourly bars of the week, hold each of seven major pairs against a weekend gap of more than 0.2%, else bills.
- **Result:** Sharpe -1.67 and -3.6% a year, against bills' +1.8% a year, from 2003 to 2026, with a drawdown of 62.4%; rejected.

## The claim

When a major currency pair opens after the weekend more than 0.2% away from its Friday close, it moves back toward the Friday close over the next day. A rule that holds each such pair against its gap for the first 24 hourly bars of the week, and bills at other times, earns a positive return before costs over Yahoo's hourly sample.

## The mechanism

Over the weekend, the interbank market is shut, but news still comes in. At the Sunday open in Wellington and Sydney, few dealers quote, and those that do have little depth. Orders that built up over the weekend, such as stop orders and the hedges of funds that rebalance on news, meet a thin book. So the first price can overshoot the news. When Tokyo, then London, open, the market has depth again, and liquidity providers take the other side of the overshoot. The rule takes the side of these liquidity providers. Those who lose to it are the traders who must trade at the open, such as stop orders and hedgers, and who pay for immediacy in a thin market.

Dao, McGroarty and Urquhart (2016) report this weekend overreaction in spot FX. After "a large price difference between Friday close and subsequent Monday open", most of their 8 major and 9 emerging currencies reverse over several horizons in the next week. They state that a reversal strategy is profitable after transaction costs and interest rates, also out of sample.

This is an `explore` draw on hourly `fx`. No unit in the registry trades the weekend gap. The earlier hourly FX units trade times of day: the local-hours pattern (`eurusd-us-hours`, `aud-nzd-sydney-hours-*`), the fixes (`usd-european-fix-reversal`, `usdjpy-gotobi-tokyo-fix`, `fx-month-end-equity-hedge`), FOMC days and the intraday momentum (`fx-intraday-momentum-us-close`). All of them were rejected.

## The sources

- Dao, T. M., McGroarty, F. and Urquhart, A. (2016). A calendar effect: Weekend overreaction (and subsequent reversal) in spot FX rates. *Journal of Multinational Financial Management* 37–38, 158–167. <https://doi.org/10.1016/j.mulfin.2016.11.001>. Only its abstract was read (IDEAS/RePEc). The full text is behind a paywall. The abstract states the publication year, 2016, but not the sample period, the size of a "large" gap or the holding period. So the spec gives `published: 2016` and no sample end, and the gap threshold and the hold below are this unit's choices, not the paper's.

## The dependency graph

The graph (`registry/graphs/all.json`, build of 2026-12-08) is built on daily series. No ticker report in `docs/tickers/` covers a currency pair. The rule reads only each pair's own hourly bars, so it uses no edge of the graph, and it neither agrees nor disagrees with one.

## The exact rule

- Tickers: the seven major pairs with hourly bars: `EURUSD`, `GBPUSD`, `AUDUSD`, `NZDUSD`, `USDJPY`, `USDCHF` and `USDCAD`, from Yahoo Finance. The draw suggests five of them. The rule is the same for each pair, so the other two are added for a larger sample, not on a result.
- Horizon: hourly.
- The gap: a new operator, `gap(hours, hold)`, added in its own PR first. At each bar, it finds the newest break of at least `hours` hours between two of the pair's bars with a close. Its value is the log change from the close before the break to the close of the first bar after it, when that first bar is fewer than `hold` bars back. At other bars, it has no value. Yahoo's hourly FX bars stop on Friday at about 21:00 UTC and start on Sunday at 23:00 UTC, so with `hours: 24` the break is the weekend, or a holiday such as 25 December. The first bar's close includes the first hour of trading. The rule can't trade before that bar closes in any case: it acts at the start of the next bar, and fills at that bar's close (`registry/README.md`, *When a rule acts*).
- Gate: `gap(hours, hold) > $big or gap(hours, hold) < $small`, with `big: 0.002` and `small: -0.002`. So only a gap of more than 0.2% either way counts. This is about two typical hourly moves of a major pair. It was chosen before the test and isn't tuned.
- Score: `difference($zero, gap(hours, hold))`, with `zero: 0`. With `side: sign`, a pair that gapped up is held short and a pair that gapped down is held long.
- Hold: `hold: 24` bars. So a position fills at the close of the week's second bar, and is held to the close of the 24th, about 00:00 to 23:00 UTC on Monday: the Tokyo, London and New York sessions of the first day.
- Sizing: equal shares among the pairs held, else bills.
- Benchmark: cash (three-month bills), because the rule is long and short in turn, and out of the market most of the week.
- Costs: the pairs' quoted spreads where the registry has one, else the harness's estimate, and each held pair's carry (`fxcarry`).

Yahoo keeps hourly FX bars for about two to three years, so the sample has about 150 weekends, and each pair gaps by more than 0.2% on only some of them.

## The result expected, and what refutes it

Expected: a positive return before costs, of a part of the gap. The rule makes two fills each time that it trades, at about 1 to 2 bp of spread each, against a gap of at least 20 bp. So if a third of the gap reverses, the net return is positive. Few weekends qualify, so the sample is small, and the verdict is likely `inconclusive` or `rejected` on the deflated Sharpe ratio, whatever the sign.

Refuted: a return before costs that is not positive, which says that large weekend gaps didn't reverse in the first day over this sample. A positive return before costs that the costs remove refutes the rule as a trade, not the pattern.

## The result

The test: `scripts/backtest.py fx-weekend-gap-reversal`, on Yahoo's hourly bars of the seven pairs from 2024-02-19 to 2026-12-10 (17,467 periods). Idle cash earned the three-month bill rate, a held pair earned or paid its carry (#1081), and costs came from the pairs' quoted spreads: 1 bp for EURUSD, GBPUSD and USDJPY, 2 bp for AUDUSD, USDCHF and USDCAD, and 3 bp for NZDUSD.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.005 against the level 0.95, over one trial. StepM doesn't reject a zero alpha, and the mean excess over bills is −0.0007% a period.

| Metric | Strategy, net | Bills |
| --- | --- | --- |
| Total | −1.0% | +12.8% |
| A year | −0.4% | +4.4% |
| Volatility | 3.0% | 0.2% |
| Sharpe ratio | −1.54 | n/a |
| Max drawdown | −6.8% | 0.0% |

The book was in the market 11.3% of the hours, 1,969 hourly periods in all. Costs came to 12.3% of capital.

**The gaps reversed a little before costs, but not by enough to pay for the trade.** The harness's trading-speed check reports that costs take 108% of the Sharpe ratio before costs. So the Sharpe ratio before costs is above 0, but small. A count from the same cached bars, after the test, shows the reason. Over about 147 weekends, 217 pair-weekends had a gap of more than 0.2%, with a mean size of 38 bp. From the close of the second bar after the break, where the rule fills, to the close of the 24th, the pair moved back by a mean of 8.0 bp (standard error 3.5 bp). The move was the right way in only 51% of them. Seven USDCAD weekends, with a mean of 60 bp, give much of the mean, and USDJPY, with the most large gaps (47), moved back by −0.7 bp. So about a fifth of the gap reversed in the first day, and the two fills of each trade cost about as much.

The thesis held only in its weak form. The return before costs was positive, as expected, and the costs removed it, which refutes the rule as a trade and not the pattern. But the reversal before costs is not far from noise on this sample.

**After the source.** The source states no sample end, so the split is at its publication, 2016-12-31, and all 17,467 periods are after it. The harness's out-of-sample report gives a Sharpe ratio of −0.10 after the date, and the mean excess over bills isn't above 0. The edge that the paper reports, after costs, didn't hold after its publication on this sample.

## What it had to do without

- **A long sample.** Yahoo keeps hourly FX bars only from early 2024, so the test has about 147 weekends. The paper's sample is longer, but its abstract doesn't give its dates. The YAML's `wanted` names Dukascopy's free tick data, which would give hourly bars from 2003.
- **The paper's own rule.** Only the abstract could be read, so the gap threshold (0.2%), the hold (24 bars) and the prices that measure the gap are this unit's choices. The paper may hold for longer: its abstract says that the reversal comes over several horizons in the next week.
- **The Monday open.** The gap is measured to the close of the first hourly bar after the weekend, not to the first quote. The rule can trade only at the close of the next bar. So any reversal in the first two hours is lost to the rule.

## Literature

- Issue #2482 reviews Dao, McGroarty and Urquhart (2016), for its sample end, its threshold, its holding period and its costs.

## Rerun on Dukascopy's history from 2003 (2026-12-18, #3287)

The pairs now read Dukascopy's hourly mid bars (`dukascopy`), not Yahoo's. The test spans 2003-05-11 to 2026-12-18, 147,440 hourly periods. Yahoo's history started on 2024-02-19.

| | Yahoo, from 2024 | Dukascopy, from 2003 |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -0.3% | -6.7% |
| Sharpe ratio, net | -1.56 | -3.67 |
| Maximum drawdown | -6.8% | -80.9% |
| Costs, of capital | 12.3% | 115.8% |
| Deflated Sharpe ratio | 0.00 | 0.00 |

The longer test agrees with the short one: the rule does not beat bills after costs over 23 years.

The `wanted` entry for Dukascopy's hourly bars is met, so the YAML no longer lists it.

## Rerun at the quoted spread (2026-12-20, #3296)

A fill on these pairs now pays the bar's own quoted spread, or the registry's minimum when that is wider (`open_familyoffice/costs/quotes.py`). Before, a fill before 2024 paid an estimate from the bars' ranges, which is mostly volatility. Both runs use the same bars, 2003-05-11 to 2026-12-18, 147,440 hourly periods.

| | Estimated spread before 2024 | Quoted spread |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -6.7% | -5.2% |
| Sharpe ratio, net | -3.67 | -3.09 |
| Maximum drawdown | -80.9% | -72.3% |
| Costs, of capital | 115.8% | 109.9% |
| Deflated Sharpe ratio | 0.00 | 0.00 |

The costs are lower at the quoted spread, but the verdict does not change. So the high estimate was not the cause of the rejection.

## Rerun with uncapped fills (2026-12-23, #3910)

The harness cut each fill on a Dukascopy bar to 10% of the bank's own volume, read as units of the currency. So a position was built in slices over many hours, and each slice paid the minimum commission. A bank's own volume isn't the market's, so it no longer caps a fill (`open_familyoffice/costs/quotes.py`). Both runs use the same bars and the same rule.

| | Capped fills | Uncapped fills |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -5.2% | -3.6% |
| Sharpe ratio, net | -3.09 | -1.67 |
| Maximum drawdown | -72.3% | -62.4% |
| Costs, of capital | 109.9% | 85.1% |
| Mean gross exposure | 7.0% | 9.6% |
| Deflated Sharpe ratio | 0.00 | 0.00 |

The verdict does not change.
