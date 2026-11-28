# Liquidity in the Foreign Exchange Market

**Citation.** Loriano Mancini (Swiss Finance Institute and EPFL), Angelo Ranaldo (Swiss National Bank) and Jan Wrampelmeyer (Swiss Finance Institute and UBS). "Liquidity in the Foreign Exchange Market: Measurement, Commonality, and Risk Premiums". *The Journal of Finance* 68(5), 2013, pp. 1805–1841. [doi.org/10.1111/jofi.12053](https://doi.org/10.1111/jofi.12053). The journal version is closed. Open versions: [Swiss National Bank Working Paper 2010-03](https://www.snb.ch/en/publications/research/working-papers/2010/working_paper_2010_03), and the revision of 16 December 2011 on the [AEA's site](https://aeaweb.org/conference/2012/retrieve.php?pdfid=585). The Swiss National Science Foundation (NCCR FINRISK) funded the work. The data, from EBS, came "through the Swiss National Bank". The views "are those of the authors and not necessarily those of the Swiss National Bank or UBS". No code or data are shared.

**Status.** **Planned.** The cost model (#9) has no FX venue, and this paper gives FX costs by currency pair and in a crisis. A carry strategy (`carry.md`, #206) needs both. No code in the repo uses it.

**Read.** Read on 2026-11-28. The revision of 16 December 2011 thanks the journal's editor, so it stands in for the published paper, which may still differ. I extracted its text from the PDF myself, and a subagent read all of it, with Tables I to VI. The figures survived only as captions and axis labels. The separate appendix, which holds most robustness checks, was not read. I checked the quotes and the main numbers against the text.

## Summary

**Claim.** A liquidity measure built from one-second data shows that FX liquidity varies across pairs and falls together in a crisis. Its common part, market-wide FX liquidity, moves with the VIX and with funding stress. A currency portfolio long the least liquid currencies and short the most liquid explains carry trade returns. The authors take this to suggest "that liquidity risk is priced in currency returns".

**Method.**

- **The data.** EBS, which has "a market share of more than 60%" of interdealer spot FX trading. One-second quotes and trades, with the direction of each trade known, from January 2007 to December 2009: 733 days.
- **The pairs.** Nine: AUD/USD, EUR/CHF, EUR/GBP, EUR/JPY, EUR/USD, GBP/USD, USD/CAD, USD/CHF and USD/JPY. The pricing tests use nine currencies against the dollar, adding DKK, NZD and SEK.
- **The measures, each daily.** Price impact and return reversal, from a regression of one-minute returns on order flow and its five lags. The quoted spread, $(P^A - P^B)/P^M$. The effective cost, the trade price's distance from the mid. Price dispersion, from realised volatility.
- **Market-wide liquidity.** A trimmed mean across pairs, the first principal component of each measure, and a latent factor across all measures and pairs.
- **Commonality.** Each pair's liquidity regressed on market-wide liquidity, with that pair left out of the market measure.
- **The liquidity factor, IML.** Each day, long the two least liquid currencies and short the two most liquid. Each currency's daily carry return is regressed on IML and a dollar factor, with HAC standard errors.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Effective cost, mean (Table I) | EUR/USD, USD/JPY, GBP/USD, USD/CAD, AUD/USD | 0.31, 0.42, 0.81, 1.26, 1.38 bp |
| Quoted spread, mean (Table I) | the same pairs | 1.05, 1.50, 6.16, 8.27, 5.75 bp |
| Effective cost against the quoted spread | ratio | "less than half the bid-ask spread" |
| Commonality across pairs | variance explained by the first component | "between 70% and 90%" |
| Sensitivity to market-wide liquidity (Table IV) | AUD/USD, and EUR/USD | 3.145, and 0.173 |
| Latent FX liquidity against the VIX | correlation, daily | −0.87 |
| An AUD–JPY carry trade's cost of unwinding | at pre-crisis spreads, and in October 2008 | 0.52% and 10.70% of the profit |
| The AUD/USD spread in that example | pre-crisis minimum, and peak in October 2008 | 2.64 and 54.03 bp |
| Loadings on IML (Table VI) | AUD, NZD, CHF, JPY | 0.330, 0.230, −0.200, −0.382 |
| Alphas with IML and the dollar factor | currencies with a significant alpha | none |

The authors write that "Typical high interest rate currencies, such as AUD or NZD, exhibit the largest positive liquidity betas". Low-rate currencies, such as JPY and CHF, have the largest negative ones, "thus offering insurance". When liquidity dries up, high-rate currencies fall further, which they say exacerbates currency crashes. Illiquidity can raise a leveraged carry trader's loss "by as much as 25%".

## Where the claims go beyond the evidence

**One crisis, three years.** The sample is 733 days in 2007–2009, so every stress episode in it, from August 2007 to Lehman, belongs to one crisis. The authors state that the data "limits the extension of our sample", and that commonality may be "specific to our sample period".

**The premium is never estimated.** The paper runs no cross-sectional test: no Fama–MacBeth, no GMM and no price of risk. It doesn't report IML's mean return or Sharpe ratio. "Priced" rests on time-series regressions with no significant alphas. The authors concede that whether liquidity risk "is also priced in the cross-section of carry trade returns … remains to be investigated". The abstract's "priced" is stronger than that.

**No significant alpha has little power here.** With three years of data, a currency's mean carry return has an error of about 12% a year. That is my estimate from Table V, for AUD (mean 6.41, standard deviation 20.47). So a test that finds no alpha could miss a large one.

**IML is close to carry itself.** IML correlates 0.92 with the HML carry factor of Lustig, Roussanov and Verdelhan, and its long legs are the high-rate currencies it explains. The authors note that the standard errors with both factors "are obviously unreliable due to collinearity". So IML may be carry under another name.

**Choices without alternatives.** Two long and two short of nine, rebalanced daily, and the measure that ranks them, aren't compared with other rules in the main text. The paper doesn't discuss the number of choices tried.

**EBS isn't the whole market.** GBP/USD "is mostly traded on Reuters", so its costs on EBS look high. Interdealer costs are also lower than what a client pays a dealer or a retail broker.

**Inconsistencies.** The text gives latent FX liquidity's correlation with Amihud's measure as 0.81, and Table II as 0.677. "All estimated slope coefficients are positive" holds for the whole sample, but not for EUR/USD before Lehman (−0.013).

**Credit.** The data record each trade's direction, so the costs need no rule to guess it. The authors leave each pair out of its own market measure, to avoid a bias. They state their sample's limits and that the pricing test is incomplete.

## Use in this repo

**#9: an FX venue, with costs by pair.** `costs.py` has no FX venue. `CostModel.charge` takes the quoted spread from the data, and charges half of it. For FX the paper suggests these rules:

- Take each pair's spread from the data. When the data have none, use a default by pair, never one for all pairs. AUD/USD costs over four times EUR/USD.
- Interdealer costs are a floor. A client or retail venue, such as IBKR's FX, charges its own fee and a wider spread, and the venue's own schedule should set them.
- Half the quoted spread overstates the cost of an interdealer trade, because effective costs are "less than half the bid-ask spread". For the project's trades, which go through a broker, half the quoted spread is the safer choice.

**Costs rise twentyfold in a crisis.** The AUD/USD spread went from 2.64 to 54.03 bp. A backtest that charges an average spread understates the cost of trading in a crisis, and that is when a carry strategy unwinds. The stress report (#219) should charge each crisis window's own spread, from the data or from a multiple stated in advance.

**Carry has liquidity risk on top of crash risk.** High-rate currencies load on IML, and low-rate ones hedge it. So a carry strategy loses when liquidity dries up, and pays the widest spreads to exit then. `carry.md` already asks for the down-market beta and the crisis windows. A carry strategy's report should also show its loading on a liquidity factor, or on the VIX, which tracks FX liquidity closely (−0.87).

**Don't treat the premium as established.** The paper explains carry returns with a factor built like carry, over one crisis, with no estimate of the premium. The project shouldn't add a liquidity factor to the verdict on this evidence. A carry strategy's edge should still face the harness's tests against its benchmark (#87).

**Data.** The paper's EBS data aren't public. The project's FX data would come from a broker's quotes or a vendor (#206). The review of FX data and costs that #206 holds should name a source with spreads.
