# Volatility-of-Volatility Risk

## Citation

Darien Huang, Christian Schlag, Ivan Shaliastovich and Julian Thimme. Journal of Financial and Quantitative Analysis 54(6), 2423–2452, December 2019. Online 5 November 2018. [Volatility-of-Volatility Risk](https://www.cambridge.org/core/journals/journal-of-financial-and-quantitative-analysis/article/abs/volatilityofvolatility-risk/9D8ABBDE874D8259A5176FA455C674B7).

## Status

**used**. The project draws on this work in the application below.

## Read

An AI assistant read the journal abstract and [September 2014 draft](https://citeseerx.ist.psu.edu/document?doi=4f6577633f83bfb4a1fa3422812a4e01062b6c46&repid=rep1&type=pdf) by Huang and Shaliastovich. It lacked final tables on 31 December 2026. It did not independently reproduce the calculations.

## Summary

**Claim.** Option prices contain a volatility risk dimension beyond the level of VIX.

**Method.** The authors infer volatility and its variability from option prices through VIX and VVIX. They study delta-hedged index and VIX option payoffs.

**Findings.** The source reports the following results.

| Setting | Result |
| --- | --- |
| Published abstract | Higher VIX and VVIX predict lower delta-hedged payoffs |
| Earlier draft figure 1 | February 2006 to June 2013. Average VIX about 24% and VVIX about 87% |
| Draft call losses relative to index level | 0.57% for in-the-money calls to 1.41% for out-of-the-money calls |

## Where the claims go beyond the evidence

**Version and hedge.** The draft cannot certify the final sample endpoint or net bid and ask costs. Unhedged calls retain directional exposure. Realized variability of VIX differs from implied VVIX.

## Use in this repo

**Connection.** `registry/strategies/vix-calls-when-vix-is-steady.md` uses historical VIX variation. The paper gives no direct test of a VXTH overlay.

**Test.** Check VVIX coverage in `registry/datasets/cboe-indices.yaml`. Compare implied and realized signals after publication. Evaluate unhedged and hedged calls separately at executable quotes. Leave the final sample date unresolved under #1342.
