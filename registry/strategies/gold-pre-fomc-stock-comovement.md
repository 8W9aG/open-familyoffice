# Gold before FOMC statements, long or short by how it has moved with stocks

Draw `draw-1231172206`: a revise draw for `metals-pre-fomc-gold` (hourly, futures). It is the twelfth trial in the family `metals-macro-announcement`, and the earlier units stay published unchanged. This thesis was written before any test.

## In brief

- **Claim:** Before FOMC statements, gold earns the stock market's drift with the sign of its recent co-movement with stocks.
- **Rule:** In the day before each scheduled FOMC statement, hold GLD long if it has moved with SPY over 60 sessions, short if against, else bills.
- **Result:** Sharpe -0.01 and +1.78% a year, against bills' +1.85% a year, from 2005 to 2026, with a drawdown of 7%; rejected.

## What failed in `metals-pre-fomc-gold`

It held COMEX gold futures (`GC`) from 24 hours to 2 hours before each scheduled FOMC statement. It was rejected, for two reasons:

- **Its record was short.** Yahoo keeps about 730 days of hourly futures bars, so it had about 20 statements. The family had already seen gold's gain on them when it chose the rule.
- **It was always long.** `gold-pre-fomc-gld` ran the same rule on 22 years of the SPDR Gold Shares fund (`GLD`), 176 statements. Before costs, gold made +0.058% in the hours before a statement and +0.037% in the same hours of other days. So the gain was mostly gold's own rise, not a premium for the FOMC.

The second failure points at the mechanism. The units assumed that gold bears the risk that the drift pays for. They never checked whether it did at the time. Gold sometimes moves with stocks and sometimes against them.

This revision keeps the window and the long record, and it lets the data known at each statement set the side. A rule that can be short also can't pass on gold's rise alone. The draw's market changes from futures to the fund, as in `gold-pre-fomc-gld`, because the futures have no long hourly record in this project (#1360).

## The claim

Before a scheduled FOMC statement, gold earns the stock market's drift with the sign of its own recent co-movement with stocks. Hold `GLD` long before the statement when it has lately moved with `SPY`, and short when it has lately moved against it. Then the mean excess over cash after costs and UK tax is above zero, over 2005 to 2026.

## The mechanism

Lucca and Moench (2015) find that US stocks rise in the 24 hours before scheduled FOMC statements. The usual reading is a premium for bearing a risk that the statement is about to resolve. An asset that moves with stocks bears some of that risk, and should earn some of the premium. An asset that moves against stocks insures against it, and its holders should pay the premium. Baur and Lucey (2010) find that gold is on average a hedge for stocks. So a rule that is always long mixes meetings where gold should earn the premium with meetings where it should pay it.

Two groups lose to the rule. Holders of stock-like gold who sell before the statement give up the premium. Holders of gold as insurance pay for it in the hours when it is worth most.

The case against it is strong, and it is stated here before the test:

- **The premium is small for gold.** In `pre-fomc-drift-hourly`, `SPY` made +52.8 bp a window from 2006 to March 2011, but only +11.7 bp after that. Gold's hourly beta to stocks is well below 1, so its share of the drift may be a few basis points. `gold-pre-fomc-gld` paid about 11 bp a meeting in costs.
- **The sign may not last.** The link of gold to stocks is weak, so its recent sign may say little about the next day.
- **A short in gold pays for gold's rise.** The fund rose over the sample, and a short also pays a borrow fee.

## The sources

- Lucca, D. O. and Moench, E. (2015). The pre-FOMC announcement drift. *Journal of Finance* 70(1), 329–371. Its intraday sample ends on 2011-03-31. `docs/literature/pre-fomc-drift.md` reviews it. The backtest is split at that date. The source tests stocks, not gold.
- Baur, D. G. and Lucey, B. M. (2010). Is gold a hedge or a safe haven? *The Financial Review* 45(2), 217–229. Its sample ends on 2005-11-30. `docs/literature/gold-hedge-or-safe-haven.md` reviews it, from summaries and not from the full text.
- The family's eleven runs.

