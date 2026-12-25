# Short the Australian dollar from the Sydney open to the London open

## In brief

- **Claim:** The Australian dollar falls against the US dollar from the Sydney open to the London open, by enough to pay the costs.
- **Rule:** Each weekday, hold AUDUSD short from 09:00 Sydney time to 08:00 London time, else bills.
- **Result:** Sharpe -0.83 and -100.0% a year, against bills' +1.8% a year, from 2003 to 2026, with a drawdown of 100%; rejected.

## What failed in `aud-nzd-sydney-hours-short`

`aud-nzd-sydney-hours-short` held AUDUSD and NZDUSD short from 09:00 to 17:00 Sydney time. Before costs it earned about +20% of capital over 2.8 years, so the two currencies did fall in Sydney hours, as Breedon and Ranaldo (2013) predict. The costs took about 42% of capital, about 5.9 bp a session against about 2.8 bp of pattern. The rule was rejected because each session's move was too small to pay one entry and one exit.

Its three revisions held fewer sessions, to pay fewer fills: `aud-nzd-sydney-hours-fade` after a rise overnight, `aud-nzd-sydney-hours-follow` after a fall overnight, and `aud-nzd-sydney-monday-short` only on the week's first session. Each one cut the costs, but each one's sessions earned less before costs than the average session. So choosing sessions removed the pattern with the costs. All three were rejected.

This revision keeps every session, and changes two things that the costs depend on, with no look at the hourly returns:

- **One pair, the cheaper one.** NZDUSD's quoted spread is 3 bp, and AUDUSD's is 2 bp. Wellington is two hours ahead of Sydney, so the Sydney hours were not NZD's own day. The revision holds only AUDUSD, the currency whose local day the hours are.
- **A longer hold for the same two fills.** The first unit closed at 17:00 Sydney time, but the Australian dollar's local customers do not leave the market then. Until Europe opens, the market's flow is Australasian and Asian, and the Australian dollar is the region's most traded currency after the yen. The revision holds the short from 09:00 Sydney time to 08:00 London time, the London open, when the European dealers take the other side. The entry and the exit cost the same, and the hold covers more of the local hours.

## The claim

The Australian dollar falls against the US dollar from the Sydney open to the London open. A rule that holds AUDUSD short from 09:00 Sydney time to 08:00 London time each weekday, and bills at other times, earns more than bills after costs.

## The mechanism

Breedon and Ranaldo (2013) find that a currency tends to weaken in its own trading hours. In the local hours, local importers, fund managers and other customers buy foreign currency, so the order flow sells the local currency. Dealers who take the other side ask for a small price concession, and the price recovers when the trading day moves to other time zones. The people who lose to the rule are the local customers who buy US dollars in their own hours and pay the concession.

The concession ends when the other side of the flow arrives. For the Australian dollar, that is the London open: until then, the market has few dealers outside Australasia and Asia to take the other side. A hold to the London open collects the concession over all of the local hours, for one entry and one exit.

## The sources

- Breedon, F. and Ranaldo, A. (2013). Intraday patterns in FX returns and order flow. *Journal of Money, Credit and Banking* 45(5), 953–965, August 2013. <https://doi.org/10.1111/jmcb.12032>. The family's earlier units read only its abstract. It names no currency and no session, and it doesn't state its sample end. So the spec gives only the publication year, 2013, and the harness splits the backtest there. Yahoo's hourly bars start in 2024, so the whole sample is after the source.
- `docs/literature/fx-liquidity.md` (Mancini, Ranaldo and Wrampelmeyer, 2013): AUD/USD costs over four times EUR/USD, so the pair's cost matters as much as its move.
- `aud-nzd-sydney-hours-short.md` and its three revisions, the earlier trials of this family.

This is an unattended run, so no new source was read.

## What the dependency graph says

No ticker report exists for AUDUSD (`docs/tickers/`). The graph's edges into `AUDUSD=X` are monthly, and none says anything about the hours of a session. So the thesis uses no edge of the graph, and disagrees with none.

