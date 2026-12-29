# Two funds of convertible arbitrage

## The claim

A fund that buys convertible bonds and sells the shares short should earn more than Treasury bills, with a small exposure to stocks.

## The mechanism

A company that sells a convertible bond needs cash soon, and sets a price below the bond's value. The buyers are mostly hedge funds with limited capital. When they must sell, the bonds get cheaper still. So a holder that can wait is paid.

## The sources

- Mitchell, Pedersen and Pulvino (2007) show that convertible bonds became cheap when hedge funds lost their capital. The page read for this work gives no last day of the data.
- The dependency graph is not used.

## The rule

- **Funds:** CMNIX (Calamos) from May 2000, and ARBIX (Absolute) from August 2017.
- **Weights:** equal. They are set again at each quarter's start, and a fund trades only when it is more than a quarter of its target away from it. The study set them each January.
- **Signal:** none.

## What is expected, and what would refute it

This part was committed before the harness ran the rule.

- **Expected:** a monthly Sharpe ratio of about +0.6 since 2000. The study gives +0.63, with a t-statistic of 3.2.
- **Refuted:** when the return over bills is not above 0 by two standard errors.
- **The years are not new.** The study in the draft [#4487](https://github.com/8W9aG/open-familyoffice/pull/4487) tested the same funds first, and the rule passed there. So a pass here confirms the arithmetic and the costs. It is not fresh evidence for the idea.
- **The funds are those that still exist in 2026.** A fund that lost too much money and closed is not here. So the past figures are too good.
