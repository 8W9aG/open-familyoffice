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
