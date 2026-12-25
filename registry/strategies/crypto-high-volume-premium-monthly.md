# The four coins with the most unusual volume last week, monthly

Draw `draw-1224173209`: an explore draw for a monthly strategy in the crypto market. The thesis below was committed before any test.

## In brief

- **Claim:** Among the coins Coinbase listed by 2019, those with unusually high volume last week earn more next month than the average coin.
- **Rule:** At the start of each month, hold in equal shares the four of 14 coins with the highest 7-day over 70-day mean volume, long only.
- **Result:** Sharpe +0.46 against buy and hold's +0.79 and 1/N's +0.67 from 2015 to 2026, with a drawdown of 99% against 92% and 94%; rejected.

## The claim

Among the coins that Coinbase listed by 2019, the coins that traded the most in the last week, against their own volume of the last ten weeks, earn more over the next month than the average coin.

## The mechanism

Gervais, Kaniel and Mingelgrin (2001) call this the high-volume return premium in stocks. A burst of volume makes an asset visible. More people then consider it, and few of them can sell it short, so the new interest is mostly buying. The price rises over the following weeks as they arrive. Those who lose are the holders who sell into the first wave, and the late buyers after the premium is gone.

Coins should suit this mechanism. Retail traders choose among many coins, a short sale is hard on a US spot venue, and no accounts anchor the price. Da, Engelberg and Gao (2011) find a similar push from attention in stocks: a jump in searches predicts a higher price for two weeks, and then a partial reversal (`docs/literature/in-search-of-attention.md`). So a month may already be too long.

Two results in this registry argue against the thesis. `crypto-max-momentum-monthly` holds the four coins with the biggest one-day jump of the last month. It is rejected, with a Sharpe ratio below that of 1/N. `crypto-attention-weekly` holds bitcoin and ether after a rise in their Wikipedia views, and it is rejected too. A coin with unusual volume has often just jumped, so this rule may hold many of the same coins. It differs in one way: volume also rises in a fall, and the score doesn't read the price.

## The sources

- **Main source:** Gervais, Kaniel and Mingelgrin (2001), "The High-Volume Return Premium", *Journal of Finance* 56(3). No page in `docs/literature/` covers it, and this unattended run can't read it. So its claim and its design are given here from memory: a stock's volume of a day or a week is ranked against its own volume of about the ten weeks to that point, and the position is held for up to 20 trading days. The spec gives the year of publication and no sample end.
- `docs/literature/in-search-of-attention.md`: attention pushes prices up for about two weeks.
- `docs/literature/crypto-risk-factors.md`: it warns that reported volume is mostly fake on unregulated exchanges, and that a strategy here shouldn't rank coins on it. This rule reads only the trades on Coinbase Exchange, a regulated venue. It also compares each coin with itself, so a constant share of false volume would cancel.

## What the dependency graph says

The thesis uses no edge. The committed graph has no usable edge from a coin's volume to its return, and the rule rests on the source above.

## The exact rule

- **Universe:** the 14 coins of the `crypto-coinbase` basket, delisted ones too.
- **Score:** the mean of the coins traded a day over the last 7 daily bars, over the mean over the last 70 daily bars. The volume is in coins, not dollars, so a rise in price alone doesn't raise the score.
- **Holding:** at the start of each month, hold in equal shares, long only, the four coins with the highest score. Until more than four coins can be ranked, hold every coin that can.
- **Parameters:** `recent: 7`, `usual: 70`, `top: 4`. The windows are the source's week and ten weeks, on a market that trades seven days a week. The four holdings are those of the sibling units. None is tuned, and one set is tried.
- **Benchmark:** 1/N of the listed coins, as for the sibling units.

## The result expected, and what refutes it

Expected: a Sharpe ratio net of costs above that of 1/N, with a drawdown as deep as that of 1/N or deeper, because the rule always holds coins.

Refuted: a Sharpe ratio at or below that of 1/N, or a verdict of rejected. The turnover will be high, since last week's volume says little about next month's. So a premium that exists before costs may not survive fees of 0.9% a side.

## The result

The harness ran the spec from 2 October 2015 to 23 December 2026 (`backtests/crypto-high-volume-premium-monthly.json`). It charged Coinbase's fees, range-estimated spreads and price impact. The figures are net of costs and before UK tax. The verdict is **rejected**.

| | The rule | Buy and hold of the 14 coins | 1/N, reset monthly |
| --- | --- | --- | --- |
| Return a year | +5.1% | +35.9% | +22.8% |
| Sharpe ratio | +0.48 | +0.80 | +0.67 |
| Maximum drawdown | -99.3% | -92.3% | -93.8% |

- The deflated Sharpe ratio is 0.947 over one trial, just under the level of 0.95. That says little about the rule: its beta to the benchmark is 0.97, so it is the coin market with less return.
- After costs and tax, its monthly Sharpe ratio is 0.07 below the benchmark's. StepM does not reject a zero alpha.
- Costs took 39% of its Sharpe ratio before costs.

**The thesis is refuted.** The Sharpe ratio is below that of 1/N, and the verdict is rejected.

**Costs are not the whole reason.** After the test, I read the closes and volumes that the harness used, with no costs, at the 89 month ends from July 2019 to November 2026 with at least eight coins to rank. This is a description, not a second trial.

| Coins, by unusual volume | Mean return, next month |
| --- | --- |
| The top four | +1.8% |
| The bottom four | +2.4% |
| All | +2.9% |

- The top four lagged the average coin by 1.1 points a month (t of -0.8), and beat it in 45% of months. The mean rank correlation between the score and the next month's return is -0.01 (t of -0.1). So the score shows no information, with either sign.
- On average 2.8 of the four names changed each month. The rule paid for that turnover and got nothing for it.
- The mechanism's one clear weakness showed. In 82% of months, the top four had also risen more than the average coin in the week before. So the rule mostly bought coins after a rise. Its names overlapped little with those of `crypto-max-momentum-monthly`: 1.7 of four on average.

**After the source.** The whole run falls after the publication in 2001, so the check adds nothing to the figures above.

**On the dependency graph.** The thesis says that the graph has no usable edge from a coin's volume. The more exact statement is that the graph can't say: its only coins are bitcoin and ether, on Yahoo's prices.

## What it had to do without

- **The source's text.** The design is from memory, and #4152 asks for the review that would check it.
- **A broad cross-section.** Stocks give the source thousands of names. Here there are 14, and fewer than eight before 2019, so the top four were then most of the market.
- **A list free of hindsight.** The 14 coins were chosen after the start of the run (#3684).
- **Volume on other venues.** A burst on Coinbase can be a move of trading between venues. `crypto-volumes-all-venues` is recorded under `wanted` in the YAML.
- **A shorter hold.** A push from attention may last only days. This test can't show that, and a weekly rule would pay about four times as often at 0.9% a side.

## Literature issues opened

- Issue #4152: Gervais, Kaniel and Mingelgrin (2001), the high-volume return premium.

## Note, 2026-12-25: a purchase spends only the cash that the bar has

When the volume cap cut a sale, the purchase beside it still filled in full. So the run held more than its limit. Now the purchase waits for the sale (#4243). The rerun at the record's time also uses the units that remain after each cost (#4000). The Sharpe ratio goes from +0.48 to +0.46, and the largest drawdown stays at 99.3%. The verdict stays *rejected*. The text above keeps the figures of the earlier run.
