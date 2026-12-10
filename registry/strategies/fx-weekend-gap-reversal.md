# Fade a large weekend gap in the major currency pairs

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
