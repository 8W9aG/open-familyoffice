# Short the Australian and New Zealand dollars in the week's first Sydney session

## In brief

- **Claim:** AUD and NZD fall by more in the week's first Sydney session than in other Sydney sessions, by enough to pay the costs.
- **Rule:** Hold AUDUSD and NZDUSD short from about noon to 17:00 Sydney time in the first session after a weekend or holiday, else bills.
- **Result:** Sharpe -2.18 and -3.6% a year, against bills' +1.8% a year, from 2003 to 2026, with a drawdown of 57.5%; rejected.

## The claim

The Australian and New Zealand dollars fall against the US dollar in the first Sydney session after the weekend by more than in an average Sydney session. The fall is large enough to pay for one entry and one exit. A rule that holds AUDUSD and NZDUSD short only in that session, once a week, and bills at other times, earns more than bills after costs.

## Why a revision, and what it addresses

This is the fourth trial in the family of `aud-nzd-sydney-hours-short`. That unit held both pairs short in every Sydney session. The pattern was there before costs, about 2.8 bp of capital a session, but the costs were about 5.9 bp a session, so the unit was rejected. Its write-up proposed a revision that trades less often.

The two revisions after it chose the sessions by the move overnight. `aud-nzd-sydney-hours-fade` held after a rise overnight, and `aud-nzd-sydney-hours-follow` held for the whole session after a fall overnight. Both earned less before costs, an hour held, than the unconditional rule: about 0.05 and 0.07 bp an hour held, against 0.10 bp. So the size of the move overnight doesn't choose the better sessions. The follow unit's write-up says that the pattern "is spread over the ordinary sessions".

This revision chooses the sessions by the calendar, not by the price. It holds one session a week, so its costs are about a fifth of the first unit's. It needs a mean fall in the held session of more than the cost of the session, about 5 to 6 bp.

## The mechanism

Breedon and Ranaldo (2013) find that a currency tends to weaken in its own trading hours. Local customers, such as importers and fund managers, buy foreign currency in their own hours, so the order flow sells the local currency. The dealers who take the other side ask for a small price concession, and the price recovers in the hours of other time zones.

The size of a concession depends on the flow and on the market's depth. The week's first Sydney session has more of the one and less of the other:

- **More flow.** Customers' orders from the weekend reach the market on Monday morning in Sydney and Wellington, the first local hours of the week.
- **Less depth.** The Sydney Monday session is the first session of the global week. London and New York dealers are not yet at their desks, and the dealers who are open have just held their positions over the weekend. Mancini, Ranaldo and Wrampelmeyer (2013, `docs/literature/fx-liquidity.md`) find that AUD/USD's liquidity is the most sensitive of their nine pairs to market-wide liquidity (a loading of 3.145, against 0.173 for EUR/USD). They also find that the price impact of order flow is larger when liquidity is low.

So the concession for the local customers' flow, and the fall in AUD and NZD, should be largest in that session. The people who lose to the rule are the local customers who buy US dollars on Monday morning and pay the concession.

## The sources

- Breedon, F. and Ranaldo, A. (2013). Intraday patterns in FX returns and order flow. *Journal of Money, Credit and Banking* 45(5), 953–965. <https://doi.org/10.1111/jmcb.12032>. As for the rest of the family, only its abstract was read, by the first unit. It doesn't state its sample end, so the spec gives only the publication year, 2013. Yahoo's hourly bars start in 2024, so the whole sample is after the source.
- Mancini, L., Ranaldo, A. and Wrampelmeyer, J. (2013). Liquidity in the foreign exchange market. *Journal of Finance* 68(5), 1805–1841, reviewed in `docs/literature/fx-liquidity.md`. It supports the depth half of the mechanism. It doesn't test the day of the week.
- The step from these two papers to the Monday session is this thesis's own. No source that was read tests the local-hours pattern by the day of the week.

## What the dependency graph says

No ticker report exists for AUDUSD or NZDUSD (`docs/tickers/`). The graph's edges into `AUDUSD=X` are monthly, such as the euro area's CPI and New Zealand's interbank rate. None is hourly, and none says anything about the hours of a session. So the thesis uses no edge of the graph, and disagrees with none.

## The exact rule

