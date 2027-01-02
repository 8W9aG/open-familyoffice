# Spin-offs after the first month

**Status:** the rule was written on 2026-12-30, before any return of it was computed. The list and its counts use filings and dates only.

## Idea

A company gives its holders the shares of a part of itself. Many holders never chose that share, or may not hold it, so they sell at any price. The sale is forced, as in the rights offerings that pay in this search. Greenblatt (`docs/literature/stock-market-genius.md`) describes the effect. The search has tested sales by index funds, with no gain (`search-catalogue.md`).

## Rule SO1

- **Spin-off:** a company that files a form 10-12B, and whose first price in our data comes 0 to 365 days after its first one. A company that filed an S-1, S-11 or F-1 before the first price is left out, because it sold shares to the public.
- **Entry:** buy at the close of session 21, when the first sales are over. The share must cost USD 2 or more, with a median dollar volume of USD 200,000 or more over the 20 sessions before.
- **Exit:** after 252 sessions, or at the last price.
- **Size:** 5% of the capital each, or equal shares of 100% when more than 20 are open.
- **Hedge:** IWM and SPY, with the pair's betas for new shares fixed at 0.5 each, because a new share has no history.
- **Costs:** half of the fitted spread, plus 5 basis points a trade.
- **Pass:** from 2018, a monthly Sharpe ratio of +0.6 or more, a t-statistic of 2 or more, and a ratio above 0 from 2023. One run.

## Result of SO1: fails, narrowly

186 spin-offs are in the list, and the rule bought 173.

| Years | Sharpe ratio after costs | t |
| --- | --- | --- |
| **From 2018** | **+0.62** | **1.9** |
| From 2023 | +1.39 | |
| 2010 to 2017 | +0.26 | 0.7 |
| From 2010 | +0.47 | 2.0 |

- **It passes two of the three limits.** The ratio from 2018 is above 0.6 and the ratio from 2023 is above 0. The t-statistic of 1.9 is below 2, so the rule fails.
- **One share carries part of it.** Resolute Holdings (RHLD) rose four times. Without it, the ratio from 2018 is +0.52 (t 1.6), and from 2023 it is +1.20.
- **It would help the portfolio by 0.03 at most.** At a risk of 0.75% a year, the study's portfolio goes from 1.75 to 1.78. Without RHLD, it stays at 1.76.
- **The mean trade gains 12% above its hedge from 2018** (77 trades, t 1.8), and 8% before 2018 (96 trades, t 1.7).
- **Limits:** about nine are open at a time. The fitted spread needs 60 sessions of history, so each trade uses the first value after the entry.
- **What next:** the rule stays as it is, and new spin-offs are its fair test. No other hold or entry was tried.
