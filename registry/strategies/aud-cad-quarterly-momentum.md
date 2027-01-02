# Follow the stronger commodity currency for a quarter

Draw `draw-0102040953` explores quarterly FX.

## In brief

- **Claim:** The stronger of two commodity currencies keeps its lead for another quarter.
- **Rule:** Each quarter buy the 63-weekday winner between AUD and CAD and short the loser in equal dollar amounts.
- **Result:** −0.18% a year against bills' +1.67% from 2006 to 2026, with Sharpe −0.43 and a 25.5% drawdown; rejected.

## Claim and mechanism

The Australian and Canadian dollars share exposure to world demand, but
their exporters sell different goods. If a shift in relative export prices
persists, exporters may convert receipts over several quarters. Dealers
who take the other side and bet on a quick reversal could lose to a trader
who follows the stronger currency. Matching dollar notionals limits the
effect of a broad move in the US dollar.

## Evidence and rule

[Menkhoff, Sarno, Schmeling and Schrimpf](https://www.bis.org/publications/working-paper-366-currency-momentum-strategies)
published their working paper on 13 December 2011. Their monthly sample
ends in January 2010. I use calendar month-end for the split. I borrow
the winner against loser comparison but use just two commodity currencies,
spot performance and quarterly trading in place of the broad excess-return sort.

Section 4 of both ticker reports gives no usable incoming graph edge.
At 21 days, daily return autocorrelation is +0.001 for CADUSD and +0.007
for AUDUSD. Neither establishes relative persistence. The rule uses no graph signal.

At each quarter's start rank AUDUSD and CADUSD by the last 63 weekday
bars' simple spot return. Buy the higher and short the lower for the
quarter, half the book on each side. Include carry and trading costs.
I expect annualized return above US bills both overall and after the
paper's sample. A shortfall in either period refutes the claim.

## Test and result

The harness tested 5,264 daily periods from 3 October 2006 through
30 December 2026. The verdict was **rejected**. The deflated Sharpe
score was 0.027 against a threshold of 0.95 for one trial. The strategy
lost 3.59% in total while bills gained 39.92%.

The early lead disappeared. Average daily excess return fell from
+0.43 basis points in the first 863 periods to −0.89 in the 4,401
periods after January 2010. The rule failed both parts of the claim.

The test uses monthly interbank rate gaps to approximate carry.
Quarterly forward quotes would measure roll costs more directly.
Two liquid currencies cannot represent the paper's broad sort.
The [existing literature review](../../docs/literature/currency-momentum.md)
covers the source, so no new issue was needed.
