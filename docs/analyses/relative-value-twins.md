# Do twin shares and sibling preferreds earn a Sharpe ratio of 2? (2026-12-27)

Two securities with almost the same claim should have almost the same price. This page tests two such groups. It was committed before any price of them was pulled for this test. The target is a Sharpe ratio of 2.0 on monthly returns, proven out of sample as `out-of-sample-proof.md` states.

## The rules, fixed before the test

All signals read a close. All trades fill at the next close. Positions drift between trades.

**S1, twin shares.** Sources: Gatev, Goetzmann and Rouwenhorst (2006) for the rule, and Schultz and Shive (2010) for twin classes. Out of sample starts in 2011.

- The pairs are the two listed classes of one company, in the script's list, written from memory before the pull.
- A pair counts on days when each class traded USD 1 million a day or more, by the median of the last 60 days.
- The gap is the log of the price ratio. Its score is over the last 60 days. Enter against the gap at a score beyond 2. Leave when the score crosses 0.
- Each open pair gets an equal slot of the capital, at most a tenth. Half of the slot is long and half is short.
- Costs: 5 bp a trade for each class, and a borrow fee of 1% a year.

**S2, sibling preferreds.** Source: Gatev, Goetzmann and Rouwenhorst (2006). Out of sample starts in 2007.

- The funds are every series, from A to Z, of the issuers in the script's list that Yahoo has. An issuer needs two or more series on the day.
- The clean price is the close less the dividend accrued since the last ex-date, at the last payment's rate.
- The gap is the log of the clean price less the mean of the issuer's other series. Its score is over the last 252 days.
- Each week, buy the fifth with the lowest scores and sell short the fifth with the highest. Keep each until its score crosses the median. Each side is half of the capital.
- Costs: 15 bp a trade and a borrow fee of 4% a year, as for the closed-end funds.

**P4:** the best portfolio of `out-of-sample-proof.md` (+1.60) with both S1 and S2, whatever their own results, by the same rules.

**The borrow fee of the closed-end funds** is checked against Interactive Brokers' public list of fees and available shares. The result of C1 is then given again at each short fund's own fee today, with no short where no shares are available.

## Results of the first runs

| | Monthly Sharpe ratio | Out of sample | Years | Needed | No costs | Double costs |
| --- | --- | --- | --- | --- | --- | --- |
| S1, twin shares, 35 pairs | 0.00 | -0.13 | 16.0 | never | +0.60 | -0.59 |
| S2, preferreds, 224 series of 75 issuers | +0.94 | +0.94 | 13.5 | 7.0 | +2.71 | -0.89 |

- **S1 fails.** Its gaps don't pay for the trades.
- **S2 holds and is proven,** at the assumed costs. It trades from July 2013, when enough series have a score.
- **The closed-end funds' borrow fee holds.** On 27 December 2026, 216 of the 221 funds are on the broker's list and each has shares to borrow. The funds that C1 is short now cost 4.17% a year on average. With each fund's own fee, C1 gives +1.04, and +1.02 with only the listed funds. Today's fees stand in for all past years.
- **P4 gives +1.59** from 2018, against +1.60 without S1 and S2. It asks for more than its budget, so every member is scaled down.

## P5, fixed before it runs

The model counts a market-neutral book at its full gross size. US margin rules (Regulation T) ask for 50% of the gross. So P5 is P4 with two changes, and it is a further look at the same years:

- C1 and S2 use half of their size from the budget of 1.
- S1 is out, because it failed its own test.
