# A month of Sydney sessions in the Australian and New Zealand dollars, held through a band

## In brief

- **Claim:** When most of the last month's Sydney sessions moved AUD or NZD one way, the pair goes on moving that way for weeks.
- **Rule:** Hold AUDUSD and NZDUSD on the side of a clear four-week majority of Sydney sessions, until the majority is gone, else bills.
- **Result:** Sharpe -0.18 and -0.5% a year, against bills' +1.8% a year, from 2003 to 2026, with a drawdown of 47%; rejected.

## What failed in `aud-nzd-sydney-monday-short`

`aud-nzd-sydney-monday-short` held AUDUSD and NZDUSD short in the week's first Sydney session only. It cut the family's costs, but on Dukascopy's bars from 2003 they still came to 72.6% of capital, and the held sessions earned less before costs than the average session. It returned −3.6% a year and was rejected.

The whole family has one fault. Each of its five trials opens and closes a position in each session that it holds. The fall in a session is about 1 to 3 bp before costs, and a round trip costs about 4 to 6 bp. Choosing sessions by the overnight move or by the weekday didn't find a larger fall. A longer hold in the day didn't either. So no choice of hours can fix it: the rule must stop paying for a round trip a session.

This revision doesn't trade the session. It reads each Sydney session as a vote on which way the local customers' flow runs, and holds that side around the clock until a month of votes no longer supports it. So it trades a few times a year, not each day.

## The claim

When most of the last month's Sydney sessions moved a pair the same way, the pair goes on moving that way for weeks. A position that opens on a clear majority, long or short, and closes when the majority is gone, earns more than bills after costs.

## The mechanism

- **Why the session.** Breedon and Ranaldo (2013) relate a currency's moves in its own trading hours to the order flow of local customers. In Sydney's and Wellington's hours, few dealers from other zones trade, so the price shows the local customers' flow with the least noise from others.
- **Why it lasts.** A local fund that raises its foreign holdings, or an exporter that hedges more of its sales, does so over many days. Lou, Polk and Skouras (2019) find such persistence in stocks: the intraday return of one month predicts the intraday return of the next. They read it as groups of investors who keep trading at the same time of day. This thesis takes that idea to currencies, which the paper doesn't test.
- **Why a band.** Gârleanu and Pedersen (2013) show that a trader who pays costs must trade more slowly than the signal moves.
- **Who loses.** The dealers and foreign holders who take the other side early in a long local program, and sell or buy back too soon.

**What speaks against it.** Lou, Polk and Skouras also find that the other part of the day reverses the persistent part (an overnight return of −1.81% a month against an intraday return of +2.19%). If currencies do the same, a position held around the clock earns the difference, which can be near 0. Breedon and Ranaldo's own mechanism has a price concession that recovers in other zones. So the claim needs a part of the local flow's effect on the price to be permanent.

## The sources

- Breedon, F. and Ranaldo, A. (2013). Intraday patterns in FX returns and order flow. *Journal of Money, Credit and Banking* 45(5), 953–965. <https://doi.org/10.1111/jmcb.12032>. The main source, as for the family. Only its abstract was read, by the family's first unit. It doesn't state its sample end, so the spec gives only the publication year, 2013, and the backtest is split there.
- Lou, D., Polk, C. and Skouras, S. (2019). A tug of war: Overnight versus intraday expected returns. *Journal of Financial Economics* 134(1), 192–213 (`docs/literature/overnight-intraday-tug-of-war.md`). It gives the one-month window.
- Gârleanu, N. and Pedersen, L. H. (2013). Dynamic trading with predictable returns and transaction costs. *The Journal of Finance* 68(6), 2309–2340 (`docs/literature/dynamic-trading-transaction-costs.md`).
- `crypto-new-york-session-votes-hourly`, which used the same form of rule on bitcoin and ether, long only, and was rejected. The form comes from there. Its result is no evidence for currencies.
- The family's own write-ups, which measured the costs and the sessions' falls above on the same bars that this test reads. So the revision carries hindsight, and it counts as the family's sixth trial.

This is an unattended run, so no new source was read.

## What the dependency graph says

`docs/tickers/` has no report on AUDUSD or NZDUSD. The build as of 2020-01-01 suggests edges into `AUDUSD=X` that are monthly, such as New Zealand's interbank rate at a lag of four months with a negative sign. No edge is hourly, and none is about the hours of a session. The thesis uses no edge, and disagrees with none.

## The exact rule