**A warning on selection.** I read `gold-pre-fomc-gld`'s table before this thesis. It shows gold's mean before statements was −0.108% to March 2011 and +0.126% after. So I knew gold's unsigned returns by span. I did not compute how gold moved with stocks in either span, or look at any meeting's return beside it. The deflated Sharpe ratio counts this unit as the family's twelfth trial.

## What the dependency graph says

The GLD report (`docs/tickers/GLD.md`, `data_through: 2026-12-10`) says that the latest build has no usable edge into `GLD`. The macro calendar is not a member of the graph. The thesis uses no edge, and the spec names none.

## The exact rule

- **Hold:** `GLD` alone, on its Alpha Vantage hourly bars. `SPY` is read and not traded.
- **The side:** over the last 420 one-bar returns (60 sessions of 7 bars), take the share of bars on which `GLD` and `SPY` moved the same way, less the share on which they moved opposite ways. Long above 0, short below 0. A bar on which either is flat counts on neither side. Counting signs keeps a few large hours from setting the side.
- **When:** `before(24) and not before(2)` on the scheduled FOMC statement (`macro-calendar`, `fomc.statement`, field `scheduled`), the window of `gold-pre-fomc-gld`. The fund is held from about 15:30 ET on the day before to 13:30 ET on the day, and never at the statement.
- **Else:** three-month bills (`DTB3`).
- **Parameters:** `lead_hours: 24` and `exit_hours: 2`, unchanged from the family. `window: 420`, about a quarter, is this unit's own. It was set before any test, and no other value is tried.
- **Benchmark:** cash.

## The result expected, and what refutes it

Expected: about 174 statements, a mix of long and short windows, and a gain before costs of a few basis points a meeting. Costs near 11 bp a meeting would then turn it negative. So a rejection is the likely result. The test is still worth its trial, because the sign separates a share in the drift from gold's own rise, which no unit in the family has done.

Refuted if the mean excess over cash after costs and tax is at or below zero. The mechanism itself is refuted if the mean signed return a meeting, before costs, is at or below zero, whatever the costs did. A `t` below 2 on that mean is no reliable evidence for it. The mechanism also says that both sides should gain before costs. A gain from the long side alone would again be gold's rise.

## The result

The test: `scripts/backtest.py gold-pre-fomc-stock-comovement`, on hourly bars of `GLD` and `SPY` from Alpha Vantage, from 2005-02-15 to 2026-12-30 (38,488 periods). Idle cash earns the three-month bill rate (`DTB3`). Fills pay the issuer's 1 bp spread from 2024 and the range estimate before it. The figures are net of costs and before UK tax. The family's other eleven units were run again, each as of its own record's time, so that each record counts 12 trials. All eleven stay rejected.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.000 against the level 0.95, over 12 trials. StepM does not reject a zero alpha. The excess after costs and tax fails: the monthly Sharpe ratio over bills is 0.07 below the benchmark's, with a one-sided p of 0.72. The look-ahead oracle and the position check pass. The unit is not a pool candidate: over its 863 held hours the null p-value is 0.56.

| Metric | This unit, net (trial 12) | Cash (`DTB3`) |
| --- | --- | --- |
| Total | +47.1% | +49.2% |
| A year | +1.78% | +1.85% |
| Volatility | 2.6% | 0.2% |
| Sharpe ratio | −0.01 | |
| Max drawdown | −6.8% | 0.0% |
| Mean gross exposure | 2.2% | |
| Costs, a share of capital | 21.8% | |

**Each meeting.** The rule traded 174 statements, 109 long and 65 short. The column before costs comes from the raw closes, apart from the harness, and has no bill rate taken off. The net column is the return over bills from the record, with the exit's cost, which the record books on the next bar.