## The exact rule

- Ticker: `AUDUSD`, Yahoo Finance's `AUDUSD=X`, hourly bars.
- Horizon: hourly.
- Gate: `clock(Australia/Sydney) >= $open and (clock(Europe/London) >= $evening or clock(Europe/London) < $london)`, with `open: 8`, `evening: 20` and `london: 7`. A rule acts at a bar's start and fills at its close (`registry/README.md`, *When a rule acts*). So acting on the bars from 08:00 Sydney time to the 06:00 London bar holds the position from 09:00 Sydney time to 08:00 London time. At 08:00 Sydney time, London's clock is from 21:00 to 23:00 of the day before, so `evening: 20` only lets the gate open at the Sydney hour, and `clock(Australia/Sydney) >= $open` keeps it closed before then. The hold lasts from 8 to 10 hours, with the two cities' summer times. The hours are the two markets' opens, chosen before the test and not tuned.
- Score: `difference($zero, price)`, which is below 0, so with `side: sign` the pair is held short.
- Sizing: the whole book short AUDUSD in those hours, else bills.
- Benchmark: cash (three-month bills), because the rule holds no long position.
- Costs: AUDUSD's quoted spread, 2 bp (tastyfx, #1175), and IBKR's fee. Carry: a short pair pays the base rate less the quote rate (`fxcarry`).
- Family: `aud-nzd-sydney-hours-short`. This is its fifth trial.

## The result expected, and what refutes it

Expected: a return before costs of more than about 2.5 bp of capital a session, above the first unit's 2.8 bp a session for half the capital in each of two pairs. The costs should come to about 2.4 bp a session, one fill at each end at half the 2 bp spread plus the fee, so the net return a session should be above 0.

Refuted: a return before costs that is not above the costs. A return before costs that is below the first unit's per unit of capital says that the longer hours add nothing, or that AUD alone carries less of the pattern than the pair. A net mean excess that is not above 0 refutes the rule as a trade.

## The result