- Tickers: `AUDUSD` and `NZDUSD`, Yahoo Finance's `AUDUSD=X` and `NZDUSD=X`, hourly bars.
- Horizon: hourly.
- The session: the `gap(hours, hold)` operator, with `hours: 24` and `hold: 10`, has a value only at the first 10 bars after a break of at least 24 hours in the pair's bars. Yahoo's hourly FX bars stop on Friday at about 21:00 UTC and start on Sunday at 23:00 UTC, which is 09:00 or 10:00 on Monday in Sydney. So the break is the weekend, or a holiday such as 25 December, and the first bars after it are the week's first Sydney session. The rule uses the gap only as a timer. The gate `gap(hours, hold) > $floor`, with `floor: -1`, holds whenever the gap has a value: a log change above −1 is any fall smaller than 63%. So the sign and the size of the weekend gap don't choose the sessions. This is different from `fx-weekend-gap-reversal`, which holds against large gaps only.
- The close: `clock(Australia/Sydney) < $close`, with `close: 16`. A rule acts at a bar's start and fills at its close (`registry/README.md`, *When a rule acts*), so the last bar acted on starts at 15:00, and the position is held to 17:00 Sydney time, the same close as the rest of the family. The value of `hold` only needs to reach past 17:00 Sydney time in both summer and winter time, which 10 bars does.
- The open: the rule can't act before the week's first bar has closed. So the position fills at the close of the second bar, at 01:00 UTC: 11:00 Sydney time in winter and 12:00 in summer. It is held from then to 17:00, five or six hours.
- Score: `difference($zero, price)`, which is below 0 for each pair, so with `side: sign` each pair is held short.
- Sizing: equal shares, half the book short each pair in that session, else bills.
- Benchmark: cash (three-month bills), because the rule holds no long position.
- Costs: the tickers' quoted spreads, 2 bp for AUDUSD and 3 bp for NZDUSD (#1175), and the carry of a short pair (`fxcarry`).

All values were chosen before the test: the close is the family's, `hours: 24` is the weekend break that `fx-weekend-gap-reversal` uses, and `hold` and `floor` only have to be large enough not to bind.

## The result expected, and what refutes it

Expected: about 145 held sessions over Yahoo's sample. Costs of about one round trip of the full book a week, about 5 bp a session, so about 7% of capital over the sample, near the follow unit's 7.0%. A mean fall in the held hours of more than about 1 bp an hour, about ten times the unconditional rule's 0.10 bp of capital an hour held, so that the five or six hours pay for the session's costs.

Refuted: a return before costs in the held hours that is no larger, an hour held, than the unconditional rule's, about 0.10 bp of capital an hour held. That says the first session of the week has no larger local-hours pattern than the other sessions. A larger return before costs that the costs still remove refutes the rule as a trade, not the Monday effect.

## The result

The test: `scripts/backtest.py aud-nzd-sydney-monday-short`, on Yahoo's hourly `AUDUSD=X` and `NZDUSD=X` bars from 2024-02-16 to 2026-12-16 (17,572 periods). Idle cash earned the three-month bill rate, a short pair paid its carry, and costs came from the quoted spreads of 2 bp and 3 bp.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.000 against the level 0.95, over 4 trials in the family. StepM doesn't reject a zero alpha, and the mean excess over cash is −0.000005 a period. The exposure-matched null puts the rule at its 0.4th percentile (p = 0.996).

| Metric | Strategy, net | Bills |
| --- | --- | --- |
| Total | +3.7% | +12.9% |
| A year | +1.3% | +4.4% |
| Volatility | 1.7% | 0.2% |
| Sharpe ratio | −1.79 | n/a |
| Max drawdown | −2.8% | 0.0% |

**The timer did what it was for.** Mean gross exposure was 4.3%: 756 hours of the full book held, about 145 sessions of five or six hours. Turnover was 1.7% an hour, about 150 round trips of the full book, one a held session. Costs came to 7.4% of capital, as the thesis expected, against 42.8% for the first unit on the same data.

**The thesis didn't hold.** The sum of the excess over bills before costs, which is the net excess plus the costs, was −1.08% of capital over the 756 hours held: about −0.14 bp an hour held. The rules of the family, each on its record after this rerun and by the same sum, earned before costs:

| Unit | Hours held | Costs | Before costs, a held hour |
| --- | --- | --- | --- |
| `aud-nzd-sydney-hours-short` | 5,761 | 42.8% | +0.12 bp |
| `aud-nzd-sydney-hours-fade` | 1,008 | 13.2% | +0.06 bp |
| `aud-nzd-sydney-hours-follow` | 1,018 | 7.1% | +0.07 bp |
| `aud-nzd-sydney-monday-short` | 756 | 7.4% | −0.14 bp |

The thesis expected more than about 1 bp an hour held, and said that a return no larger than the unconditional rule's refutes it. The week's first Sydney session earned less than the average session, and below zero: AUD and NZD rose a little against the dollar in those hours over this sample. So neither more flow nor less depth on Monday morning made the local-hours concession larger, or the concession is too small to see against the moves of about 145 sessions. The rule held its costs to a seventh of the first unit's, as it was meant to, and still had no edge to pay them from.

**After the source.** The spec gives only the publication year, 2013, so all 17,572 periods are after the source. The mean excess over cash after the date is not above 0, so the edge didn't hold after the source.

**The family.** The rerun of the family with `--family` makes each of its four records count 4 trials. No earlier member's verdict changed: all four are rejected.

