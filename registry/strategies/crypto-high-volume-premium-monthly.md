# The four coins with the most unusual volume last week, monthly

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