The test: `scripts/backtest.py aud-sydney-to-london-short`, on Yahoo's hourly `AUDUSD=X` bars from 2024-02-16 to 2026-12-17 (17,589 periods). Idle cash earned the three-month bill rate, the short paid its carry (#1081), and costs came from the quoted spread of 2 bp and IBKR's fee (#1175, #1189).

**Verdict label: rejected.** The deflated Sharpe ratio is 0.000 against the level 0.95, over the family's 5 trials. StepM doesn't reject a zero alpha, and the mean excess over cash is −0.000014 a period.

| Metric | Strategy, net | Bills |
| --- | --- | --- |
| Total | −11.5% | +13.0% |
| A year | −4.2% | +4.4% |
| Volatility | 5.2% | n/a |
| Sharpe ratio | −1.61 | n/a |
| Max drawdown | −16.1% | 0.0% |

Mean gross exposure was 36.4%, about 8.7 hours of each 24. Turnover was 8.5% an hour, and costs came to 28.5% of capital.

**The thesis did not hold.** The return before costs, the net total plus the costs, is about +17% of capital over 2.8 years, or about 2.3 bp a session over about 740 sessions. So the Australian dollar still fell in these hours, as Breedon and Ranaldo's local-hours depreciation predicts. But the costs were about 3.9 bp a session, not the 2.4 bp that the thesis expected, and the move before costs was below the first unit's 2.8 bp a session. The thesis said that this refutes it: the longer hours, or the Australian dollar alone, added nothing to the pattern. The change cut the share of the Sharpe ratio before costs that the costs take, from 241% in the first unit to 165%, but that is still far over the limit of a third.

The costs came out larger than the thesis's estimate. Turnover was about 2.0 of capital a weekday, one entry and one exit, so the harness charged about 1.9 bp a fill. The thesis expected 1.2 bp: half the 2 bp spread and IBKR's 0.2 bp fee. This run did not find which part of the cost model charges the rest. The costs count only fills, so the carry is not part of them.

**After the source.** The spec gives only the publication year, 2013, so all 17,589 periods are after the source. The harness's out-of-sample report gives a Sharpe ratio of −0.79 after the date, and the mean excess over cash after the date is not above 0. The edge didn't hold after the source.

**What the family says now.** Five trials have tested the local-hours pattern on AUD and NZD. Each one found a small fall before costs, from about 1 to 3 bp a session, and none paid its costs. Choosing fewer sessions removed the pattern, and a longer hold on the cheaper pair did not add to it. On Yahoo's 2.8 years of hourly bars, the pattern is too small to trade at a dealer's quoted spread. A further trial in this family needs a cheaper fill or a longer sample, not a new rule.

## What it did without

- **A long sample.** Yahoo keeps hourly FX bars from 2024 only, so the test has about 740 sessions and no crisis. Dukascopy's free tick data would give hourly bars from 2003 (#3287, `wanted`).
- **The paper's own text.** Only the abstract was read, in the family's first unit. It doesn't name AUD, the Sydney session or the London open. The hours are this thesis's choice.
- **The hours of the London open.** The rule closes at 08:00 London time. Europe's dealers start earlier, from about 07:00, so the last hour may be past the end of the local flow.
- **Tax.** The UK tax rules here don't cover short positions, so the result is before tax.

## Literature issues opened

None. Issue #1176 already covers Breedon and Ranaldo (2013), and `docs/literature/fx-liquidity.md` covers FX costs. This was an unattended run, so no new source was read.

## Rerun on Dukascopy's history from 2003 (2026-12-18, #3287)

The pairs now read Dukascopy's hourly mid bars (`dukascopy`), not Yahoo's. The test spans 2003-08-03 to 2026-12-18, 145,126 hourly periods. Yahoo's history started on 2024-02-16.

| | Yahoo, from 2024 | Dukascopy, from 2003 |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -4.2% | -100.0% |
| Sharpe ratio, net | -1.61 | -1.05 |
| Maximum drawdown | -16.1% | -100.0% |
| Costs, of capital | 28.5% | 96.8% |
| Deflated Sharpe ratio | 0.00 | 0.00 |

The rule loses all its capital. The bars at its worst hours are normal. The equity falls year by year, as it also fell in the 3-year Yahoo test. Over 23 years, those losses compound to zero.

The `wanted` entry for Dukascopy's hourly bars is met, so the YAML no longer lists it.

## Rerun at the quoted spread (2026-12-20, #3296)

A fill on these pairs now pays the bar's own quoted spread, or the registry's minimum when that is wider (`open_familyoffice/costs/quotes.py`). Before, a fill before 2024 paid an estimate from the bars' ranges, which is mostly volatility. Both runs use the same bars, 2003-08-03 to 2026-12-18, 145,126 hourly periods.

| | Estimated spread before 2024 | Quoted spread |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -100.0% | -100.0% |
| Sharpe ratio, net | -1.05 | -0.95 |
| Maximum drawdown | -100.0% | -100.0% |
| Costs, of capital | 96.8% | 96.1% |
| Deflated Sharpe ratio | 0.00 | 0.00 |

The rule still loses all its capital at the quoted spread. So the high estimate was not the cause of the loss.

## Rerun with uncapped fills (2026-12-23, #3910)

The harness cut each fill on a Dukascopy bar to 10% of the bank's own volume, read as units of the currency. So a position was built in slices over many hours, and each slice paid the minimum commission. A bank's own volume isn't the market's, so it no longer caps a fill (`open_familyoffice/costs/quotes.py`). Both runs use the same bars and the same rule.

| | Capped fills | Uncapped fills |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -100.0% | -100.0% |
| Sharpe ratio, net | -0.95 | -0.83 |
| Maximum drawdown | -100.0% | -100.0% |
| Costs, of capital | 96.1% | 98.1% |
| Mean gross exposure | 7.4% | 18.6% |
| Deflated Sharpe ratio | 0.00 | 0.00 |

The rule still loses all its capital. The verdict does not change.
