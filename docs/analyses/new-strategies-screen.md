# Do the strategies added since 27 December improve the portfolio? (2026-12-29)

The maintainer asked for this. `main` (c902beddd) has 1,522 strategies with a record. 210 of them are new since this search began, and 333 records changed. The portfolio to beat is P18 at 0.75% risk for each source, with a monthly Sharpe ratio of +1.77 from 2018. The rules below were committed before any new record was compared with it.

A first screen (`portfolio-headroom.md`) showed the danger. A search that picked strategies by their results reached +2.11 in the years it saw, and +0.91 after them. With 1,522 to choose from, a portfolio above 2.0 can be made from luck. So the choice must not see the years that judge it.

## Step 1: refresh P18

P18's members that have a record on `main` are read again. The new figure replaces +1.77 as the one to beat.

## Step 2: the headline, chosen from the past only (W)

On each 1 January from 2018, the portfolio is P18 plus the strategies that pass all of these on data before that day:

- 36 months or more with a position.
- A monthly Sharpe ratio over bills of +0.5 or more, and a t of 3 or more. The bar is 3 and not 2 because there are over a thousand.
- A monthly correlation of 0.3 or less with P18's members at equal risk, over the shared months.
- A return above 0 over the last 36 months.
- **No repeats:** the strategies that pass are taken in order of t. One is left out when its monthly correlation with one already taken is above 0.5, or when it shares a family with it or with a member of P18.
- At most 8 are taken in a year.

Each is sized as P18's members are, at 0.75%, with its own recorded exposure charged to the budget. **W-all** chooses from all strategies, and **W-new** from the 210 new ones.

**The goal is met** only when W-all or W-new gives +2.0 or more from 2018. Being better than P18 needs a gain of 0.05 or more, and a gain above 0 from July 2021 too.

## Step 3: reported, not a headline (H)

P18 plus the new strategies that pass the same rules on data to today. H uses the years that judge it, so its ratio is too high. It is a list of what to watch, not proof.

## Limits known before the test

- **W still has hindsight in it.** Most strategies were designed in 2026 by people and agents who know the history. A rule chosen in 2026 that did well to 2018 isn't the same as one known in 2018.
- Costs of moving money between members aren't charged.
