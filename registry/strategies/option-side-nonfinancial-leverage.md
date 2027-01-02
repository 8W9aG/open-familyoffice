# Buy puts while households and firms build up debt, sell calls while they don't

Draw `draw-0102021628`: an explore draw for a quarterly strategy in the options market. This thesis is committed before any test.

## The claim

Let the debt of US households and firms choose the side of an option trade on the S&P 500. At the start of each quarter, read the Chicago Fed's nonfinancial leverage subindex. While its newest value is above its mean of the last 260 weekly values, hold `CBOE-PPUT`, the S&P 500 with a one-month 95% put bought each month. Otherwise hold `CBOE-BXMD`, the S&P 500 with a one-month 30-delta call sold each month. This earns a higher net Sharpe ratio than the two held in equal shares.

## The mechanism

- **Debt builds up before a crisis.** Brave and Butters (2012) find that above-average values of this subindex come before most US financial crises and recessions. It works best about two years ahead for a crisis.
- **The build-up is calm, so a put is cheap then.** Lenders compete, defaults are few and measured volatility is low. An option's price follows recent volatility more than it follows slow growth in debt. So a put bought in the build-up can cost less than the risk that it covers.
- **After the build-up, the insurance is dear.** When debt falls, investors remember the crisis and pay for protection. Then it pays to sell options rather than to buy them.
- **Who is on the other side.** In the build-up, it is the seller of puts who prices them from a calm year. After it, it is the investor who buys upside or cover at the prices that fear set.

Against it:

- **The warning is early.** Two years of bought puts cost much. Puts lose money on average, and the fall may come after the signal has turned.
- **A one-month 95% put covers a sudden fall only.** In a slow fall, each new put is struck lower, so the book loses up to 5% a month before its cover starts.
- **The two sides also differ in their exposure to stocks.** A sold call gives up part of a rise. So the rule can win or lose from the direction of stocks, and not from the price of options.
- **Few turns.** Debt moves in long cycles. The sample may hold fewer than ten of them, so one crisis can decide the result.
- **Neighbours failed.** Most of the registry's rules that choose an option side did not beat their two indices in equal shares.

## The sources

- **Brave, S. A. and Butters, R. A. (2012).** Detecting Early Signs of Financial Instability. [Chicago Fed Letter 305](https://www.chicagofed.org/publications/chicago-fed-letter/2012/december-305), December 2012. It scales the subindex over 1973 to 2012. It gives no last day of its data, so this page gives none. It tests crises and recessions, and no return on stocks or options. The step to options is this unit's own.
- **Chen, H., Joslin, S. and Ni, S. X. (2019).** Demand for Crash Insurance, Intermediary Constraints, and Risk Premia in Financial Markets. Reviewed in `docs/literature/review-4655.md`. It links dear index puts to constrained intermediaries, which is the state after a build-up.
- **Baron, M. and Xiong, W. (2017).** Credit Expansion and Neglected Crash Risk. I name it from memory and have not read it for this draw.

**Related units.** `vix-calls-tight-financial-conditions` reads the whole National Financial Conditions Index (NFCI) each week. That index rises in a crisis, and this subindex is meant to rise before one. `option-side-credit-spread`, `option-side-variance-premium` and `jobless-claims-option-side-weekly` choose between the same two holdings from other signals. This unit rests on another source and another measure, so it starts its own family.

**Hindsight.** This is not a blind test. I know that US households borrowed heavily from 2002 to 2007 and cut their debt for years after 2008. I know that stocks fell in 2000 to 2002, 2008, 2020 and 2022. I have read the summary lines of all the registry's units on Cboe indices. I have read no value of the subindex from before June 2026, and I have computed no return on this rule.

## What the dependency graph says

`CBOE-PPUT` and `CBOE-BXMD` have no report in `docs/tickers/`. The draw suggested no graph edge, and the graph does not hold the subindex. The thesis uses no edge.

## The exact rule

- **Tickers:** `CBOE-PPUT` and `CBOE-BXMD`. **Benchmark:** the two held in equal shares, the harness's default.
- **Rebalance:** quarterly.
- **Signal:** FRED's `NFCINONFINLEVERAGE`, weekly, as known at each decision.
- **Condition:** the newest value is above the mean of the last 260 weekly values, which is five years. Then all in `CBOE-PPUT`. Otherwise all in `CBOE-BXMD`.
- **Why a trailing mean and not zero:** the source compares the subindex with its average over the whole sample. No trader knew that average. Five years is about the length of a business cycle. This draw will try no other window.
- **Costs:** the registry's roll cost and spread of each index.
- **Sample:** from June 1986, when both indices start.

**The signal before November 2012 is revised data.** The Chicago Fed first published the subindex in November 2012, and it estimates the whole history again each week. So each value before then was computed later, with data that no trader had. Only the span after the source's date is a fair test.

## The result expected, and what refutes it

Expected: 5 to 15 switches in the whole sample, and a Sharpe ratio within 0.10 of that of equal shares. I expect no check on the excess over the benchmark to pass. The label may still be `candidate`, because both holdings earn from stocks, and stocks rose.

The thesis is refuted if any of these is true:

- The net Sharpe ratio is not above that of the two in equal shares.
- `CBOE-PPUT` does not earn more against `CBOE-BXMD` in the quarters when the rule holds it than in the other quarters.
- That gap is not above zero from 2013 on, where the signal is real-time. Then the result rests on revised values.
