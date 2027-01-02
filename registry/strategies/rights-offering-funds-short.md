# Funds that sell rights to their holders, sold short

## In brief

- **Claim:** the price of a fund falls while it sells rights to its holders.
- **Rule:** it sells the fund short from two sessions after the record date until the rights expire, with a long hedge in four ETFs.
- **Result:** 5.0% a year against bills' 4.1% from 1980 to 2026, with a drawdown of 9.3%, and no positions before March 2008; paper trade.

## The claim

A closed-end fund or a business development company that sells rights gives its holders the right to buy new shares below the market price. The price of the fund should fall from the start of the offer until the rights expire.

## The mechanism

A holder who wants the new shares must pay for them, and many holders sell old shares to raise the money. A holder who doesn't want them loses value to those who do. Some buyers of the new shares also sell the old ones short, to lock in the difference. These sales come in a known period, and the filings give its dates. The holder who must sell pays the trader who was short before.

## The sources

- The offers are read from the final prospectuses (424B forms and 497 forms) on SEC EDGAR, in the series [`RIGHTS-OFFERINGS`](../tickers/RIGHTS-OFFERINGS.yaml).
- The rule comes from the study in the draft [#4487](https://github.com/8W9aG/open-familyoffice/pull/4487), and not from a paper. So the spec names no source, and no date splits the record.
- The dependency graph is not used. It has no series of rights offerings.

## The rule

- **Units:** the 108 funds in the basket [`rights-offering-funds`](../baskets/rights-offering-funds.yaml). Each made at least one offer that the study found.
- **Entry:** sell short at the close of the second session after the later of the filing date and the record date.
- **Exit:** buy back at the close of the expiry date. A trade must last three sessions or more. A later prospectus can move the expiry date.
- **Size:** 20% of the capital for each short, with at most five open.
- **Hedge:** a long position in SPY, MUB, HYG and LQD. A regression on weekly returns over 252 sessions gives its size, and no weight is below 0.
- **Costs:** each fund's measured spread where there is one, the harness's estimate where there is none, the broker's commission, and the price impact. A fee of 10% a year to borrow the shares is an assumption.
- **One change from the study:** a position trades only when it is more than a tenth of its target away from it. The study let each position drift.

## What is expected, and what would refute it

This part was committed before the harness ran the rule.

- **Expected:** a monthly Sharpe ratio of about +0.9 since 2018, and about +0.9 since 2003. The study's own model gives +0.92 and +0.87.
- **Refuted:** when the return over bills is not above 0 by two standard errors.
- **The years are not new.** The study first tested a rule with two legs, and it failed. This rule is its short leg, chosen after the result was seen. So a pass here confirms the arithmetic and the costs. It is not fresh evidence for the idea.
- **A warning is known already.** The study found 29 more trades after it chose the rule. They gained 3.3% each on average, but the 14 of them since 2018 lost 2.1% each.

## The result

The harness ran the rule once. The verdict is **paper trade**.

| Monthly, over the bills | From the first position | t | From 2018 | t | From July 2021 | From 2023 |
| --- | --- | --- | --- | --- | --- | --- |
| Sharpe ratio | +0.57 | 2.5 | +0.68 | 2.0 | +0.43 | +0.83 |

**The thesis is not refuted, but the ratio is under the one expected.** The return over the bills is above 0 by more than two standard errors. The study expected +0.92 from 2018, and the harness gives +0.68.

- **The trades are the same.** The harness makes 166 of the study's 171 trades, and two more.
- **The account's size makes the difference.** The account starts in 1980 with USD 100,000, and has grown to about USD 626,000 by 2018. Its orders reach the volume cap in small funds. So it takes part of a position, and leaves it days late. A diagnostic run with an account of USD 85,000 in 2018 gives +0.90. It is not a result of its own.
- **Five trades are missing.** The reader of the filings finds no terms for TYG in 2026 and GECC in 2022, and the basket leaves out one more fund. It was not changed, because the returns of those trades had been seen.

## What weakens it

- **The rule was chosen after its result was seen.** It is one leg of a rule that failed.
- **The fee to borrow is an assumption.** At 20% a year in place of 10%, the study's ratio from 2018 falls by half.
- **Whether the shares can be borrowed isn't known.** Only one offer was checked. Its shares were there on each day.
- **Survivorship:** most of the funds are those that a free source still has prices for.
- **Tax:** the record is before tax, because the tax rules here don't cover short positions.

## The value of the rights

- **No trade that could be checked holds a fund over its ex-rights day.** On that day the price falls by the right's value, and a short would seem to gain it. Alpha Vantage gives that value for 35 of the basket's 211 offers. In each of the 35, the day is on or before the entry. The other 176 offers have no value to check.
- **The record was rerun on 2026-12-31 (#5012).** Yahoo's closes of nine funds did not count the right: `BHK`, `BIT`, `BKT`, `BUI`, `HYT`, `NHS`, `SCD`, `TYG` and `UTF`. The rule reads the days before a trade to size its hedge, so a few hedges changed. No figure on this page changed at the precision shown.

## The rerun of 2027-01-02

On 2027-01-02 the harness ran the rule again after a correction to short positions (#5170). A short now pays the whole of each payout. Before, it paid only what is left after the tax withheld from a holder, which is 85% of a US dividend. The verdict is still **paper trade**. The return a year went from +5.06% to +4.97%, and the daily Sharpe ratio over bills went from +0.334 to +0.303. The figures above, other than those in the summary, are from earlier runs.
