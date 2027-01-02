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
