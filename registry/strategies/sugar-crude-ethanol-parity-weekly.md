# Sugar futures back to their usual price against crude oil

Draw `draw-0102095013`: an explore draw for a weekly strategy in the futures market. This thesis was written before any test.

## In brief

- **Claim:** Sugar futures return to their usual price against crude oil, because Brazilian mills switch between sugar and ethanol.
- **Rule:** Each week, hold SB long after crude's price over sugar's stretches above its one-year mean, short after the mirror case, else bills.
- **Result:** Return −3.4% a year against bills' +1.8% from 2001 to 2026, Sharpe −0.19, with a drawdown of 85%; rejected.

## The claim

When sugar is cheap against crude oil by the standard of the last year, sugar futures rise in the weeks after. When sugar is dear against crude, they fall. So a rule that holds `SB` long from a stretch of crude over sugar to its return to the mean, and short in the mirror case, earns more than bills after costs.

## The mechanism

A Brazilian cane mill can make sugar or ethanol from the same cane, and it changes the mix toward the one that pays more. Ethanol competes with petrol at the pump, so its price follows petrol, and petrol follows crude.

- **Crude dear against sugar.** Ethanol pays better. Mills make less sugar, and the sugar price rises until the two pay the same.
- **Crude cheap against sugar.** Ethanol pays worse. Mills make more sugar, and the sugar price falls.

Brazil exports more sugar than any other country, so its mix moves the world price. The adjustment is slow for two reasons. A mill changes its mix over weeks of crushing, and it has often sold part of its sugar ahead. The sugar futures price should hold this at once if its traders read the oil price. The rule earns money only if they do not, or if they need to be paid to hold sugar against the trend of the day.

Who loses: a trader who sells sugar because it has fallen, and does not read what ethanol pays.

There are strong arguments against the claim:

- Crude is public each second, so the price of sugar may already hold it.
- Petrol in Brazil did not always follow crude. The state's oil company, Petrobras, held petrol prices down for years. As I recall, it followed import prices from October 2016 to May 2023. I read no source for these dates in this run.
- India, Thailand and the European Union also move the sugar price, for reasons that are not oil.
- Crude can close the gap by falling. Then the rule closes its position with no gain.

## The sources

