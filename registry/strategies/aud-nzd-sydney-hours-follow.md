# Short the Australian and New Zealand dollars for the Sydney session, after a fall overnight

## In brief

- **Claim:** AUD and NZD fall by more in Sydney hours after they fell overnight, by enough to pay the costs.
- **Rule:** Hold AUDUSD or NZDUSD short from 09:00 to 17:00 Sydney time when its fall since the last Sydney close is above one standard deviation at the open, else bills.
- **Result:** Sharpe -0.77 and -0.7% a year, against bills' +1.8% a year, from 2003 to 2026, with a drawdown of 32.5%; rejected.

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

## The result

The test: `scripts/backtest.py aud-nzd-sydney-hours-follow`, on Yahoo's hourly `AUDUSD=X` and `NZDUSD=X` bars from 2024-03-15 to 2026-12-03 (16,877 periods). Idle cash earned the three-month bill rate, a short pair paid its carry, and costs came from the quoted spreads of 2 bp and 3 bp.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.002 against the level 0.95, over 3 trials in the family. StepM doesn't reject a zero alpha, and the mean excess over cash is −0.000004 a period.

| Metric | Strategy, net | Bills |
| --- | --- | --- |
| Total | +5.4% | +12.3% |
| A year | +2.0% | +4.4% |
| Volatility | 2.1% | 0.2% |
| Sharpe ratio | −1.13 | n/a |
| Max drawdown | −3.0% | 0.0% |

**The fixed gate did what it was for.** Mean gross exposure was 5.9%, about 1,000 hours of the full book held, or about 125 sessions. Turnover was 1.5% an hour, about 131 round trips of the full book: about one a held session, against about 360 for `aud-nzd-sydney-hours-fade` over the same hours held. Costs came to 7.0% of capital, as the thesis expected, against 13.1% for the fade and 42.2% for the first unit.

**The thesis didn't hold.** The sum of the excess over bills before costs, which is the net excess plus the costs, was +0.70% of capital over the 1,002 hours held: about 0.07 bp an hour held. The first unit, `aud-nzd-sydney-hours-short`, earned about 0.10 bp an hour held on the same data, and the fade about 0.05 bp. The thesis said that a return before costs in the held hours no larger than the unconditional rule's refutes it. So a fall overnight didn't predict a larger fall in Sydney hours. Both conditions, after a rise and after a fall, earned less than the average session. In these data, the size of the overnight move doesn't predict the sign of the Sydney move in either direction. The Sydney-hours pattern, where it is, is spread over the ordinary sessions. The harness's trading-speed check reports that costs take 57% of the Sharpe ratio before costs, against 108% for the fade.

**After the source.** The spec gives only the publication year, 2013, so all 16,877 periods are after the source. The mean excess over cash after the date is not above 0, so the edge didn't hold after the source.

**The family.** The rerun of the family with `--family` makes each of its three records count 3 trials. No earlier member's verdict changed: all three are rejected.

**What the family says.** Three trials on 2.8 years of hourly bars found a Sydney-hours fall of about 0.1 bp an hour before costs, and no condition on the overnight move that makes it larger. The fixed cost of a session, about 5 to 6 bp, is larger than the pattern. A further trial on Yahoo's bars would add a trial to the family and little evidence. The next useful step is the longer data in `wanted`, not another rule.

## What it did without

- **A long sample.** Yahoo keeps hourly FX bars from 2024 only, so the rule held about 125 sessions, and no crisis. The mechanism says the effect is largest on days of large news, which a calm sample has few of. Dukascopy's free tick data would give hourly bars from 2003 (`wanted`).
- **An operator for the session's open.** The grammar has no operator that reads a value once at the open and keeps it, so the gate is eight clauses of `clock` and `lag`. That works while each session has its eight hourly bars. A missing bar in a session moves the `lag` by one bar for the rest of the session.
- **The FX source.** Elaut, Frömmel and Lampaert (2018) test intraday momentum in FX, but the publisher refused the fetch. The step from Gao, Han, Li and Zhou's SPY to AUD and NZD is this thesis's own.
- **The paper's own text.** Only Breedon and Ranaldo's abstract was read, as for the rest of the family.
- **Tax.** The UK tax rules here don't cover short positions, so the result is before tax.

## Literature issues opened

- Elaut, Frömmel and Lampaert (2018), intraday momentum in FX markets: issue #1832.

Issue #1176 already covers Breedon and Ranaldo (2013), and `docs/literature/market-intraday-momentum.md` covers Gao, Han, Li and Zhou (2018).

## Rerun on Dukascopy's history from 2003 (2026-12-18, #3287)

The pairs now read Dukascopy's hourly mid bars (`dukascopy`), not Yahoo's. The test spans 2003-09-01 to 2026-12-18, 145,491 hourly periods. Yahoo's history started on 2024-03-15.

| | Yahoo, from 2024 | Dukascopy, from 2003 |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +1.8% | -1.2% |
| Sharpe ratio, net | -1.18 | -2.80 |
| Maximum drawdown | -3.0% | -31.8% |
| Costs, of capital | 7.2% | 61.7% |
| Deflated Sharpe ratio | 0.00 | 0.00 |

The longer test agrees with the short one: the rule does not beat bills after costs over 23 years.

The `wanted` entry for Dukascopy's hourly bars is met, so the YAML no longer lists it.

## Rerun at the quoted spread (2026-12-20, #3296)

A fill on these pairs now pays the bar's own quoted spread, or the registry's minimum when that is wider (`open_familyoffice/costs/quotes.py`). Before, a fill before 2024 paid an estimate from the bars' ranges, which is mostly volatility. Both runs use the same bars, 2003-09-01 to 2026-12-18, 145,491 hourly periods.

| | Estimated spread before 2024 | Quoted spread |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -1.2% | -0.9% |
| Sharpe ratio, net | -2.80 | -2.54 |
| Maximum drawdown | -31.8% | -29.4% |
| Costs, of capital | 61.7% | 57.9% |
| Deflated Sharpe ratio | 0.00 | 0.00 |

The costs are lower at the quoted spread, but the verdict does not change. So the high estimate was not the cause of the rejection.

## Rerun with uncapped fills (2026-12-23, #3910)

The harness cut each fill on a Dukascopy bar to 10% of the bank's own volume, read as units of the currency. So a position was built in slices over many hours, and each slice paid the minimum commission. A bank's own volume isn't the market's, so it no longer caps a fill (`open_familyoffice/costs/quotes.py`). Both runs use the same bars and the same rule.

| | Capped fills | Uncapped fills |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -0.9% | -0.7% |
| Sharpe ratio, net | -2.54 | -0.77 |
| Maximum drawdown | -29.4% | -32.5% |
| Costs, of capital | 57.9% | 73.3% |
| Mean gross exposure | 1.2% | 6.6% |
| Deflated Sharpe ratio | 0.00 | 0.00 |

The verdict does not change.

## Rerun with a spread in every month (2026-12-27, #1358)

The quoted spreads of the currency pairs now hold from 2010-09-01, not from 2024 (`registry/README.md`, `spread`). A fill still pays its bar's own quote. Only a fill at an hour when a pair has no bar pays the month's spread, and before 2024 that was an estimate. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -0.68% | -0.68% |
| Sharpe ratio, net | -0.770 | -0.769 |
| Maximum drawdown | -32.5% | -32.5% |
| Costs, of capital | 73.3% | 73.3% |
| Deflated Sharpe ratio | 0.000 | 0.000 |

The verdict does not change.
