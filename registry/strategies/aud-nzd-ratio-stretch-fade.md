# Fade a two-sigma stretch in the ratio of the Australian to the New Zealand dollar

Draw `draw-1226220915`: strategies, explore, FX, daily. The draw suggested CADUSD, CHFUSD, JPYUSD, USDCAD and USDCHF and the `yahoo-finance` dataset. This unit uses the dataset, and takes two other registered pairs from it, because no unit yet trades one currency against its closest neighbour.

## The claim

The Australian and New Zealand dollars move together. When their ratio is more than two standard deviations from its mean of the last year, it returns to that mean often enough to pay for the trade.

## The mechanism

The two economies are neighbours. They trade freely with each other, export commodities to the same Asian buyers, and attract the same carry investors. So most news moves both currencies against the US dollar at once, and that common part cancels in the ratio. What is left is the gap between two central banks' cycles, and flows into one currency and not the other. A gap between two cycles closes when the second bank follows the first. A flow stops.

The trade supplies liquidity to that flow. The loser is the investor who buys the stronger of the two after it has already run. The risk is a lasting change, such as a mining boom in one country only. Then the ratio does not come back, and the rolling mean moves to it at a loss.

That the pair is linked in this way is my argument, not a finding of the papers below, which are about US stocks.

## Sources

- **Gatev, Goetzmann and Rouwenhorst (2006),** "Pairs Trading: Performance of a Relative-Value Arbitrage Rule", *Review of Financial Studies* 19(3) ([review](../../docs/literature/pairs-trading.md)). It is the main source. The review gives 2002 as the end of the journal version's sample. The harness splits the backtest there.
- **Do and Faff (2010),** "Does Simple Pairs Trading Still Work?" ([review](../../docs/literature/simple-pairs-trading.md)). The rule's profit fell from 0.86% a month before 1989 to 0.24% after 2002, before costs. Most of the fall came from pairs that opened and never converged.

Both are reviewed already, so this unit opens no literature issue.

## What the dependency graph says

It is not used. `docs/tickers/` on `main` has no report for `AUDUSD` or `NZDUSD`, and the committed list of suggested edges is empty. The rule reads only the two prices, so the spec has no `edges`.

## The exact rule

- Tickers: AUDUSD and NZDUSD, daily, from Yahoo Finance. Each held pair earns or pays its short-rate gap (#1081).
- Each day, take the ratio R = AUDUSD / NZDUSD. Its z-score is over the last 252 bars, the source's 12 months of formation.
- When the z-score rises above 2, go short AUDUSD and long NZDUSD, each half of the book. When it falls below −2, take the reverse position.
- Close when the z-score is back at 0, the source's crossing of the two prices. Close also 126 bars after the last bar beyond two standard deviations, close to the source's six months of trading.
- Hold bills otherwise.
- One expression gives both legs. On AUDUSD the score reads 1 − R, and on NZDUSD R − 1, so the two z-scores are exact opposites.
- One set of values, all from the source: `formation: 252`, `open: 2`, `close: 0`, `hold: 126`. None is searched.

The rule differs from the source in three ways. The pair is chosen by economics and not by distance. The mean and deviation roll each day, and do not stay fixed from the formation period. The 126 bars count from the last extreme bar, and not from the start of a trading period.

The benchmark is cash, because the two legs offset each other's dollar exposure.

## The result expected, and what refutes it

I expect a few trades a year, a small positive return before costs, and a Sharpe ratio over bills between 0 and 0.3. Costs should matter less than for `fx-majors-weekly-reversal`, which traded each week. The evidence is one pair, so few independent trades support any answer.

The thesis is refuted if the Sharpe ratio over bills is at or below 0 after costs, or if the verdict is `rejected`. If the mean excess after 2002 is not above 0, the source's edge did not carry over to this pair.