This unattended run read no outside source (#1528). `docs/literature/` has no page on sugar or ethanol. So the thesis rests on the mechanism only. The spec sets no `source`, and the whole backtest is one sample.

The form of the rule is that of [Pairs trading](../../docs/literature/pairs-trading.md): open at a stretch, and close at the return to the mean. This rule trades one leg only, because the mechanism moves sugar and not crude.

These units are near this one:

- `natgas-catches-up-with-crude` held natural gas by its gap to crude, and was rejected. Its link was the switch of fuels by buyers. This link is the switch of products by a producer, in another market.
- `dba-follows-energy-half-year` held a farm fund after energy rose, and was rejected. It read the trend of energy, not a relative price.
- `cotton-follows-crude-quarter` held cotton after crude rose, and was rejected. It also read a trend only.
- `brl-leads-coffee-sugar-weekly` held sugar and coffee by the real's last week. Its costs took the whole book, so this rule trades only at a stretch and at its return.

None of these holds sugar by its price against oil, so this is a new family.

## What the dependency graph says

`docs/tickers/SB.md` (read through 2026-12-11) finds no usable edge for `SB` in the latest build. `registry/graphs/suggested-edges.json` has no edge from crude to sugar. The thesis uses no edge. The report also says that fast rules on sugar die of costs. I read that before I chose the rule, so the slow form of the rule carries that hindsight. The report has no idea that reads oil.

## The exact rule

- Ticker: `SB` (sugar No. 11, ICE), Yahoo's continuous front month, back-adjusted by ratio at each roll (#2836).
- Signal: FRED's `DCOILWTICO`, the spot price of WTI crude, as known at each bar. It is read and never held. The rule takes the median of its last 5 values, so that the negative price of 20 April 2020 does not enter the ratio.
- Ratio: that median over the close of `SB`.
- Stretch: the z-score of the ratio over the last 252 daily bars, about one year, which holds one whole crop.
- Long `SB` from a z-score above +1 to its return to 0. Short `SB` from a z-score below −1 to its return to 0. A side also closes after 252 bars with no new stretch. Otherwise bills.
- Sizing: one position, scaled down to a volatility of 20% a year over the last 63 bars. It is never scaled above the whole book. A held position stays while its target is within 25% of it.
- Horizon: weekly.
- Benchmark: three-month Treasury bills (cash), because the rule can be long or short.
- No value is tuned. Each was chosen before the test.

## The result expected, and what refutes it

- **Expected:** a net Sharpe ratio above zero, and a better result from October 2016 to May 2023 than outside those dates.
- **Refuted:** a net Sharpe ratio at or below zero, or a rule that fails the deflated Sharpe ratio. If the rule earns money but no more in October 2016 to May 2023 than outside, then the mechanism is refuted even if the rule passes.

## The test

`uv run python scripts/backtest.py sugar-crude-ethanol-parity-weekly` ran the spec from 2001-05-08 to 2026-12-30 (6,433 daily periods, rebalanced weekly). It is the first trial of its family. A second run, after the `wanted` entries went into the spec, changed no value of the rule.

## The result

The verdict is **rejected**. Net of costs and before UK tax, the rule lost 3.4% a year, against a gain of 1.8% a year on bills. Its volatility was 18.6%, its Sharpe ratio −0.19 and its largest drawdown 85%.

- **The deflated Sharpe ratio** is 0.170 over 1 trial, against the level of 0.95. StepM does not reject a zero alpha.
- **The timing is no better than chance.** The rule held a position in 79% of the periods. The exposure null puts it at its 16th percentile (p = 0.84).
- **Costs are not the whole cause.** They took 313% of the Sharpe ratio before costs, so that ratio was about +0.09. That is too small to prove anything over 25 years.
- **Both sides lost.** The record keeps only the gross exposure, so I found each position's side by comparing its returns with the returns of `SB`. The 21 long positions lost 36% of capital in total over bills, and the 16 short ones lost 46%. Both are sums of daily returns, not compounded.

The thesis fixed one split before the test. Each row is the return over bills, net of costs, with the standard error of the Sharpe ratio:

| Span | Periods | A year | Sharpe ratio |
| --- | ---: | ---: | ---: |
| October 2016 to May 2023 | 1,674 | −3.9% | −0.21 ± 0.39 |
| All other dates | 4,759 | −3.5% | −0.19 ± 0.23 |

## Did the thesis hold?

**No.** The net Sharpe ratio is below zero and the rule fails the deflated Sharpe ratio, and each of these refutes it. The split does not help the mechanism either. The rule lost about as much when Brazil's petrol followed the world price as at other times.

The mills can still switch between sugar and ethanol. The result says only that the gap between crude and sugar does not tell a trader when to hold sugar. The price may hold the oil news already, or the gap may close because crude moves.

## What the unit had to do without

- **The price of ethanol.** The mill compares sugar with ethanol, and the rule reads crude in place of it. Tax, the exchange rate and the price policy of Petrobras all stand between the two.
- **A source.** This unattended run read no outside paper. The one-year window, the stretch of 1 and the dates of the split are this test's own choices, and the dates come from memory.
- **A quoted spread.** The harness estimates the cost of `SB` from daily ranges, which is probably more than the real spread (#1659).
- **A like-for-like ratio.** Crude is a spot price, and `SB` is back-adjusted, so the ratio drifts with sugar's roll yield. The z-score takes out most of that drift over one year, but not all.

## Datasets that would help

Two entries are under `wanted` in the spec: a weekly price of Brazilian ethanol, and quotes with single contracts for `SB`.

## Literature issues

None. The thesis cites only Gatev, Goetzmann and Rouwenhorst (2006), which `docs/literature/` already reviews.
