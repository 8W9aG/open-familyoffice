# Short the Australian and New Zealand dollars for the Sydney session, after a fall overnight

## The claim

The Australian and New Zealand dollars fall against the US dollar in Sydney trading hours by more after they fell in the hours before. A rule that holds a pair short for the whole Sydney session only after the pair fell by more than one standard deviation of a 16-hour move since the last Sydney close earns more each held session than its costs.

## Why a revision

This is the third trial in the family of `aud-nzd-sydney-hours-short`.

- `aud-nzd-sydney-hours-short` held AUDUSD and NZDUSD short from 09:00 to 17:00 Sydney time on every weekday. Before costs it earned about 2.8 bp a session, as Breedon and Ranaldo (2013) predict. But the costs took about 5.9 bp a session, and it was rejected.
- `aud-nzd-sydney-hours-fade` held the short only after a rise of more than one standard deviation overnight. Its held hours earned about 0.05 bp an hour before costs, against 0.10 bp for the unconditional rule. So the sessions after a large rise earned less, not more, and the reversal thesis was refuted. Its gate also moved with a 16-hour window in the session. So it opened and closed about 360 times, not once a held session, and its costs were higher than the thesis expected.

This revision addresses both failures:

1. **The sign of the condition.** The fade's sessions after a rise earned less than the average session. If the overnight move predicts the Sydney move at all, it predicts it with the same sign. So this revision holds the short after a large fall overnight, not after a large rise.
2. **A gate fixed for the session.** The rule reads the overnight move once, on the first bar of the session, and keeps that decision to 17:00. So a held session pays one entry and one exit, and no more.

This direction was chosen after the fade's result was known. The family's trial count gives that choice its cost in the deflated Sharpe ratio.

## The mechanism

Breedon and Ranaldo (2013) find "a significant tendency for currencies to depreciate during local trading hours". Local customers buy foreign currency in their own hours, and dealers sell them the US dollar at a concession.

The overnight fall adds a second flow. A large fall of AUD or NZD in London and New York hours is mostly news that reached the market in those hours: a fall in risk assets, a US rate surprise, or a fall in commodity prices. The holders who decide most of the AUD and NZD flow are local: Australian and New Zealand funds that hedge their foreign assets, and local exporters and importers. They act in their own hours. So part of their response to the news comes in the next Sydney session, in the direction of the news. This is the delayed reaction that market intraday momentum describes. Gao, Han, Li and Zhou (2018) find that SPY's return from the previous close to the morning predicts its return late in the same day, and that the prediction is stronger on volatile days and on days of news (`docs/literature/market-intraday-momentum.md`).

After a large fall overnight, the two flows point the same way: the local-hours depreciation and the delayed local response. After a large rise, they point opposite ways, which agrees with the fade's weaker sessions. The people who lose to the rule are the local holders who adjust late, and the dealers who take the other side of their flow.

## The sources

- Breedon, F. and Ranaldo, A. (2013). Intraday patterns in FX returns and order flow. *Journal of Money, Credit and Banking* 45(5), 953–965, August 2013. <https://doi.org/10.1111/jmcb.12032>. This is the main source. As for the other units of the family, only the abstract was read, and it doesn't state its sample end. So the spec gives only the publication year, 2013, and the whole sample is after the source.
- Gao, L., Han, Y., Li, S. Z. and Zhou, G. (2018). Market intraday momentum. *Journal of Financial Economics* 129(2), 394–414. Reviewed in `docs/literature/market-intraday-momentum.md`. It studies SPY, not currencies. The step from SPY to AUD and NZD is this thesis's own.
- `aud-nzd-sydney-hours-short.md` and `aud-nzd-sydney-hours-fade.md`, the earlier trials and their costs.

Elaut, Frömmel and Lampaert (2018), on intraday momentum in FX, would bear on this directly. Its text could not be read (the publisher refused the fetch), so this thesis does not rest on it.

## The exact rule

- Tickers: `AUDUSD` and `NZDUSD`, Yahoo Finance's hourly bars.
- Horizon: hourly. Family: `aud-nzd-sydney-hours-short`.
- The overnight move: `ratio(return(price, $overnight), volatility(price, $vol_window))`, for each pair on its own, with `overnight: 16` and `vol_window: 480`, as in the fade. On the bar that starts at 08:00 Sydney time, the 16-bar return runs from the last Sydney close at 17:00 to 09:00. A 16-hour move has a standard deviation of √16 = 4 hourly ones under a random walk.
- The gate, fixed for the session: on the bar that starts at 08:00 + k hours Sydney time, for k from 0 to 7, the rule reads the overnight move `lag`ged by k bars, that is, its value on the 08:00 bar. The pair is held while that value is below `floor: -4`, a fall of more than one standard deviation of a 16-hour move. So a pair that passes the gate on the first bar is held from 09:00 to 17:00, and a pair that fails it is not held that session. The grammar has no operator that reads a value at the session's open, so the gate is eight clauses of `clock` and `lag`, one for each bar of the session.
- Score: `difference($zero, price)`, below 0, so with `side: sign` a pair that passes the gate is held short.
- Sizing: equal shares among the pairs held.
- Benchmark: cash (three-month bills).
- Costs and carry: as in the family, 2 bp for AUDUSD and 3 bp for NZDUSD a fill, and a short pair pays its carry.
- The values are the family's: the session hours, the 16-bar window, the 480-bar volatility and the one-standard-deviation level. Only the sign of the gate and the fixed gate are new. Nothing was tuned.

## The result expected, and what refutes it

Expected: the gate passes on about one session in six for each pair. The held sessions move against the pair by more than the cost of a session, about 5 to 6 bp, so the net return over bills is positive. With one entry and one exit a held session, the costs should come to about a sixth of the first unit's 42% of capital, about 7%.

Refuted: a mean return before costs in the held hours that is no larger than the unconditional rule's, about 0.10 bp of capital an hour held. That says the fall overnight doesn't predict a larger fall in Sydney hours. A larger return before costs that the costs still remove refutes the rule as a trade, not the condition.
