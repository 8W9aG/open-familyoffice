# How an idea is tested from now on

This page replaces picking ideas one at a time. The skill `search-for-strategies` holds the steps and the exact bars, and this page gives the reasons. An idea passes five gates in order, and the cheap gates come first. It stops at the first gate it fails. Each result goes into `search-catalogue.md`.

## Where ideas come from

Start from a payer, not from a dataset. The ideas that reached the portfolio mostly have a party who must trade, or who pays to pass on a risk. Examples are sellers in a rights offering, holders of new listings, and buyers of disaster insurance. Ideas that only try to know more than the market have mostly failed.

So each idea fills in one line: **who** must trade or doesn't look, **why** they can't stop, **when** it shows in public, and **why big funds leave it**. An idea with an empty field doesn't enter.

## The gates

| Gate | Question | Stops if | Share prices used |
|---|---|---|---|
| 1. Arithmetic | Can it matter at USD 100,000? | The gain needed for each trade isn't believable | No |
| 2. Link | Does the clue come before the real event? | It does no better than a matched control | No |
| 3. One test | Do the rules, committed first, earn money to 2017? | The t-statistic is under 2.5, or the gain is under twice the cost | To 2017 |
| 4. Unused years | Does it hold from 2018? | The sign flips, or under half of the gain is left | From 2018, once |
| 5. Real account | Does it help the portfolio at USD 100,000 with true fees? | The portfolio's ratio doesn't rise | All |

## Gate 1 in numbers

A yearly Sharpe ratio is about the net gain of a trade, divided by its spread of outcomes, times the square root of the trades in a year. A share held for three months, after the market's move, has a spread of about 20%. That figure is an assumption, and the trades must be independent. To reach 1.0, an idea then needs:

| Trades a year | Net gain needed for each trade |
|---|---|
| 6 | 8.2% |
| 25 | 4.0% |
| 100 | 2.0% |
| 400 | 1.0% |

## How we learn from it

- Work in batches of ten ideas, and keep a count of the gate where each one stops.
- Give the next batch to the kinds of payer that got furthest.
- The bar at gate 3 rises with the number of ideas that reach it, because luck also rises.
- Nobody changes a rule after gate 3. A changed rule is a new idea, and it counts again.

The gates save time and keep the unused years clean. They can't promise a ratio of 2.0.

## The first four ideas through it, on 2 January 2027

| Idea | Stopped at | Reason |
|---|---|---|
| [Holes in filing numbers](missing-filing-numbers.md) | Gate 2 | Bursts don't come before mergers, restatements or share sales |
| [An audit partner's other clients](auditor-partner-contagion.md) | Gate 1 | About 0.3% a trade before costs |
| [Deleted bad news on Wikipedia](wikipedia-scrubbing.md) | Gate 2 | No more trouble follows than in the company's other years |
| Companies in the office suite of a company in trouble | Gate 1 | 95 cases in 16 years |

**The office suites.** Addresses are as filed, from the SEC's financial statement files, 2009 to 2026. Trouble is a bankruptcy, a cancelled registration, or accounts that are withdrawn. Within a year, 8 of 95 companies in the same suite had trouble too (8.4%). The rate is 1.8% in other suites of the building and 1.9% in the same postcode. All eight cases follow withdrawn accounts. We removed companies whose names start with the same word, but some of the eight may still have one owner.
