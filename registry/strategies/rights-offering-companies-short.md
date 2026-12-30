# Companies that sell rights to their holders, sold short

## In brief

- **Claim:** the price of a company falls while it sells rights to its holders.
- **Rule:** it sells the stock short from two sessions after the record date until the rights expire, with a long hedge in four ETFs.
- **Result:** 3.0% a year against bills' 2.6% from 1993 to 2026, with a drawdown of 3.9%, and no positions before August 2008; rejected.

## The claim

A company that sells rights gives its holders the right to buy new shares below the market price. The price of the stock should fall from the start of the offer until the rights expire.

## The mechanism

A holder who wants the new shares must pay for them, and many holders sell old shares to raise the money. A holder who doesn't want them loses value to those who do. Some buyers of the new shares also sell the old ones short, to lock in the difference. These sales come in a known period, and the filings give its dates. The holder who must sell pays the trader who was short before.

## The sources

- The offers are read from the final prospectuses (424B forms and 497 forms) on SEC EDGAR, in the series [`RIGHTS-OFFERINGS`](../tickers/RIGHTS-OFFERINGS.yaml).
- The rule comes from the study in the draft [#4487](https://github.com/8W9aG/open-familyoffice/pull/4487), and not from a paper. So the spec names no source, and no date splits the record.
- The dependency graph is not used. It has no series of rights offerings.

## The rule

- **Units:** the 175 companies in the basket [`rights-offering-companies`](../baskets/rights-offering-companies.yaml). Each made at least one offer that the study found.
- **Limits:** a price of USD 3 or more, as it traded that day, and a mean dollar volume of USD 1 million a day over the 60 sessions before the entry. They keep out the shares that are the hardest to borrow.
- **Entry:** sell short at the close of the second session after the later of the filing date and the record date.
- **Exit:** buy back at the close of the expiry date. A trade must last three sessions or more. A later prospectus can move the expiry date.
- **Size:** 10% of the capital for each short, with at most five open.
- **Hedge:** a long position in SPY, MUB, HYG and LQD. A regression on weekly returns over 252 sessions gives its size, and no weight is below 0.
- **Costs:** each stock's measured spread where there is one, the harness's estimate where there is none, the broker's commission, and the price impact. A fee of 20% a year to borrow the shares is an assumption.
- **One change from the study:** a position trades only when it is more than a tenth of its target away from it. The study let each position drift.

## What is expected, and what would refute it

This part was committed before the harness ran the rule.

- **Expected:** a monthly Sharpe ratio of about +0.7 since 2018, and about +0.65 since 2008. The study's own model gives +0.71 and +0.65.
- **Refuted:** when the return over bills is not above 0 by two standard errors.
- **The years are not new to the study, but the rule was fixed before its test.** The study fixed it before any price of these companies was read. It is the third trial of its family, after two trials on funds.
- **The sample is small.** The study has 45 trades since 2008.

## The result

The verdict is **rejected**: the deflated Sharpe ratio is 0.882, under the level of 0.95.

| Monthly, over the bills | From the first position | t | From 2018 | t | From July 2021 | From 2023 |
| --- | --- | --- | --- | --- | --- | --- |
| Sharpe ratio | +0.39 | 1.7 | +0.43 | 1.3 | +0.13 | -0.11 |

**The thesis is refuted.** The return over the bills is not above 0 by two standard errors. The study expected +0.71 from 2018.

- **This is the second run, after a repair.** The first run read the future. A stored close is divided by each later split, so a penny stock with a later reverse split passed the floor of USD 3. The input `traded` now undoes the later splits. The rule and its parameters did not change. The first run gave +0.42 from the first position and +0.39 from 2018, and it was rejected too.
- **42 of the study's 45 trades are the same.** The reader of the filings finds no terms for AU in 2008, NYT in 2009 and MPTI in 2026. It was not changed, because the returns of those trades had been seen. The harness adds one trade, GLIBA in 2025.

## What weakens it

- **The sample is small:** 43 trades in 18 years.
- **The fee to borrow is an assumption.** At 50% a year in place of 20%, the study's ratio is lower by 0.15.
- **28 companies have no prices.** Most of them have left the market.
- **Tax:** the record is before tax, because the tax rules here don't cover short positions.
