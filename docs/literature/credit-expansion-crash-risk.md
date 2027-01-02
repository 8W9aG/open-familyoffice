# Credit Expansion and Neglected Crash Risk

## Citation

Matthew Baron (Cornell) and Wei Xiong (Princeton, Chinese University of Hong Kong, Shenzhen, and NBER). [Credit Expansion and Neglected Crash Risk](https://doi.org/10.1093/qje/qjx004). *The Quarterly Journal of Economics* 132(2), May 2017, 713–764.
Baron reports compensation from the Federal Reserve Board and the New York Fed in the [NBER working paper](https://www.nber.org/papers/w22695).

## Status

**used**. The paper motivates the credit warning in draw `draw-0102021628`. It leaves the price of protection open.

## Read

On 2027-01-02, an AI assistant read the [journal PDF](https://www.princeton.edu/~wxiong/papers/CreditExpansion.pdf) with a second AI reader.
We checked the abstract, sections I–V and tables III–VI in the source text.
We also checked sections I–II and table III of the [online appendix](https://bpb-us-e1.wpmucdn.com/blogs.cornell.edu/dist/2/6843/files/2016/10/online-appendix-Baron-Xiong-QJE-final-2mrjm35.pdf).
We used no summaries for estimates. We did not check every appendix test or find a replication package.

## Summary

Rapid growth in bank credit predicts more crashes and lower average stock returns. The authors infer that bank shareholders underestimate the danger.

The sample covers 20 developed economies from 1920 to 2012. The authors combine BIS and Schularick–Taylor credit histories with stock indices from sources including Global Financial Data.
They track the three-year change in bank credit to households and private nonfinancial firms as a share of GDP.

A crash occurs if any quarter in the forecast window has a log total return below −0.30 after subtracting the three-month interest rate.
Probit models estimate crash probabilities. Regressions with country fixed effects estimate cumulative log excess returns over nonoverlapping windows.
The authors account for dependence by country and time.

Each row below shows what one extra standard deviation of credit growth predicts without additional controls.
The bank sample has 957, 480 and 316 observations at the three horizons.

| Outcome and source | One year | Two years | Three years |
| --- | ---: | ---: | ---: |
| Bank crash probability, percentage points (III) | +2.7 | +3.3 | +5.4 |
| Bank log excess return (IV) | −0.032 | −0.060 | −0.114 |
| Nonfinancial crash probability, percentage points (appendix III A) | +1.9 | +3.3 | +4.1 |
| Nonfinancial log excess return (appendix III B) | −0.020 | −0.033 | −0.068 |

**Whole market.** The authors report almost the same results for the broad index as for nonfinancial stocks (appendix II, page 4).
They show nonfinancial stocks separately to rule out banks driving the result. The appendix gives no separate broad index coefficients in table III.

**Extreme expansions.** Table V compares credit growth with each country's own past.
Above the 95th percentile, the mean three-year bank log excess return was −0.373 across 19 observations (t = −2.52 against zero).
Table VI finds a stronger negative relation when bank dividend yields are low.

## Where the claims go beyond the evidence

- **Investor beliefs.** Shareholders might accept more risk during a boom. The authors acknowledge this alternative. Returns alone cannot distinguish that choice from optimism.
- **Option prices.** Footnote 17 explains that most countries have short option histories. The authors measure crashes directly. They never test whether option premiums cover future losses.
- **Timing.** The authors examined several lags before choosing three years (footnote 5). The small sample above the threshold limits precision even with thresholds that use only past data.

## Use in this repo

- **Different warning.** The [strategy](../../registry/strategies/option-side-nonfinancial-leverage.md) compares the Chicago Fed's US nonfinancial leverage index with its five-year mean each quarter. The paper gives a reason to watch credit but does not test that trigger.
- **Different payoff.** Three monthly losses of 4% can leave each new 5% out-of-the-money put worthless. A crash years later cannot repay an expired put. The rule buys puts above the threshold and sells calls otherwise. The calls also limit gains in rising markets.
- **Existing test.** From 1986 to 2026 the rule earned a Sharpe ratio of 0.506 against 0.507 for equal shares. From 2013, with real-time data, the daily put-minus-call return gap was 0.4 basis points lower in put quarters. The 90% interval ran from −3.6 to +2.9 basis points. Keep the verdict. A direct pricing test would need historical option quotes and payouts for the same strikes and maturities.
