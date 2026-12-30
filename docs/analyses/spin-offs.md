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
