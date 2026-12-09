# Bitcoin, out of the week of Deribit's monthly options expiry

Draw `draw-1209001325`: an explore draw for a daily strategy in the crypto market. The draw suggested `FIL-USD`, `BITO`, `ETH-USD` and `BTC-USD`. No strategy reads the registered calendar of Deribit's option expiries (`market.deribit_expiry`, and its countdown in `market.ahead2`). This thesis was written before any test.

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