- Tickers: `AUDUSD` and `NZDUSD`, Dukascopy's hourly mid bars from 2003. Horizon: hourly.
- The vote: at the bar that ends at 17:00 Sydney time, a pair's return over the last 8 bars, from 09:00 to 17:00, the family's hours. It is +1 when that return is above 0, and −1 when it is below 0. In the grammar, `clock` at a bar reads the start of the bar after it, so the gate is `clock(Australia/Sydney)` from 17 to before 18.
- The sum: the votes over the last 480 bars. A currency's week has about 120 hourly bars, so this is four weeks, about 20 votes. It is also the family's 480-bar window.
- The band: a pair opens long when its sum is above 4, and short when it is below −4. Four is just under one standard deviation of a sum of 20 fair votes (√20 = 4.5). A sum of 20 votes is even, so the band opens at 6, or 13 sessions against 7. A position closes when the sum is back at 0 or past it, or when no bar of the last 480 was past the opening line.
- Sizing: equal weights with `side: sign`, so one held pair takes the whole book, and two take half each. Bills otherwise. A buffer of 10% keeps the drift between the two halves from trading each hour.
- Benchmark: cash (three-month bills), because the rule goes both ways.
- Costs: each bar's quoted spread, or the registry's 2 bp and 3 bp when that is wider, the broker's fee, and the pair's carry (`fxcarry`).

All values were chosen before the test, and none was tuned.

## The result expected, and what refutes it

Expected: a mean gross exposure of 40% to 80%, and about 5 to 15 round trips a year. At about 6 bp each, the costs are under 1% of capital a year, against more than 3% for the Monday rule. The return before costs should be about 1% to 2% a year above bills, a net Sharpe ratio of about 0.1 to 0.2. So even if the thesis holds, the deflated Sharpe ratio over six trials will most likely stay under 0.95, and the verdict will most likely be rejected.

Refuted: a mean excess over bills, before costs, at or below 0. That says that a month of local sessions doesn't predict the pair around the clock, whatever the cost. If the excess is above 0 before costs and not after them, the rule fails as a trade, and the persistence isn't refuted.

## The result

The test: `scripts/backtest.py aud-nzd-sydney-session-votes`, on Dukascopy's hourly bars from 2003-09-01 to 2026-12-24 (145,583 periods). The figures are net of costs and before UK tax.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.000 against the level 0.95, over the family's 6 trials. StepM doesn't reject a zero alpha. The monthly Sharpe ratio is 0.13 below that of bills (one-sided p = 0.84).

| Metric | Strategy, net | Bills |
| --- | --- | --- |
| Total | −10.3% | +52.1% |
| A year | −0.5% | +1.8% |
| Volatility | 10.0% | 0.1% |
| Sharpe ratio | −0.18 | n/a |
| Max drawdown | −47.1% | 0.0% |

**The thesis is refuted.** The mean excess over bills was −1.76% a year, and costs were 1.01% a year. So the excess before costs was about −0.75% a year (t = −0.36). The thesis said that a figure at or below 0 refutes it. The t-statistic is small, so the test shows no continuation. It doesn't show a reversal.

**The costs did what the revision meant.** They came to 23.5% of capital over 23 years, against 72.6% for `aud-nzd-sydney-monday-short` and 95.2% for `aud-nzd-sydney-hours-short`, with a mean gross exposure of 72.9% against their 6.0% and 9.5%. They were still just over the 1% a year that the thesis expected. So costs hid no slow edge here: there was none before them.

**Where the return came from.** A separate calculation on the same bars, not the harness, ran the same signal for each pair at one unit, on spot returns, with no costs and no carry. It was made after the thesis was committed, and it changed nothing in the rule.

| Return a year while held | AUDUSD | NZDUSD |
| --- | --- | --- |
| All hours | −1.27% (t −0.70) | −0.38% (t −0.20) |
| 09:00 to 17:00 Sydney time | −0.12% (t −0.12) | +0.84% (t +0.87) |
| Other hours | −1.16% (t −0.75) | −1.22% (t −0.75) |
| Up to 2013 | −1.44% (t −1.02) | −0.89% (t −0.60) |
| From 2014 | +0.17% (t +0.15) | +0.51% (t +0.44) |

In both pairs the loss came in the hours outside Sydney's session. That is the sign that Lou, Polk and Skouras's tug of war would give, but no figure in the table is far enough from 0 to say so. The Sydney hours themselves show no clear persistence either.

**After the source.** From 2014 the harness's Sharpe ratio was +0.23, against −0.21 up to the end of 2013. The mean excess over bills after the date was still just below 0, so the edge didn't hold after the source.

**The family.** The family was rerun with this trial, so each of its six records counts 6 trials. No earlier member's verdict changed: all are rejected. The first five trials failed because a session's fall doesn't pay for a round trip. This one removed most of that cost, and found that the sessions don't predict the pair's later direction. The hours of the Sydney session look too weak to trade in both ways.

## What it did without

- **Order flow.** The rule reads the sign of a session's return as a proxy for the local customers' net flow. News in Sydney hours, such as Australian and Chinese data, moves the same return.
- **The paper's own text.** Only the abstract of Breedon and Ranaldo (2013) was read, as for the rest of the family.
- **The last five hours of AUDUSD.** The refresh of AUDUSD failed on a lost connection, so its bars end at 07:00 UTC on 24 December 2026, and NZDUSD's at 12:00 UTC. Five bars in 23 years don't change the result.
- **Tax.** The UK tax rules here don't cover short positions, so the result is before tax.

## Literature issues opened

None. Issue #1176 already covers Breedon and Ranaldo (2013), and `docs/literature/` has pages for the other two papers.
