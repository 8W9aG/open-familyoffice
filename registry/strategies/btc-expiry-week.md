# Bitcoin, out of the week of Deribit's monthly options expiry

Draw `draw-1209001325`: an explore draw for a daily strategy in the crypto market. The draw suggested `FIL-USD`, `BITO`, `ETH-USD` and `BTC-USD`. No strategy reads the registered calendar of Deribit's option expiries (`market.deribit_expiry`, and its countdown in `market.ahead2`). This thesis was written before any test.

## In brief

- **Claim:** Bitcoin earns less in the days up to Deribit's monthly options expiry than on other days.
- **Rule:** Hold BTC-USD, except from the Sunday to the Friday of each monthly expiry, when it holds bills.
- **Result:** Sharpe +0.11 against BTC-USD's +0.67 from 2020 to 2026, with a drawdown of 89% against 77%; rejected.

## The claim

Bitcoin earns less in the days up to Deribit's monthly options expiry than on other days. So hold BTC-USD all the time, except from the Sunday before each monthly expiry to the end of the expiry's Friday, and hold bills then. After costs, this earns more a unit of risk than BTC-USD held all the time.

## The mechanism

Deribit's monthly options expire at 08:00 UTC on the last Friday of the month. Holders of calls and the dealers who sold them hedge with spot and perpetual futures. As expiry nears, a call that is out of the money loses its delta, so a dealer who is short it sells the bitcoin that hedged it. If customers are net long calls, as a market of optimists may be, this selling is one-sided and falls in the last days. It stops at the expiry.

The traders who lose to the rule are the hedgers, who must sell on a timetable, and the holders who stay long while they do.

There are reasons to expect little. The dates are public, so others can trade ahead of them. Dealers may be long options and not short, and then their hedging damps moves and has no direction. The one study of options found here reports an effect of hours, not of days, so a week may be mostly noise.

## The sources

- Blasco, N., Corredor, P. and Satrústegui, N. (2023). Is there an expiration effect in the bitcoin market? *International Review of Economics & Finance* 85: 647–663. <https://doi.org/10.1016/j.iref.2023.02.013>. This is the main source. Only its abstract was read, because the full text refused the request. It says that "around the time of maturity there are significant changes in the trading volume, volatility and return of bitcoin", and that "the closer to the expiration time (shortly beforehand or afterwards), the more intense these effects are". It studies futures, not options, and the abstract gives no direction for the return. It gives no sample end, so the spec gives only the publication year, 2023.
- A study in *Finance Research Letters*, <https://doi.org/10.1016/j.frl.2026.110340>, read only as [CryptoSlate](https://cryptoslate.com/bitcoins-2-24-billion-friday-options-expiry-teased-a-reversal-then-gave-it-back-within-hours/) reports it on 2026-09-11. Over 1,059 Deribit expiry days from January 2021 to December 2023, bitcoin tended to fall in the hour before expiry and to reverse in the next two hours, when at-the-money open interest was in its top decile. This gives the direction, at a far shorter span than this rule's.

The step from those two sources to a week out of the market is this thesis's own.

## The exact rule

- Ticker: `BTC-USD`, daily bars from Coinbase Exchange, which include weekends.
- Signal: `deribit_monthly` in `macro-calendar`'s `market.ahead2`, the weekdays to the next monthly expiry. It is 5 on the Friday before, 1 on the eve and 0 on the day. Each bar is at 00:00 in New York.
- Condition (`when`): hold where `deribit_monthly > 5 or deribit_monthly < 2`, so be out where it is 2 to 5.
- Timing: a rule that acts on day d, at 00:00 UTC, reads the countdown of the last weekday before d. It fills at d's close and holds the return of day d + 1. On the Saturday before the expiry it reads Friday's 5, so it sells at Saturday's close. On the expiry's eve, Thursday, it reads Wednesday's 2 and stays out. On the Friday it reads Thursday's 1, and buys at Friday's close, 16 hours after the expiry. So it misses the returns of Sunday to Friday, six days a month.
- Start: the countdown has an expiry only since Deribit announced daily options, in January 2020. Before that it is 999 on each day, and the rule would be BTC-USD held. So the condition also reads `market.deribit_expiry`, whose first bar is 3 February 2020. Its `weekly` field is 0 or 1, so `weekly >= 0` is always true, and has no value before that bar. The run then starts where the signal starts.
- Sizing: all in BTC-USD, or all in bills (DTB3).
- Parameters: `far: 5`, `near: 2`, `zero: 0`. None was tuned. One trial.
- Benchmark: the default, BTC-USD held.

