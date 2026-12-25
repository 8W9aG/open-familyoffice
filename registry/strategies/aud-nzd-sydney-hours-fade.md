# Short the Australian and New Zealand dollars in Sydney hours, after a rise overnight

## In brief

- **Claim:** AUD and NZD fall by more in Sydney hours after they rose overnight, by enough to pay the costs.
- **Rule:** Each hour in Sydney's business day, hold AUDUSD or NZDUSD short while its 16-hour rise is above one standard deviation, else bills.
- **Result:** Sharpe -2.77 and -5.6% a year, against bills' +1.8% a year, from 2003 to 2026, with a drawdown of 73.8%; rejected.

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

## The result

The test: `scripts/backtest.py aud-nzd-sydney-hours-fade`, on Yahoo's hourly `AUDUSD=X` and `NZDUSD=X` bars from 2024-03-15 to 2026-12-03 (16,839 periods; the 480-bar volatility window starts it a month later than the unit it revises). Idle cash earned the three-month bill rate, a short pair paid its carry, and costs came from the quoted spreads of 2 bp and 3 bp.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.000 against the level 0.95, over 2 trials in the family. StepM doesn't reject a zero alpha, and the mean excess over cash is −0.000007 a period.

| Metric | Strategy, net | Bills |
| --- | --- | --- |
| Total | −1.1% | +12.3% |
| A year | −0.4% | +4.4% |
| Volatility | 2.3% | 0.2% |
| Sharpe ratio | −2.06 | n/a |
| Max drawdown | −6.1% | 0.0% |

Mean gross exposure was 5.9%, against 32.8% for the unit it revises: the gate held about a sixth of the hours, as the thesis expected. Turnover was 4.3% an hour, and costs came to 13.1% of capital, against 42.2%.

**The thesis didn't hold.** The costs fell to about a third, but the edge before costs fell by more. The sum of the excess over bills before costs, which is the net excess plus the costs, was +0.45% of capital over about 1,000 hours of the full book held. For `aud-nzd-sydney-hours-short`, rerun on the same data, it was +5.7% over about 5,700 hours. So the conditional rule earned about 0.05 bp an hour held before costs, and the unconditional rule about 0.10 bp. The thesis said that a return before costs in the held sessions no larger than the unconditional one refutes it. The rise overnight didn't predict a larger fall in Sydney hours: in these data, the held hours after a large rise earned less, not more. The harness's trading-speed check reports that costs take 108% of the Sharpe ratio before costs.

The turnover also shows the moving window that the thesis warned of. About 1,000 hours held with turnover of 4.3% an hour gives about 360 round trips of the full book, about 2.8 hours each, not one per held session. The gate closed and opened again in the session as the 16-hour window moved. So the costs were higher than one entry and one exit a held session.

**After the source.** The spec gives only the publication year, 2013, so all 16,839 periods are after the source. The harness's out-of-sample report gives a Sharpe ratio of −0.16 after the date, and the mean excess over cash after the date is not above 0. The edge didn't hold after the source.

**The family.** The rerun of the family with `--family` makes both records count 2 trials. `aud-nzd-sydney-hours-short` stays rejected, with a Sharpe ratio of −2.73 on the newest bars.

## What it did without

- **A long sample.** Yahoo keeps hourly FX bars from 2024 only, so the rule held about 125 sessions' worth of hours, and no crisis. Dukascopy's free tick data would give hourly bars from 2003 (`wanted`).
- **A gate fixed for the session.** The grammar has no operator that reads a value once at the session's open and keeps it to the close, so the 16-hour window moved in the session and the gate flickered. A fixed gate would trade once a session at most. It would cut the costs, but not the edge before costs, which was the larger loss here.
- **The paper's own text.** Only the abstract was read. The condition on the move overnight is this thesis's reading of the round trip, not the paper's test.
- **Tax.** The UK tax rules here don't cover short positions, so the result is before tax.

## Literature issues opened

None. Issue #1176 already covers Breedon and Ranaldo (2013), and `docs/literature/intraday-periodicity.md` and `fx-liquidity.md` cover the intraday patterns and FX costs.

## Rerun on Dukascopy's history from 2003 (2026-12-18, #3287)

The pairs now read Dukascopy's hourly mid bars (`dukascopy`), not Yahoo's. The test spans 2003-08-31 to 2026-12-18, 145,498 hourly periods. Yahoo's history started on 2024-03-15.

| | Yahoo, from 2024 | Dukascopy, from 2003 |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -0.3% | -1.8% |
| Sharpe ratio, net | -2.06 | -4.92 |
| Maximum drawdown | -6.2% | -37.3% |
| Costs, of capital | 13.2% | 64.1% |
| Deflated Sharpe ratio | 0.00 | 0.00 |

The longer test agrees with the short one: the rule does not beat bills after costs over 23 years.

The `wanted` entry for Dukascopy's hourly bars is met, so the YAML no longer lists it.

## Rerun at the quoted spread (2026-12-20, #3296)

A fill on these pairs now pays the bar's own quoted spread, or the registry's minimum when that is wider (`open_familyoffice/costs/quotes.py`). Before, a fill before 2024 paid an estimate from the bars' ranges, which is mostly volatility. Both runs use the same bars, 2003-08-31 to 2026-12-18, 145,498 hourly periods.

| | Estimated spread before 2024 | Quoted spread |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -1.8% | -1.4% |
| Sharpe ratio, net | -4.92 | -4.43 |
| Maximum drawdown | -37.3% | -32.1% |
| Costs, of capital | 64.1% | 59.5% |
| Deflated Sharpe ratio | 0.00 | 0.00 |

The costs are lower at the quoted spread, but the verdict does not change. So the high estimate was not the cause of the rejection.

## Rerun with uncapped fills (2026-12-23, #3910)

The harness cut each fill on a Dukascopy bar to 10% of the bank's own volume, read as units of the currency. So a position was built in slices over many hours, and each slice paid the minimum commission. A bank's own volume isn't the market's, so it no longer caps a fill (`open_familyoffice/costs/quotes.py`). Both runs use the same bars and the same rule.

| | Capped fills | Uncapped fills |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -1.4% | -5.6% |
| Sharpe ratio, net | -4.43 | -2.77 |
| Maximum drawdown | -32.1% | -73.8% |
| Costs, of capital | 59.5% | 103.0% |
| Mean gross exposure | 0.9% | 6.3% |
| Deflated Sharpe ratio | 0.00 | 0.00 |

The verdict does not change.
