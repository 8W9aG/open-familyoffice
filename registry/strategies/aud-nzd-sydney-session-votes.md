# A month of Sydney sessions in the Australian and New Zealand dollars, held through a band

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