**What the family says.** `aud-nzd-sydney-hours-follow` already said that a further trial on Yahoo's bars would add little evidence. This draw was a revise draw, so it was run, and it chose the sessions by the calendar in place of the price. Four trials on 2.8 years of hourly bars found a Sydney-hours fall of about 0.1 bp an hour before costs in all sessions, and no subset of sessions, by the overnight move or by the day of the week, where it is large enough to pay for a session's 5 to 6 bp of costs. The next useful step is still the longer data in `wanted`.

## What it did without

- **A long sample.** Yahoo keeps hourly FX bars from 2024 only, so the rule held about 145 sessions, and no crisis or other week with a thin Monday market. Dukascopy's free tick data would give hourly bars from 2003 (`wanted`).
- **The start of the Monday session.** Yahoo's week starts at 23:00 UTC on Sunday, which is 09:00 or 10:00 in Sydney, and the rule can't fill before the second bar's close. So it misses the first two or three hours of Sydney's Monday, when the weekend's orders may meet the market. Wellington's Monday starts two hours earlier still, before any of Yahoo's bars.
- **A weekday operator.** The grammar has no operator for the day of the week, so the rule finds Monday through `gap`'s weekend break. A holiday break of 24 hours or more, such as 25 December, also starts a held session.
- **A source on the day of the week.** No source that was read tests the local-hours pattern by the day of the week. Only Breedon and Ranaldo's abstract was read, as for the rest of the family.
- **Tax.** The UK tax rules here don't cover short positions, so the result is before tax.

## Literature issues opened

None. Issue #1176 already covers Breedon and Ranaldo (2013), and `docs/literature/fx-liquidity.md` covers Mancini, Ranaldo and Wrampelmeyer (2013).

## Rerun on Dukascopy's history from 2003 (2026-12-18, #3287)

The pairs now read Dukascopy's hourly mid bars (`dukascopy`), not Yahoo's. The test spans 2003-08-03 to 2026-12-18, 145,979 hourly periods. Yahoo's history started on 2024-02-16.

| | Yahoo, from 2024 | Dukascopy, from 2003 |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +1.3% | -2.8% |
| Sharpe ratio, net | -1.78 | -7.23 |
| Maximum drawdown | -2.8% | -48.5% |
| Costs, of capital | 7.4% | 73.4% |
| Deflated Sharpe ratio | 0.00 | 0.00 |

The longer test agrees with the short one: the rule does not beat bills after costs over 23 years.

The `wanted` entry for Dukascopy's hourly bars is met, so the YAML no longer lists it.

## Rerun at the quoted spread (2026-12-20, #3296)

A fill on these pairs now pays the bar's own quoted spread, or the registry's minimum when that is wider (`open_familyoffice/costs/quotes.py`). Before, a fill before 2024 paid an estimate from the bars' ranges, which is mostly volatility. Both runs use the same bars, 2003-08-03 to 2026-12-18, 145,979 hourly periods.

| | Estimated spread before 2024 | Quoted spread |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -2.8% | -2.4% |
| Sharpe ratio, net | -7.23 | -6.77 |
| Maximum drawdown | -48.5% | -42.9% |
| Costs, of capital | 73.4% | 69.3% |
| Deflated Sharpe ratio | 0.00 | 0.00 |

The costs are lower at the quoted spread, but the verdict does not change. So the high estimate was not the cause of the rejection.

## Rerun with uncapped fills (2026-12-23, #3910)

The harness cut each fill on a Dukascopy bar to 10% of the bank's own volume, read as units of the currency. So a position was built in slices over many hours, and each slice paid the minimum commission. A bank's own volume isn't the market's, so it no longer caps a fill (`open_familyoffice/costs/quotes.py`). Both runs use the same bars and the same rule.

| | Capped fills | Uncapped fills |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -2.4% | -3.6% |
| Sharpe ratio, net | -6.77 | -2.18 |
| Maximum drawdown | -42.9% | -57.5% |
| Costs, of capital | 69.3% | 72.6% |
| Mean gross exposure | 1.0% | 6.0% |
| Deflated Sharpe ratio | 0.00 | 0.00 |

The verdict does not change.

## Rerun with a spread in every month (2026-12-27, #1358)

The quoted spreads of the currency pairs now hold from 2010-09-01, not from 2024 (`registry/README.md`, `spread`). A fill still pays its bar's own quote. Only a fill at an hour when a pair has no bar pays the month's spread, and before 2024 that was an estimate. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -3.55% | -3.55% |
| Sharpe ratio, net | -2.178 | -2.177 |
| Maximum drawdown | -57.5% | -57.5% |
| Costs, of capital | 72.6% | 72.6% |
| Deflated Sharpe ratio | 0.000 | 0.000 |

The verdict does not change.
