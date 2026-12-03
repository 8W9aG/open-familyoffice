# Short the Australian and New Zealand dollars in Sydney hours, after a rise overnight

## The claim

The Australian and New Zealand dollars fall against the US dollar in Sydney trading hours by more after they rose in the hours before. A rule that holds a pair short in Sydney hours only after the pair rose by at least one standard deviation of a 16-hour move since the last Sydney close earns more each session than its costs, which the rule it revises did not.

## Why a revision

`aud-nzd-sydney-hours-short` held AUDUSD and NZDUSD short from 09:00 to 17:00 Sydney time on every weekday. Its return before costs was about +20% of capital over 2.8 years, about 2.8 bp a session, so the pattern of Breedon and Ranaldo (2013) was there. But each session paid an entry and an exit at 2 to 3 bp each, and the carry that a short pays: about 5.9 bp a session. Costs came to 42% of capital, and the unit was rejected with a Sharpe ratio of −2.75.

The cost of a session is fixed, so a session must earn more to pay for it. Its write-up proposed this: trade fewer sessions, the ones whose expected move is largest. This revision trades only the sessions after a large rise of the pair outside Sydney hours.

## The mechanism

Breedon and Ranaldo (2013) find "a significant tendency for currencies to depreciate during local trading hours". The pattern is a round trip. In local hours, local customers buy foreign currency, and dealers who take the other side of that flow sell the local currency at a concession. In foreign hours, the price recovers. So the local currency rises in foreign hours and falls in local hours.

When AUD or NZD rose by much in London and New York hours, dealers and foreign holders carry more of it into the Sydney morning. Local customers then meet a price that is higher than usual, and their US-dollar buying meets dealers who want to lay off that stock. So the fall in Sydney hours should be larger after a large rise overnight. This is also the inventory reversal that dealer models of order flow predict: a price that a large flow moved returns part of the move when that flow stops. The people who lose to the rule are the local customers who buy US dollars in their own hours, and the overnight buyers who push the price past what the local flow pays for.

This is a conditional form of the same claim, not a new one. If the local-hours pattern is the round trip that Breedon and Ranaldo describe, then the sessions after a large foreign-hours rise should carry more of it.

## The sources

- Breedon, F. and Ranaldo, A. (2013). Intraday patterns in FX returns and order flow. *Journal of Money, Credit and Banking* 45(5), 953–965, August 2013. <https://doi.org/10.1111/jmcb.12032>. As for `aud-nzd-sydney-hours-short`, only the abstract was read, and it doesn't state its sample end. So the spec gives only the publication year, 2013, and the whole sample is after the source.
- `aud-nzd-sydney-hours-short.md`, the unit this revises, and its costs.

The condition on the move overnight is this thesis's choice, from the round-trip reading of the paper. The paper's abstract doesn't state it.

## The exact rule

- Tickers: `AUDUSD` and `NZDUSD`, Yahoo Finance's hourly bars.
- Horizon: hourly. Family: `aud-nzd-sydney-hours-short`.
- Session gate, as in the unit it revises: `clock(Australia/Sydney) >= $open and clock(Australia/Sydney) < $close`, with `open: 8` and `close: 16`, so a position is held from 09:00 to 17:00 Sydney time at most.
- Move gate: `ratio(return(price, $overnight), volatility(price, $vol_window)) > $sigmas`, for each pair on its own.
  - `overnight: 16`: on the first bar of the session, the 16 bars that the rule reads are the hours from the last Sydney close to the next Sydney open.
  - `vol_window: 480`: the standard deviation of hourly changes over the last 480 bars, about four weeks of 24-hour weekdays.
  - `sigmas: 4`: under a random walk, a 16-hour move has a standard deviation of √16 = 4 hourly ones. So the gate holds when the overnight rise is above one standard deviation, on about one session in six.
  - These values come from the session hours and the random-walk scale. They were chosen before the test, not tuned.
- In the session, the 16-bar window moves forward each hour. When the pair falls in Sydney hours, the rise over the window gets smaller, and the gate can close before 17:00. So the rule can exit when the trade has paid. It can also enter late, if a rise overnight grows larger in the first Sydney hours.
- Score: `difference($zero, price)`, below 0, so with `side: sign` a pair that passes both gates is held short.
- Sizing: equal shares among the pairs held: the whole book short one pair when only one passes, half each when both pass.
- Benchmark: cash (three-month bills).
- Costs and carry: as in the unit it revises, 2 bp for AUDUSD and 3 bp for NZDUSD a fill, and a short pair pays its carry.

## The result expected, and what refutes it

Expected: a mean move in the held sessions of more than about 5 to 6 bp against the pair, the cost of a session, so a positive net return over bills. With the book in the market on about one session in six, the costs should come to about a sixth of the old unit's 42% of capital.

Refuted: a mean return before costs in the held sessions that is no larger than the unconditional 2.8 bp a session of `aud-nzd-sydney-hours-short`. That says the rise overnight doesn't predict a larger fall in Sydney hours. A larger return before costs that the costs still remove refutes the rule as a trade, not the condition.