## The result expected, and what refutes it

- **Expected:** a lower mean return on the days out than on the days in, and a Sharpe ratio above BTC-USD's after about 12 round trips a year. The costs are a large hurdle: earlier units paid up to about 1% an entry on the range-estimated spread.
- **Refuted:** a Sharpe ratio at or below BTC-USD's after costs, or a mean return on the days out that isn't below that of the other days.

## The test

`uv run python scripts/backtest.py btc-expiry-week`, on Coinbase Exchange's daily bars for `BTC-USD`, from 2020-01-31 to 2026-12-08 (2,504 days). The run starts three days before the first expiry in `market.deribit_expiry`. Idle cash earns FRED's three-month bill rate (`DTB3`). Each fill pays Coinbase's taker fee of 0.9% (the US Intro tier) and half a spread estimated from the bars' ranges (#1175). UK tax applies. The benchmark is BTC-USD held. One trial.

## The result

**Rejected.** The record is `backtests/btc-expiry-week.json`.

| | Strategy, net | BTC-USD held |
|---|---|---|
| Return a year | −5.5% | +26.1% |
| Volatility | 55.4% | 60.5% |
| Sharpe ratio | +0.13 | +0.64 |
| Max drawdown | −88.5% | −76.7% |

- The deflated Sharpe ratio is 0.632 over 1 trial, against the level 0.95. StepM doesn't reject a zero alpha. The mean excess over BTC-USD is −0.087% a day.
- **The costs.** The rule was in the market on 80.4% of days and made 82 round trips. Each of its 164 fills cost 1.42% on average, so a round trip cost about 2.8% each month. The `trading speed` check says that costs take 77% of the Sharpe ratio before costs.
- **After the source** (split at the publication, 2023-12-31). Before it: Sharpe +0.29 against BTC-USD's +0.90 (1,431 days). After it: −0.01 against +0.32 (1,073 days).

**A diagnostic before costs.** This is BTC-USD's mean daily return on the days that the rule was out and in, from the record's series. It isn't a further trial. The t-statistic is of the difference, with unequal variances.

| Span | Days out | Days in | Difference | t |
|---|---|---|---|---|
| All | −0.024% (492 days) | +0.148% (2,012 days) | −0.172% | −1.13 |
| To 2023-12-31 | +0.114% (282 days) | +0.182% (1,149 days) | −0.068% | −0.29 |
| After it | −0.208% (210 days) | +0.104% (863 days) | −0.312% | −1.81 |

With no costs, the same days in and out give a Sharpe ratio of +0.75 against +0.64.

**Did the thesis hold? No.** The thesis said that a Sharpe ratio at or below BTC-USD's after costs refutes it, and the Sharpe ratio is far below. The sign of the effect is as claimed: the days out earned less than the days in, in both spans. But no difference is significant at 5%. Six days out save about 0.14% of loss a month, against costs of about 2.8%. So this rule can't pay for its trades at these fees, even if the effect is real.

## What it did without

- **The main source's full text.** Only its abstract was read. It studies futures, and gives no direction there. The week-long window is this thesis's own.
- **Open interest and dealers' positions.** The rule treats each expiry alike. The study of options reports an effect only when at-the-money open interest is high.
- **Quoted spreads and a lower fee tier.** The spread is estimated from the bars' ranges, and the fee is the lowest tier's. The fee alone is 1.8% a round trip, so better spreads wouldn't save the rule.
- **Expiries before 2020.** Deribit had monthly options earlier, but the registered calendar starts with its daily ones. The sample has 82 expiries that the rule could act on.

A revision could trade the same calendar through `BITO`, whose fills pay a stock's fee. It would be a new trial in this family, and it would carry the hindsight of the table above.

## Datasets wanted

`deribit-options-open-interest`, under `wanted` in the YAML: open interest by strike and expiry would let the rule act only before the expiries where hedging is large.

## Literature issues opened

- #2309: Blasco, Corredor and Satrústegui (2023), *Is there an expiration effect in the bitcoin market?*
- #2310: the study of Deribit's expiries in *Finance Research Letters* (2026).

## Note, 2026-12-30: an exit sells the units that remain after its costs

#4000 changed how many units an exit sells after costs, and reran only the futures records. This record still had the old exit costs, and #4893 reran it at the record's own time. 40 of 2,511 days change by more than 0.02 points, and the largest change is 0.04 points. The Sharpe ratio goes from +0.108 to +0.113, the return a year goes from −6.9% to −6.7%, and the largest drawdown goes from 88.6% to 88.5%. The verdict stays *rejected*. The text above keeps the figures of the earlier run.
