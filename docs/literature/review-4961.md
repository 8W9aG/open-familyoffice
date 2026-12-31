# Risk and Return of Equity Index Collar Strategies

## Citation

Roni Israelov and Matthew Klein. Journal of Alternative Investments 19(1), 41–54, Summer 2016. [Risk and Return of Equity Index Collar Strategies](https://www.aqr.com/-/media/AQR/Documents/Journal-Articles/Risk-and-Return.pdf?sc_lang=en#page=3).

## Status

**used**. The project draws on this work in the application below.

## Read

An AI assistant read the PDF construction, performance and attribution discussion on 31 December 2026. It did not independently reproduce the calculations.

## Summary

**Claim.** Reducing equity exposure explains much of a collar’s lower risk. Buying expensive downside protection reduces returns.

**Method.** The Cboe collar buys three-month puts about 5% below spot and sells one-month calls about 10% above spot. The authors separate passive equity, volatility premium and timing.

**Findings.** The source reports the following results.

| Setting | Result |
| --- | --- |
| Exhibit 2, 1986–2014 | S&P 500 versus collar |
| Annual excess return | 7.3% versus 3.2% |
| Volatility | 15.7% versus 10.7% |
| Sharpe ratio | 0.47 versus 0.30 |
| Beta | 1.00 versus 0.62 |

## Where the claims go beyond the evidence

**Benchmark.** The collar pays net premium. A lower average Sharpe ratio alone cannot measure the utility of avoiding a specific loss. Conditional timing changes exposure.

## Use in this repo

**Connection.** `registry/strategies/collar-while-unemployment-rises.md` adds a release trigger. The unconditional comparison cannot validate the timing rule.

**Test.** Use the same stock allocation scaled to 0.62 beta with bills as a control. Compare conditional and unconditional protection after spreads on dates after December 2014. Use unemployment releases from `registry/datasets/fred.yaml`.
