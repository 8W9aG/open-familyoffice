# Share sales by listed companies (2026-12-30)

`filing-events.md` tested the filing of a prospectus as one event, and found nothing. This page splits the sales by their terms. The rules were committed before any return was computed.

## Data

- **Filings:** 23,076 prospectuses (424B1, 424B4, 424B5 and 424B7) from 2008 to 2026, of 3,067 stocks that pass the trading limits of `filing-events.md`. Companies with more than 12 a year are left out, because most are banks that sell notes.
- **Terms:** a script reads the text for the seller, the price, the last price before the sale, the shares sold and the shares after it. Preferred shares, notes, and preliminary prospectuses are left out.
- **Priced sales:** those with a sale price at 0.5 to 1.02 times the last price. There are about 4,400.

## Groups

One event a stock in 60 sessions, for each group.

| Group | Definition |
| --- | --- |
| G1 | The company sells, at a price |
| G2 | Only holders sell, at a price |
| G3 | G1, at 10% or more below the last price |
| G4 | G1, at less than 3% below the last price |
| G5 | G1, with shares sold of 15% or more of the shares after the sale |
| G6 | G1, with shares sold of less than 7% |
| G7 | G1, with warrants, or with "substantial doubt" in the text |
| G8 | The start of a program of sales at market prices |

## Test

- **Trade:** at the close of the first session after the filing's date. Hold 5, 21, 63 or 252 sessions. Each trade has 2% of the capital, or less when more than 50 are open. It is hedged with IWM and SPY.
- **Costs:** as in `filing-events.md`, with a fee of 3% a year on shorts.
- **Discovery:** 2009 to 2017, 32 tests. The direction is the sign of the mean return before costs. A group needs 100 trades.
- **To go on:** a t-statistic of 2.6 or more after costs.
- **Confirmation, one run each:** from 2018, a monthly Sharpe ratio of +0.6 or more after costs, with a t-statistic of 2 or more, and a ratio above 0 from 2023. When none goes on, the years from 2018 stay unread.
