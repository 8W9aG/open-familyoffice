# Long the euro in US hours, only after a large fall in the European morning

Draw `draw-0101083504`. This unit revises [`eurusd-us-hours`](eurusd-us-hours.md), and it is the third trial of that family. This thesis was written before any test of this unit.

## In brief

- **Claim:** The euro rises by more in US hours after a large fall in the European morning, by enough to pay the costs.
- **Rule:** After a fall of more than one standard deviation from 07:00 to 11:00 London time, hold EURUSD long from 12:00 to 20:00, else bills.
- **Result:** Sharpe -0.17 and +1.3% a year, against bills' +1.8% a year, from 2003 to 2026, with a drawdown of 12.3%; rejected.

## What failed in `eurusd-us-hours`

`eurusd-us-hours` held EURUSD long in US hours on every weekday. On Dukascopy's hourly bars from 2003 it lost 2.8% a year, with a Sharpe ratio of −0.67. `eurusd-us-hours-timed` moved the window by one hour and lost 4.7% a year.

The record of the first unit shows why:

- It made about 12,300 fills, and its costs were 175% of the starting capital. That is about 1.5 bp a fill, or 3 bp a session.
- In the hours that it held the euro, it lost about 1.7 bp a session after costs. So a session earned about 1.3 bp before costs, which is less than half of what it paid.

So the move has the sign of the thesis, but it is too small to trade each day. No choice of hours can fix that. The rule must trade fewer sessions, and each one must earn more than 3 bp.

## The claim

The euro rises in US hours by more on days when it fell by a large amount in the European morning. On those days the rise is more than the cost of a round trip, so the rule earns more than bills after costs.

## The mechanism

Breedon and Ranaldo (2013) find that a currency weakens in its own trading hours, and that order flow shows the same pattern. In the European morning, local customers sell euros to buy dollars, and dealers take the euros at a lower price. In US hours the customers' flow turns round, and the price recovers.

If that is the cause, the size of the morning's fall measures how many euros the dealers took. A large fall leaves them with more to sell on to US buyers, so the price has more to recover. Days with no fall, or with a rise, carry no such stock of euros.

The people who lose to the rule are the European customers who sell euros in a one-sided morning and pay for a quick trade.

**What speaks against it:**

- News also moves the euro in the European morning, such as euro-area data and the Bank of England. A fall on news has no reason to recover. `fx-hourly-shock-reversal` found that large hourly moves in the franc and the yen continued.
- `aud-nzd-sydney-hours-fade` tried the mirror of this rule in AUDUSD and NZDUSD, and failed. The Sydney session fell by less after a large rise overnight. Its gate also moved with each hour and traded about three times a session. This rule reads its gate once.

## The sources

- Breedon, F. and Ranaldo, A. (2013). Intraday patterns in FX returns and order flow. *Journal of Money, Credit and Banking* 45(5), 953–965. <https://doi.org/10.1111/jmcb.12032>. The main source, as for the family. Only its indexed summaries were read. They don't state the sample's end, so the spec gives only the publication year, 2013.
- The records and write-ups of the family, and of the two units named above. They were read on bars that this test also uses, so the revision carries hindsight. It counts as the family's third trial.

The condition on the morning's fall is this thesis's own. The paper's summaries don't state it. This is an unattended run, so no new source was read.

## What the dependency graph says

[`docs/tickers/EURUSD.md`](../../docs/tickers/EURUSD.md), section 4, says that the latest build has no usable edge into `EURUSD`. The thesis uses no edge, and disagrees with none.

## The exact rule

- **Ticker:** `EURUSD`, Dukascopy's hourly mid bars from 2003. Horizon: hourly.
- **The reading, once a day:** on the bar that starts at 11:00 London time, the rule reads the bars closed by then. It takes the return over the last 4 of them, from 07:00 to 11:00 London time, which is 08:00 to 12:00 in Frankfurt.
- **The gate:** that return, over the standard deviation of the hourly changes of the last 480 bars (about four weeks), is below −2. A 4-hour move of a random walk has a standard deviation of √4 = 2 hourly ones. So the gate asks for a fall of more than one standard deviation.
- **The hold:** the order fills at 12:00 London time, and the position closes at 20:00. These are the hours that `eurusd-us-hours` names. The gate isn't read again in the session.
- **Sizing:** the whole book long EURUSD, else three-month bills. A buffer of 10% stops small resets inside the session.
- **Benchmark:** cash (three-month bills). The earlier members used EURUSD bought and held. This rule holds the euro in few hours, so bills are the fair comparison, and EURUSD's Sharpe ratio of −0.12 is an easier one to beat.
- **Costs:** each bar's quoted spread, or 1 bp when that is wider, the broker's fee, price impact and the pair's carry.

