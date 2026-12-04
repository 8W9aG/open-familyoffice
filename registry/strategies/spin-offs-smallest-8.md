# The eight smallest spin-offs

Draw `draw-1204142317`: a revision draw for a monthly strategy in the equities market, revising `spin-offs`. This thesis is committed before any test.

## The claim

Greenblatt's forced-selling story says that the spin-off premium is largest where the forced selling is largest: in small spincos, which institutions and index funds sell because the spincos are too small for them to hold. So of the spincos that `spin-offs` holds, the eight with the lowest market value earn more than the rest, and more than the whole family.

## What failed before

The family has two members, and both are labelled *candidate*. With the 22 delisted spincos added (#970, #1352), neither passes StepM: neither has alpha against zero at a family-wise error of 10%.

- `spin-offs` holds every spinco from 30 to 1,095 days after its distribution, in equal shares. It earns 11.4% a year against 1/N's 11.8%, at a Sharpe ratio of 0.45 against 0.53. Its loading on the market is 0.98, and on SMB 0.53. Its Carhart alpha is 4.0% a year, with a standard error of 4.1%.
- `spin-offs-capped-2y` holds each spinco from 60 to 730 days, capped at 20%. It earns 9.7% a year, and it fails `excess after costs and tax`.

So the family's return is mostly the market and small-stock beta. Neither member chose spincos by the mechanism that the sources give. Both held every spinco in the window. `docs/literature/spinoff-returns.md` names the signal that a rule can date for Greenblatt's story: a spinco that is small. This revision tests that signal, and changes nothing else in `spin-offs`'s rule.

## The mechanism

A holder of the parent gets spinco shares that it did not choose. An index fund must sell a spinco that is not in its index. A fund with a minimum market value must sell a spinco below it. These holders sell whatever the price, so the price falls below its value. The sellers lose to the buyer. The smaller the spinco, the more of its holders must sell, and the fewer analysts and funds buy it. So the mispricing is largest, and lasts longest, in the smallest spincos.

Cusatis, Miles and Woolridge (1993) give the other story: the excess comes from the spincos that bidders take over. Their section 3.2 regression finds size and relative size not significant, in 146 spin-offs to 1988. So that source predicts no gain from this rule.

## The sources

- Greenblatt, J. (1997). *You Can Be a Stock Market Genius*, chapter 3 (reviewed in `docs/literature/stock-market-genius.md`). Institutions sell a spinco that is too small or outside their index. Chapter 2 holds "six or eight stocks". The book states no sample end. It was published in 1997. All of this test's data is after 1997, so all of it is out of sample.
- Cusatis, P. J., Miles, J. A. and Woolridge, J. R. (1993). Restructuring through spinoffs: The stock market evidence. *Journal of Financial Economics* 33(3), 293–311 (reviewed in `docs/literature/spinoff-returns.md`). Its sample ends in 1988, and it was published in 1993. It found size not significant.

## The exact rule

- Tickers: the same 92 spincos as `spin-offs`. Each gets a `sec-xbrl` source with its CIK, which its ticker id gives.
- Datasets: `sec-edgar` / `spin-offs`.
- Horizon: `monthly`.
- Parameters: `entry_days: 30`, `exit_days: 1095`, `one: 1`, `holdings: 8`.
- Condition (`when`): `since(distribution) >= entry_days and since(distribution) <= exit_days`, as in `spin-offs`.
- Score: `1 / (price × shares outstanding)`, as `ratio(ratio(one, price), filed(shares_outstanding))`. That is 1 over the market value, so the highest score is the smallest spinco. Shares outstanding is the `dei:EntityCommonStockSharesOutstanding` value on the cover of the spinco's last 10-K or 10-Q, as filed by then.
- Sizing: `weights: equal`, `side: long`, `top: holdings`. It holds the eight smallest qualifying spincos in equal shares. When fewer than eight qualify, it holds all of them in equal shares, as `spin-offs` does. When none qualify, the capital earns the bill rate.
- A spinco is not held until its first 10-K or 10-Q with a share count. That is usually its first 10-Q, one to three months after the distribution.
- Benchmark: the default, buy-and-hold and 1/N of the 92 spincos.

## The result expected, and what refutes it

Expected: a higher Sharpe ratio than `spin-offs` (0.45) and 1/N (0.53), a positive mean excess after costs and tax, and a higher loading on SMB with a Carhart alpha above `spin-offs`'s 4.0% a year. The forced-selling story holds if the eight smallest beat the family.

Refuted: if the Sharpe ratio is at or below `spin-offs`'s 0.45, or if the mean excess after costs and tax is at or below zero. A higher return with no rise in alpha refutes the mechanism but not the return: it would be the small-stock premium, not forced selling.
