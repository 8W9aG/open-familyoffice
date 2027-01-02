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

## Result: the new strategies lower the ratio

Run once on 1,506 strategies, 206 of them new.

| Portfolio, monthly | From 2018 | t | From July 2021 | From 2023 | Without 2020 | Drawdown |
| --- | --- | --- | --- | --- | --- | --- |
| P18, old records | +1.77 | 5.3 | +1.66 | +1.77 | +1.65 | 3.6% |
| **P18, refreshed: the one to beat** | **+1.79** | 5.4 | +1.69 | +1.74 | +1.68 | 3.7% |
| W-all, chosen from the past | +1.52 | 4.6 | +1.39 | +1.75 | +1.32 | 9.2% |
| W-new, chosen from the past | +1.53 | 4.6 | +1.36 | +1.61 | +1.41 | 5.4% |
| H, chosen with hindsight | +1.60 | 4.8 | +1.47 | +1.72 | +1.46 | 6.4% |

- **The goal isn't met, and neither choice beats P18.** Even the choice that sees every year loses to it.
- **Why:** a member needs a high ratio of its own, not only a low correlation. H's five members give +0.61, +0.29, +0.89, +0.46 and -0.17 from 2018. At equal risk, members that weak dilute the better ones.
- **What the rule picks most** is long positions in one winner of the past, such as Apple, ASML and Lockheed Martin. Such a strategy was written by someone who knew that the company would win.
- **The refresh of P18** changes little. The closed-end fund rule is on `main` now, as a paper trade.
- **The checks:** with nothing added, the code gives P18 again exactly. A made-up strategy that turns good in 2022 is chosen for 2024 and later, not before.

The figure to beat is now +1.79. No new strategy joins the portfolio.
