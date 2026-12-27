# Does a hedged crypto carry earn a Sharpe ratio of 2? (2026-12-27)

The maintainer asked for a strategy or a portfolio with a Sharpe ratio of 2.0 or more. This page screens one source of return that the registry doesn't hold: long a coin, short its future. The rules below were committed before any return was computed. Each rule runs once, and each run counts as a trial.

## The claim

Buyers who want leverage pay to hold crypto through futures. A holder of the coin who is short the future collects that payment, with no exposure to the coin's price. The source is Schmeling, Schrimpf and Todorov, *Crypto carry* (BIS Working Paper 1087), published on 4 April 2023.

## The rules, fixed before the test

All returns are on capital, over three-month bills (DTB3). One unit of the coin needs 1.5 units of capital: 1 for the coin and 0.5 for margin. The margin earns nothing. The coin and the future have equal quantities.

| Trial | Instruments | Rule |
| --- | --- | --- |
| T1 | BTC and ETH, half each, short Deribit's perpetual | Always on, from May 2019 |
| T2 | The same | Decide each day at 00:00 UTC, each coin alone. Enter when the last 7 days' mean funding, a year, is above 1.5 times the bill rate plus 5%. Leave when it is below 1.5 times the bill rate |
| T3 | BTC, short CME's front future | Always on, from January 2018. Roll on the first session after the last Friday of the month |
| T4 | The same | At each roll, hold for the month when the new future's premium over the coin, a year, is above 1.5 times the bill rate plus 5%. Else hold bills |

- **Costs:** 90 bp for each fill of a coin (Coinbase's taker fee at the lowest tier, the harness's rate), and 5 bp for each fill of a future.
- **Lag:** a signal reads data to a close and trades at the next daily close.
- **Close:** the CME's settlement is at 15:00 in Chicago. The coin's price is Coinbase's at the same hour.
- **Measure:** the Sharpe ratio of daily returns, times the square root of the days in a year. The same on monthly returns is a check, because noise between the two prices reverses.
- **Out of sample:** the days after 4 April 2023.
- **What the test can't see:** the failure of a venue. So each result is also given less a charge of 3% of capital a year.

## What would refute it

The claim fails when the Sharpe ratio after the paper's date is not above 0. The goal fails when the Sharpe ratio is under 2.0 after costs, over the whole sample or after the paper's date.

## Result

**The claim fails, and so does the goal.** Each rule ran once, on 2026-12-27. The records end on 2026-12-04, the last bill rate in the store.

| Trial | Sharpe ratio, daily | Monthly | After the paper, daily | After the paper, monthly | Excess a year | Less 3% a year |
| --- | --- | --- | --- | --- | --- | --- |
| T1, perpetuals, always on | +0.82 | +0.46 | -1.34 | -0.51 | +1.4% | -0.94 |
| T2, perpetuals, gated | -0.86 | -0.49 | -2.93 | -2.10 | -1.3% | -2.81 |
| T3, CME, always on | -0.22 | -0.40 | -0.36 | -1.17 | -0.6% | -1.34 |
| T4, CME, gated | -0.14 | -0.20 | -0.83 | -1.42 | -0.3% | -1.66 |

- **The payment has shrunk.** T1 earned 11.0% over bills in 2021, and lost 2.0% in 2025 and 2.4% in 2026 to its date.
- **Bills now pay more.** The trade ties up 1.5 units of capital, and that capital earns the bill rate elsewhere.
- **Fees take the gated rules.** T2 changed its positions 124 times, at 95 bp a change.
- **One assumption is strict.** The margin earns nothing here, and some venues pay interest on it.

No unit goes in the registry from this screen. The four trials count if a later unit uses this source.
