# New stocks sold short and left to drift

Issue #4865. This rule revises [`new-listings-short`](new-listings-short.md). The sections before *The result* were written and committed before this rule's first run.

## In brief

- **Claim:** a new stock falls from day 100 to day 200 after its listing, and a rule that trades each position twice keeps most of the fall.
- **Rule:** it sells such a stock short at day 100 with a hedge in IWM and QQQ, lets the position drift, and closes it at day 200.
- **Result:** 4.7% a year against bills' 2.1% from 1999 to 2026, with a drawdown of 28.8%, and no positions before October 2009; candidate.

## The claim

The price of a newly listed stock falls against small and growth stocks from about day 100 to day 200 after its listing. A rule that trades each position only twice keeps most of that fall.

## The mechanism

The mechanism is the parent's: hopeful buyers, reports that disappoint, and few shares to borrow. The revision is about cost. The parent traded each short back to 5% of the capital when it moved by a tenth of that. Such stocks move that much every few days. So two-thirds of the parent's turnover was resizing and not opening.

## The sources

They are the parent's. The rule comes from the draft [#4487](https://github.com/8W9aG/open-familyoffice/pull/4487), and no paper dates it. The dependency graph is not used.

## The rule

- **Units, limits, entry, exit, size at the entry, hedge and fee:** the parent's.
- **The change:** after a position opens, its share moves with its price, and so does the share of each fund in its hedge. This is what the study's positions did.

## Hindsight

- **The parent's first run came before this thesis.** It was rejected, with a monthly Sharpe ratio of +0.37 from 2018. The revision was chosen because of that run's costs.
- **The spreads changed too, for both rules.** In that run, the new stocks had no quoted spread in the registry. So the harness used its estimate from daily ranges, and charged a mean of 80 bp for each trade. The registry now has a spread for each stock, fitted to the SEC's measured spreads of 2013 (`scripts/listing_spreads.py`). This is a repair of the data, and the S&P 100's stocks got the same one in #2302.
- **This is the fourth trial of its idea.**

## What is expected, and what would refute it

- **Expected:** a monthly Sharpe ratio of about +0.7 from 2018. With no trading costs at all, the parent's first run gives +0.81. The study gives +0.94, at costs of about 15 bp a trade.
- **Refuted:** when the return over bills is not above 0 by two standard errors.

## The result

The verdict is **candidate**, as for the parent.

| Monthly, over the bills | From 2010 | t | From 2018 | t | From July 2021 | From 2023 |
| --- | --- | --- | --- | --- | --- | --- |
| This rule | +0.50 | 2.0 | +0.72 | 2.2 | +0.42 | +0.25 |
| The parent, with the same spreads | +0.47 | 1.9 | +0.67 | 2.0 | +0.36 | +0.26 |

- **The claim holds, by a little.** The return over the bills from 2010 is above 0 by 2.0 standard errors, and the ratio from 2018 is close to the expected +0.7.
- **The reason for the revision was wrong.** The thesis says that two-thirds of the parent's turnover was resizing. But this rule trades almost as much as the parent: a turnover of 1.74% a day against 1.76%. The count of the first run took the trades that open and close hedges, and the trades that close shorts, as resizing. So the fitted spreads made the difference, and the drift added little.

## The rerun of 2027-01-02

**The claim no longer holds.** 72 of the basket's 832 stocks were not new companies, so they left it ([#5221](https://github.com/8W9aG/open-familyoffice/issues/5221)). Without them, the return over the bills is 1.8 standard errors above 0 from 2010, and the thesis asks for two. The [test for who leaves](../../docs/analyses/new-listings-successors.md) was written before the rerun. The rule didn't change. The verdict is still candidate, because the verdict has its own checks. The tables above are from the first run.

| Monthly, over the bills | From 2010 | t | From 2018 | t | From July 2021 | From 2023 |
| --- | --- | --- | --- | --- | --- | --- |
| With the 72 old companies | +0.49 | 2.0 | +0.72 | 2.2 | +0.42 | +0.26 |
| Without them | +0.43 | 1.8 | +0.65 | 1.95 | +0.40 | +0.22 |

- **The old companies helped the result.** They gave about 0.07 of the ratio from 2018. The claim is about new stocks, so this part was not evidence for it.
- **The deflated Sharpe ratio** went from 0.980 to 0.963, and the check needs 0.95.
- **The largest loss is smaller:** 28.8%, from 30.9%.

Both rows charge a short the whole of each dividend (#5170). The record now starts in March 1999, with the prices of `QQQ`. It started in June 1992 before, with the old prices of `LIN`, which left. The rule holds nothing in those years, so the return a year over the whole record can't be compared with the old one.

## What weakens it

- **It has the parent's weak points:** the gain of 2021, fees from options on one day, no trades in stocks with no options, and spreads fitted to one year.
- **It was chosen after the parent's first result.** The family counts two trials here, and the idea had two more in the study.
- **Tax:** the record is before tax, because the tax rules here don't cover short positions.
