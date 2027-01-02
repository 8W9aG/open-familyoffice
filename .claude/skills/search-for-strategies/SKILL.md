---
name: search-for-strategies
description: Search for new strategies in batches of ten ideas, through five gates that stop a weak idea before it uses unused price data. Start each idea from a party who must trade. Check its arithmetic at USD 100,000 and its link without prices, then test it once with committed rules. Use when the user asks for new ideas, asks to raise the Sharpe ratio, or says to keep searching. Not for a random draw, which `choose-next-experiment` covers, and not for issues, which `work-an-issue` covers.
---

# Search for strategies

The goal is a portfolio with a Sharpe ratio of 2.0 or more. It is judged on monthly returns, with sizes set from the past only, after real costs, on one account of USD 100,000. This skill finds candidates for it. The harness alone decides whether the goal is met.

Each idea passes five gates in order and stops at the first one that it fails. The first two gates don't read a share's return, so a weak idea can't use up the unused years.

## Rules

- **Read the catalogue first.** `docs/analyses/search-catalogue.md` lists every idea tried. Grep it for each new idea. A near copy of a failed idea needs a reason why this one is different.
- **Commit the rule before its first return.** A commit with the exact rule, the bar and the cost comes before the run at gate 3. The run happens once.
- **Don't change a rule to make it pass.** You may repair a fault in the data or the costs. Say so in the write-up. Any other change is a new idea, and it counts again.
- **Record every idea,** with the gate where it stopped. A failure is a result.
- **Keep the size true.** A slice of the account is about USD 5,000 to USD 20,000. An idea that sends hundreds of small orders a year fails gate 1.
- **Use free data only.** Ask the maintainer before a purchase, before a contact address goes to a site, or when a site refuses automated access. Never work around a refusal. Some sites answer a script with a block page and the code 200. So check the content of the first 20 files, and make the script stop at the first file that isn't data.
- **Don't ask the maintainer to approve the next idea.** Record the result, choose the next one and continue.

## Step 1: Write a batch of ten ideas

Start from a payer and not from a dataset. Fill in every field. An idea with an empty field doesn't enter the batch.

| Field | Question |
|---|---|
| Payer | Who must trade, or pays to pass on a risk? |
| Reason | Why can't they stop or wait? |
| Sign | What shows it in public, and on which day? |
| Gap | Why do large funds leave it? |
| Data | Which free source has the dates, with the companies that failed? |

An idea that rests only on knowing more than the market is allowed, but no more than two in a batch.

## Step 2: Gate 1, arithmetic

Write down four numbers, each with its source: trades a year (`N`), hold time, net gain for each trade (`g`) and its spread (`s`). A count comes from the data, after you read about 20 of the events and drop the kinds that don't fit. A gain comes from a study, and you cut it by half, because published gains shrink. If no study gives a gain, write "no estimate".

- The expected yearly ratio is `g / s * sqrt(N)`. Trades that share a date or a cause count as one.
- With no better figure, take `s` as 10% for a hold of one month and 20% for three months, after the market's move.
- Take off the true costs at USD 100,000. These are the spread, the minimum fee of each order, and the borrow fee for a short sale.

**Stop** if the ratio is under 0.5, or if the gain is under twice the cost. An idea with no estimate goes on only if the gain that it needs for 0.5 is under 2% a trade.

## Step 3: Gate 2, the link

Show that the sign comes before the event or the forced trade, **without a share's return**. Use filings, volume, short interest or fund holdings. Compare it with a matched control: the same company in other years, or similar companies on the same date. A rate with no control proves nothing.

**Stop** if the t-statistic against the control is under 2, or if fewer than 100 events exist in all years. When the forced trade is a fact of law or contract, cite the rule in place of the test. A published study that measures the forced trade itself, such as short interest after the event, also counts. Cite it, and give its years.

## Step 4: Gate 3, one test to 2017

Commit the rule, then run it once on data to the end of 2017. Use each price from the day after the sign is public. Include the companies that later failed.

**Stop** if the gain after costs has a t-statistic under 2.5, or if the gain before costs is under twice the cost. With more than ten ideas at this gate in all batches, raise the bar to 3.

## Step 5: Gate 4, the unused years

Run the same code from 2018, once. **Stop** if the sign flips, or if less than half of the gain is left. If the data starts after 2012, use the first half at gate 3 and the second half here. State the split before the run.

## Step 6: Gate 5, the real account

Build the strategy in the harness through `choose-next-experiment` from its thesis step on, or through `work-an-issue`. Test it in the portfolio on one account of USD 100,000, with the true fee of each order. **Stop** if the portfolio's ratio doesn't rise.

## Step 7: Record and learn

1. Add a line for each idea to `docs/analyses/search-catalogue.md`, and a row to the batch's table in `docs/analyses/search-batches.md`.
2. Count the ideas that stopped at each gate.
3. Aim the next batch at the kinds of payer that got furthest. If all ten stopped at gate 1, change the kind of payer and not the numbers.
4. Report to the maintainer: the count at each gate, the best idea, and the distance to the goal.

## Distance to the goal

Unrelated strategies add by squares: the portfolio's ratio is at most the square root of the sum of each squared ratio. From the estimate of 1.32 in `docs/analyses/portfolio-at-true-size.md`, a ratio of 2.0 needs one of these sets:

| New strategies | Ratio of each |
|---|---|
| 3 | 0.87 |
| 5 | 0.67 |
| 9 | 0.50 |

Related strategies need more. So look for several sound ideas that don't move together, and not for one idea with a ratio of 2.0. A single result above 2 is more likely a fault than a find: check its costs, dates and missing companies first.

**Report and change direction** after three batches in which no idea passes gate 4. Say what the count at each gate shows, and whether the size of the account is the limit. Then change the kind of payer or the market, and continue. The maintainer asked on 2 January 2027 that the search runs until the ratio is 2.0.

**Check the members also.** Once in each batch, charge the members their true fees at their slice, and drop a member that loses money on data to 2017.
