# Do shares fall after someone cleans a company's Wikipedia page?

## Rules, written before any return was read

**The idea.** A company or its helpers may delete bad news from its Wikipedia page when more bad news is near. Each edit has a public time, an author and a note. The note often names the section.

**Sample.** The English pages of 2,002 US companies that have prices. Wikidata links each page to an SEC number. The list is the one of 2 January 2027, so it can lack some companies that failed early.

**Bad-news section.** The edit's note names a section with one of these words:

- controversy, controversies, criticism, scandal, fraud, allegation, misconduct, violation.
- lawsuit, litigation, legal, investigation, fine, settlement, antitrust.
- recall, safety, environmental.

**Scrub.** An edit that removes 300 bytes or more from a bad-news section. The edit isn't a revert, and a bot didn't make it.

**Outsider.** An author with an IP address or a temporary account, or one with fewer than five earlier edits on all pages in the sample.

| Test | Event | Position |
|---|---|---|
| 1 | any scrub | short for 60 trading days |
| 2 | a scrub by an outsider | short for 60 trading days |
| 3 | a scrub by an outsider that another editor undoes within seven days, entered after the undo | short for 60 trading days |
| 4 | a new bad-news text of 1,000 bytes or more that is still there after seven days, entered then | short for 60 trading days |

**Entry.** The first close on a later day than the event. A new event in an open position changes nothing.

**Return.** Each day, the mean return of the open positions, less the mean return of all sample companies with prices that day. Shares under USD 5 and under USD 2 million of median daily volume are left out. The years are 2008 to 2026.

**Bar.** A test needs all three of these:

- a monthly t-statistic of 2.5 or more.
- the same sign to 2017 and from 2018.
- a mean gain of 1% or more for each trade before costs.

 If a test passes, it then goes to the harness with real costs on USD 100,000. No other threshold or hold time is tried.

## Result: stopped before any return was read

On 2027-01-02 the [five gates](search-process.md) came into use, after these rules were committed. So the idea went through gates 1 and 2 first. It failed gate 2, and the four tests above were not run.

**Gate 1.** The 2,002 pages have 1,332,960 edits. They hold 1,178 separate scrubs from 2008, which is 62 a year, and 674 of these are by outsiders. A tested event is 90 days or more after the last one. Bad news of 1,000 bytes or more was added 809 times.

**Gate 2.** We counted what the company filed in the 90 days after a scrub. The control is the same company two years before and two years after. The scrubs are from June 2010 to June 2024.

| Filed within 90 days | After any scrub (794) | Control | t |
|---|---|---|---|
| Accounts withdrawn | 0.0% | 0.1% | −1.4 |
| Late accounts | 0.5% | 0.3% | +1.0 |
| A top person leaves or joins | 39.7% | 40.3% | −0.3 |
| Closures or layoffs | 1.5% | 1.9% | −0.7 |
| Write-down | 1.0% | 0.6% | +1.1 |
| Other news | 41.1% | 39.7% | +0.8 |

Scrubs by outsiders show the same. So a cleaned page doesn't warn of bad news in the company's filings. A lawsuit that the company doesn't file would not show here.