The values come from the session's hours and the random-walk scale. None was tuned, and no other value was tried.

## The result expected, and what refutes it

Expected: a position on about one weekday in five, 40 to 60 a year, and a mean exposure of about 7%. At about 3 bp each, costs are about 1.5% of capital a year. I expect 3 to 6 bp a session before costs, so a net return of 0 to 1.5% a year above bills. The standard deviation of a US session is about 45 bp, so about 1,100 sessions give a standard error of about 1.4 bp. Even if the thesis holds, the deflated Sharpe ratio will most likely stay under 0.95, and the verdict will most likely be `rejected`.

Refuted: a mean return before costs in the held sessions at or below the 1.3 bp of the unconditional rule. That says that the morning's fall predicts nothing. If the mean is above 1.3 bp and below the cost of a round trip, the condition may hold, but the rule fails as a trade.

## The result

The test: `scripts/backtest.py eurusd-us-hours-after-europe-fall`, on Dukascopy's hourly bars from 2003-06-02 to 2026-12-31 (147,259 periods). The figures are net of costs and before UK tax.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.005 against the level 0.95, over the family's 3 trials. StepM doesn't reject a zero alpha. The monthly Sharpe ratio is 0.08 below that of bills (one-sided p = 0.77).

| Metric | Strategy, net | Bills |
| --- | --- | --- |
| Total | +35.3% | +52.6% |
| A year | +1.3% | +1.8% |
| Volatility | 2.7% | 0.1% |
| Sharpe ratio | −0.17 | n/a |
| Max drawdown | −12.3% | 0.0% |

**The thesis is refuted.** A separate calculation, not the harness, measured each session's move from 12:00 to 20:00 London time on the same mid prices, with no costs and no carry. It was made after the thesis was committed, and it changed nothing in the rule.

| The European morning | Sessions | Mean move in US hours | t-statistic | Sessions up |
| --- | --- | --- | --- | --- |
| A fall of more than one standard deviation (the rule) | 1,069 | +0.7 bp | +0.61 | 49% |
| A smaller fall | 1,987 | +0.1 bp | +0.13 | 49% |
| A smaller rise, or no change | 2,046 | +1.7 bp | +1.82 | 52% |
| A rise of more than one standard deviation | 1,030 | +0.5 bp | +0.38 | 51% |
| All | 6,132 | +0.8 bp | +1.55 | 50% |

After a large fall the euro gained 0.7 bp, no more than in all sessions. The thesis named 1.3 bp as the line, and the result is below it. The moves also don't rise with the size of the fall, as the dealers' stock of euros would need. The standard error is about 1.2 bp, so the test can't show that the move is 0. But a mean of 3 bp, the cost that the thesis named, is almost two standard errors away.

**The costs did what the revision meant.** They came to 23.0% of the starting capital over 23 years, against 175% for `eurusd-us-hours`. That is about 2 bp a session, under the 3 bp that the thesis expected. Each held session still lost about 1.0 bp against bills (t = −0.85). The rule did better than only 11.5% of random entries with the same exposure.

**The gate did what it was meant to.** It held 1,069 sessions, about 45 a year, and each position lasted 8 hours. The mean gross exposure was 5.8%. So this trial doesn't have the repeated trades of `aud-nzd-sydney-hours-fade`.

**After the source.** Up to the end of 2013, the mean excess over bills was just above 0. From 2014 it was below 0, so the edge didn't hold after the source. The same split shows in the session moves before costs:

| Sessions | To 2013 | From 2014 |
| --- | --- | --- |
| After a large fall | +2.4 bp (t +1.20) | −0.6 bp (t −0.38) |
| All | +2.0 bp (t +2.19) | −0.1 bp (t −0.18) |

The euro's rise in US hours was there before the paper came out, at 2 bp a session, and it isn't there after. So the later revisions of this family have nothing left to select from. A further trial would need a different reason for the euro to move in these hours, not another gate on the same one.

**The family.** The two earlier members were rerun, so each record counts 3 trials. Neither verdict changed: both are `rejected`.

## What it did without

- **Order flow.** The rule reads the size of the morning's fall as a proxy for the euros that dealers took. News moves the same price, and the rule can't tell the two apart. It is recorded under `wanted`.
- **The paper's own text.** Only its indexed summaries were read, as for the rest of the family.

## Literature issues opened

None. Issue #1176 already covers Breedon and Ranaldo (2013).
