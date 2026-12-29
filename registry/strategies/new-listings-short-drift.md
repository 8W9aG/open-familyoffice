# New stocks sold short and left to drift

Issue #4865. This rule revises [`new-listings-short`](new-listings-short.md). The sections before *The result* were written and committed before this rule's first run.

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
