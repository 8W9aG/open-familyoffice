# Two funds of catastrophe bonds

## The claim

Investors are paid more than the expected loss to insure hurricanes and earthquakes. So a fund of catastrophe bonds should earn more than Treasury bills, and its return should have little to do with stocks.

## The mechanism

An insurer sells a catastrophe bond to pass on the risk of one rare event. Few investors hold such a risk, and an insurer needs the cover each year. So the insurer pays a high coupon. The holder loses the capital when the event happens.

## The sources

- Froot (2001) finds that the price of catastrophe reinsurance is several times the expected loss. The page read for this work gives no last day of the data.
- The dependency graph is not used.

## The rule

- **Funds:** SHRIX (Stone Ridge) from February 2013, and CBYYX (Pioneer) from its first price on Yahoo, in May 2023.
- **Weights:** equal. They are set again at each quarter's start, and a fund trades only when it is more than a quarter of its target away from it. The study set them each January.
- **Signal:** none.

## A correction to the prices

Yahoo lists no distribution of SHRIX before March 2019, although the fund paid them. So each payment shows as a loss. [`filed_payouts.py`](../../open_familyoffice/storage/filed_payouts.py) adds the payments, with the yearly totals of the fund's own reports. The study chose this correction and its checks after it saw the first result, and before it saw the second.

## What is expected, and what would refute it

This part was committed before the harness ran the rule.

- **Expected:** a monthly Sharpe ratio of about +0.9 since 2013. The study gives +0.90, with a t-statistic of 3.4.
- **Refuted:** when the return over bills is not above 0 by two standard errors.
- **The years are not new.** The study in the draft [#4487](https://github.com/8W9aG/open-familyoffice/pull/4487) tested the same funds first, and the rule passed there. So a pass here confirms the arithmetic and the costs. It is not fresh evidence for the idea.
- **The funds are those that still exist in 2026.** A fund that lost too much money and closed is not here. So the past figures are too good.