| Meetings | Count | Mean before costs | `t` | Mean over bills, net | `t` |
| --- | --- | --- | --- | --- | --- |
| All | 174 | +10.7 bp | 1.73 | −0.4 bp | −0.06 |
| Long | 109 | +14.8 bp | 1.77 | +4.4 bp | 0.52 |
| Short | 65 | +3.9 bp | 0.44 | −8.4 bp | −0.95 |
| To the source's sample end (2011-03-31) | 49 | +11.8 bp | 0.85 | −4.5 bp | −0.33 |
| After it | 125 | +10.3 bp | 1.53 | +1.2 bp | 0.18 |
| Before the futures units' span (to 2024-07-10) | 154 | +8.6 bp | 1.38 | −3.6 bp | −0.57 |
| In it (from 2024-07-11) | 20 | +26.8 bp | 1.10 | +24.1 bp | 1.00 |

On the same 174 meetings, a rule that is always long makes +5.9 bp before costs (`t = 0.96`).

**The thesis did not hold.** The mean excess over cash is below zero, by a hair, so the claim is refuted by its own test. The gain before costs, 10.7 bp a meeting, was larger than the few basis points expected. The costs of 11.1 bp a meeting took all of it.

**The mechanism is not shown either.** The mean signed return before costs is above zero, so the thesis's second test does not refute it. But its `t` of 1.73 is below the 2 that the thesis asked for, and the detail is against it:

- **The short side has no gain of its own.** It made +3.9 bp before costs. One meeting, on 18 March 2009, gave +291 bp. Without it the short side made −0.6 bp. After March 2011 the 57 shorts lost 5.1 bp each before costs. The thesis said that both sides should gain, and that a gain from the long side alone would be gold's rise.
- **The long side gained at the wrong time.** Its 41 meetings to March 2011 made +0.9 bp before costs, in the years when the drift in stocks was largest. Its 68 meetings after that made +23.1 bp (`t = 2.19`). A share in the stock drift would show the reverse. That `t` is one of several cuts, so it is not evidence.
- **Three meetings matter a great deal.** Without the best three, the mean before costs falls from 10.7 bp to 5.9 bp.

**After the source.** Lucca and Moench's sample ends on 2011-03-31. The harness reports a Sharpe ratio before tax of +0.60 to that date and +0.77 after it, against bills' +12.38 and +10.57, with a mean excess near zero after it. The source tested stocks, so this is not a test of its own claim.

**What the revision did fix.** Against `gold-pre-fomc-gld`, the sign cut the drawdown from 10% to 7%, and moved the mean over bills from −5.1 bp to −0.4 bp a meeting. Neither change can be told from noise.

**What the family shows now.** Twelve trials have held the metals before, across and after scheduled news, and none passes. This one was the family's best remaining reason for gold to earn a premium before the FOMC. With costs of a few basis points a meeting instead of 11, the rule would still have a `t` below 2. So a further trial on the hours before the statement needs a new mechanism, and not a new filter.

## What it did without

- **The futures themselves.** `GLD` stands for `GC`, and trades only in the regular session. So the co-movement misses the hours when gold trades in Asia and Europe, except as one jump a night.
- **A quoted spread before 2024.** The range estimate may overstate the cost of a fill in those years. In the 20 meetings since July 2024 the cost was 2.6 bp a meeting.
- **UK tax.** The tax rules here don't cover short positions, so the verdict's excess is before tax.
- **The fund's own borrow fee.** Shorts pay a default fee of 0.20% a year.
- **A side at each meeting's first bar.** At five meetings the score was exactly 0 at first, so the rule opened one or two bars late. At three others the side changed inside the window, which cost an extra trade.

The dataset that would make it a test of the futures is multi-year hourly COMEX and CME bars with quoted spreads (`databento-cme-globex`), under `wanted` in the YAML.

## Literature issues opened

None new. `docs/literature/pre-fomc-drift.md` reviews Lucca and Moench (2015), and `docs/literature/gold-hedge-or-safe-haven.md` reviews Baur and Lucey (2010).
