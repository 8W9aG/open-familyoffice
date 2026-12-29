# Companies that sell rights to their holders, sold short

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
- **Limits:** a price of USD 3 or more, and a mean dollar volume of USD 1 million a day over the 60 sessions before the entry. They keep out the shares that are the hardest to borrow.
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
