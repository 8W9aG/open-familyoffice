# Do Prediction Markets Produce Well-Calibrated Probability Forecasts?

**Citation.** Lionel Page (Queensland University of Technology) and Robert T. Clemen (Duke University). "Do Prediction Markets Produce Well-Calibrated Probability Forecasts?" *The Economic Journal* 123(568), May 2013, pp. 491–513. [doi.org/10.1111/j.1468-0297.2012.02561.x](https://doi.org/10.1111/j.1468-0297.2012.02561.x). Submitted January 2011, accepted February 2012. The data are Intrade transactions, and the paper doesn't say how to get them. No code, and no funding or conflicts statement.

**Status.** **Planned.** #109 scores a strategy's probabilities against the market's, #8 holds the metrics and #9 the costs. This paper shows that a prediction market's prices are biased as probabilities, more so far from resolution. No code in the repo uses it yet.

**Read.** Read on 2026-11-27 from the published PDF on Clemen's Duke page ([people.duke.edu](https://people.duke.edu/~clemen/bio/Published%20Papers/45.PredictionMarkets-Page&Clemen-EJ-2013.pdf)), 23 pages. A subagent extracted the text with `pdftotext` and read all of it. It read the equations, Figure 6 and Table 2 as page images. I checked Table 2 on the image myself. Nobody saw Figures 2 to 5 or 7 beyond the text that describes them.

## Summary

**Claim.** A prediction market's price is a biased probability when the event is far off. Traders with a preference for the present won't lock up money for months, and that hits favourites more, because their contracts cost more. So favourites are underpriced and longshots overpriced, and the bias grows with the time to expiration. Near expiration the prices are close to calibrated.

**Method.**

- **The model.** Risk-neutral traders with different beliefs, a budget and a discount factor β > 1. There is no interest on money committed to a contract. A trader buys only if their belief exceeds pβ, and sells only if it is below 1 − (1 − p)β. In between, they don't trade. The no-trade region is larger on the expensive side, which pushes prices toward 50%.
- **The data.** 1,787 binary contracts in 597 groups ("competitions") on Intrade, sports, politics and other events, starting from August 2002 to February 2007. 512,612 transactions, in markets lasting about a month or more.
- **Calibration.** A local linear regression of outcomes on prices, with a bootstrap over competitions, and 10 prices drawn from each competition. Then a two-parameter curve fitted by maximum pseudo-likelihood, with one parameter linear in the time left to expiration.
- **Trading.** Two rules trained on markets that started before January 2005, tested on later markets: buy favourites and sell longshots.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| All contracts | outcome frequency at price 0.20, at 0.80 | 15.3%, 87.4% |
| Political contracts | the same | 10.9%, 92.8% |
| Fitted curvature γ (1 = no bias), constant only | estimate | 0.80 |
| The same, with time to expiration | coefficient on time left | −0.001 (significant at 5%) |
| The same, with sport and politics | coefficient on politics | −0.33 |
| Volume per transaction, total volume | effect on calibration | not significant |
| Strategy A, test period, no discounting | average return | 5.25% |
| Strategy B, the same | average return | 9.55% |
| Strategy A, 10% discount rate | average return | 2.47% |
| Strategy A at 15%, strategy B at 25% | average return | about zero |

The model's limit is easy to check. With a 5% yearly rate and a year to expiry, β = 1.05. No one buys above 1/β ≈ 0.95, and no one sells below about 0.05. The paper states the same bounds.

## Where the claims go beyond the evidence

**The horizon effect rests on one coefficient.** The paper never states the size of the bias at each horizon in numbers. The evidence is the shape of Figure 6, and a coefficient of −0.001 on the curvature, with no units and no interval, significant at 5%.

**The returns have no costs and no errors.** The trading returns ignore Intrade's fees and the bid–ask spread, and use transaction prices. The paper gives no trade counts, intervals or tests for them.

**Information isn't ruled out.** The paper says calibration improves near expiry "without appealing to information effects". Its model fits the data, but nothing in the study excludes the simpler reading: prices improve as news arrives.

**The model fails at the extremes.** The authors note that it predicts no trading near 0 and 1, where real prices were well calibrated.

**Errors and inconsistencies.**

- The text says the crossing-point parameter is "not significantly different from 1". Table 2 prints it as 0.94 with two stars, and its footnote says the stars test against one.
- Table 2 gives "N prices 512,612", but the estimation uses 10 prices from each competition, about 6,000.
- The text splits time to expiration at 100 days. Figure 6 shows four horizon groups.
- The parameter is δ in the equations, μ in Table 2 and "d" in the text. Table 2 prints the volume effects as "> 0.01", where the text calls them insignificant.

**Credit.** The authors cluster their bootstrap by competition, because contracts within a race aren't independent. They train their rules on the first half and test on the second. They state the model's failure at the extremes, and that their strategies are simple.

## Use in this repo

**A market price is not a calibrated probability.** For contracts months from resolution, the favourite is underpriced and the longshot overpriced. The proper-score comparison of #109 should use the market's price as a reference, with this bias in mind. The comparison should be made by time to resolution, not pooled.

**Charge for the capital.** Money locked in a contract until resolution earns nothing on most venues. The cost model (#9) should charge each position its cost of capital over the holding period. The paper's own edge vanished at a 15% to 25% discount rate.

**Report by time to resolution.** The harness (#87) should report a prediction-market strategy's returns and calibration by how far each bet was from resolution. A strategy that only wins on long-dated favourites may only be collecting this bias.

**Fees and spreads decide it.** The paper ignores both. A strategy built on this bias should be tested with each venue's fees and spreads. The test should also include any interest the venue pays on balances.

**A question for the maintainer.** Which cost of capital should the cost model use for money locked in prediction-market contracts: the risk-free rate, or a higher hurdle rate?
