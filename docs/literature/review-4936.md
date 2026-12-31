# The Halloween Indicator, “Sell in May and Go Away”: Another Puzzle

## Citation

Sven Bouman and Ben Jacobsen. American Economic Review 92(5), December 2002. [The Halloween Indicator, “Sell in May and Go Away”: Another Puzzle](https://www.thomas-renault.com/python/Bouman2002.pdf#page=1).

## Status

**used**. The project draws on this work in the application below.

## Read

On 2026-12-31, AI read the methods and tables 1 and 4. It also read the [2021 follow-up abstract](https://ideas.repec.org/a/eee/jimfin/v110y2021ics0261560620302242.html) by Cherry Zhang and Ben Jacobsen. It did not independently reproduce the calculations.

## Summary

**Claim.** Many stock markets earned more during November through April. Higher volatility alone does not explain that difference.

**Method.** The authors regress monthly local currency reinvestment returns on a winter indicator and check January separately. National histories differ.

**Findings.** The source reports the following results.

| Setting | Result |
| --- | --- |
| Main developed sample | January 1970 through August 1998. US series has 344 months |
| Markets with higher winter returns | 36 of 37. Twenty meet a 10% test |
| US monthly winter premium | 0.93 percentage points, t statistic 1.95. Adjusting for January gives t of 1.61 |
| US annualized winter / summer mean | 17.1% / 6.0% |
| US annualized winter / summer standard deviation | 14.0% / 16.4% |
| Later worldwide study | 62,962 observations. Winter advantage averages about four percentage points |

## Where the claims go beyond the evidence

**Inference.** The US estimate narrowly misses a conventional two-sided 5% threshold. National markets share shocks. The extended historical comparison does not isolate returns after publication.

## Use in this repo

**Connection.** Use 31 August 1998 for the original US sample endpoint. `registry/strategies/sell-calls-in-summer.md` depends on option premiums. Higher summer volatility can make writing calls more expensive to hedge.

**Test.** Compare covered and uncovered stock returns during identical summers after 2002. Use `registry/datasets/cboe-indices.yaml` for benchmark coverage. Match implied volatility with realized volatility and include spreads.
