# Attention-Induced Trading and Returns: Evidence from Robinhood Users

**Citation.** Brad M. Barber (UC Davis), Xing Huang (Washington University in St. Louis), Terrance Odean (UC Berkeley) and Christopher Schwarz (UC Irvine). `Attention-induced trading and returns: Evidence from Robinhood users`. *Journal of Finance* 77(6), 2022, pp. 3141–3190. [doi.org/10.1111/jofi.13183](https://doi.org/10.1111/jofi.13183). The PDF reviewed here is the journal's early-view version of October 2022, with no volume or page numbers yet. The issue gave the volume and pages, which I didn't check again. The journal received it on 2 February 2021 and accepted it on 12 September 2021. The authors state no conflicts of interest. They list advisory roles: Barber at Vert Asset Management, and Odean at Matson Money and two journals, and formerly at Russell Investments. The authors release no code or data.

**Status.** **Not applicable**, for a strategy. The signal needs Robinhood's count of users who hold each stock, which Robinhood stopped publishing on 13 August 2020. The project can't rebuild it point in time. The attention measures that the project could get instead are different signals, with weaker evidence.

**Read.** Read on 2026-11-29 from the PDF that the maintainer attached to the issue, 50 pages, with a text layer. I read the introduction, Section I on the data, Section III on returns, Section IV on short selling and the conclusion in full. I skimmed Section II on attention and the Robinhood app. I didn't see the figures or the Internet Appendix. The numbers below come from the text and from Tables VIII and XII as the text layer gives them.

## Summary

**Claim.** Robinhood users buy attention-grabbing stocks more than other retail investors do, partly because of how the app lists stocks. Their most intense buying predicts negative returns: about −4.7% over the next 20 trading days for the top stocks bought each day.

**Method.**

- **Data.** Robintrack scraped the number of Robinhood users holding each security about once an hour, from 2 May 2018 to 13 August 2020. The counts lag by about 30 to 45 minutes. The authors merge them with CRSP prices and TAQ retail trades.
- **The herding event.** Take the securities with at least 100 users the day before and a rise in users. Of these, take the top 0.5% by the ratio of users at the close to users at the prior close. The close count is the last one between 2 pm and 4 pm ET. That gives 4,884 events in 2,301 tickers, about nine a day.
- **Returns.** Abnormal returns are the security's return less the CRSP value-weighted index, compounded as buy-and-hold abnormal returns (BHARs) from day 1 to day 20.
- **A calendar-time portfolio.** Invest $1 in each event's security at the close of the event day. Hold it five days. Regress the daily portfolio return on the market, the Fama–French five factors and momentum.
- **Checks.** Returns from quote midpoints, securities above $5, and small against large market caps. Also before and after 13 March 2020, and a regression with lagged retail order imbalance and lagged returns.
- **Short selling.** FINRA's daily off-exchange short volume around the events.

**Findings, as the source reports them.**

| Result | Setting | Number |
| --- | --- | --- |
| Share of net buying in the top 10 stocks | Robinhood users against all retail (TAQ) | 35% against 24% |
| Return on the event day | Mean abnormal return, day 0 (Table VIII) | +13.95% |
| BHAR after the event | Days 1–5, days 1–20 (Table VIII) | −3.55%, −4.74% |
| Calendar-time alpha | The long portfolio of event securities, held five days, full period (Table IX) | −55 to −61 bp a day |
| The same, 2020 pandemic | After 13 March 2020 | −78 to −94 bp a day |
| Five-day abnormal return | Full sample, three specifications (Table XII) | −2.60% to −2.94% |
| The same | Quote midpoint returns | −2.38% to −2.80% |
| The same | Prices above $5 | −0.75% to −0.85% |
| The same | Market cap below $1 billion | −3.77% to −4.25% |
| The same | Market cap above $1 billion | −0.05% to +0.14%, not significant |
| 20-day BHAR by intensity | Users up 10% (over 20,000 events) to up 750% (45 events) | −1.8% to −19.6% |
| Short volume | A herding event, against none, with the day's return or its rank as a control (Table XIII) | +687% to +855% abnormal short volume |

## Where the claims go beyond the evidence

**The returns are of the crowd's stocks, not of a strategy against it.** The calendar-time portfolio is long the herded stocks, and loses. To profit, an investor must short them, as the authors say. The paper charges no borrow fee, no commission and no spread on such a short. The midpoint test finds that bid-ask bounce doesn't drive the result. It does not test whether a short seller could earn it.

**The effect lives where shorting is hardest.** The five-day effect is −3.8% to −4.3% for securities under $1 billion, and nothing above $1 billion. Above $5 a share, it falls to under 1%. Cheap, small, newly popular stocks are often hard to borrow, with high fees, and a short squeeze can wipe out a short seller. The paper doesn't test the effect net of borrow costs.

**Others traded against it already.** Short volume rose sharply on herding events. The authors read this as other investors using the published counts. So other traders already competed for the effect in 2020.

**A short window in an unusual market.** The sample is 26 months, and its last five months are the 2020 pandemic, when retail trading surged. The authors find the effect before March 2020 too, at −2.2% over five days.

**Credit.** The authors use buy-and-hold returns, which cumulative returns would bias upward under bid-ask bounce, and they explain why. They grant that their event-time standard errors are "likely too small" because of overlapping returns, and add the calendar-time test to address it. They test bid-ask bounce, size and price level directly.

## Use in this repo

**A contrarian strategy (point 1).** The rule is precise. Each day near 3:45 pm ET, take the securities with at least 100 users and the top 0.5% rise in users. Short each at the close, equally weighted, and cover after five days. Before costs that earned 2.6% to 2.9% over five days on average, and the calendar-time alpha was 55 to 61 basis points a day. But the signal needs Robinhood's user counts, which no longer exist after 13 August 2020. A backtest here could only use 2018–2020 data from a third-party scrape, and couldn't paper trade. That is why the status is not applicable.

**Attention data the project can still get (point 2).** The paper predicts its herding events from extreme absolute returns, abnormal volume, Google search volume, news and earnings dates (Section II.B). Of these, the absolute return and abnormal volume come from daily prices, which Yahoo Finance gives (`registry/datasets/yahoo-finance.yaml`). Google search volume is free, but Google rescales each download, so a stored history is not point in time. #278 reviewed LunarCrush for paid social data. None of these is the Robinhood signal. The paper itself cites Da, Engelberg and Gao (2011), who found no reliable reversal after spikes in Google search volume. A strategy on these proxies would be a new strategy, and its choices would be trials (#7).

**Small and costly to short (point 3).** Yes, the effect is in small, low-priced securities. Above $1 billion it disappears. A strategy here would need a borrow-fee model for small caps, which the cost models don't have (#9). It would also need a capacity limit, since a short in a $300 million stock can't be large (#255). Without both, a backtest would overstate the return.

**Against the other reviews (point 4).** Bradley et al. (2024, `wallstreetbets-research.md`, #511) find that, after GameStop, WSB research shifted to attention-grabbing stocks and lost its predictive power. Both papers describe the same 2020–2021 retail boom, from two sources. `favourite-longshot-bias.md` reviews the betting finding that bettors overpay for long shots. The herded stocks here are long shots of the same kind: cheap, volatile, newly popular, and followed by losses for those who buy them.

**For the maintainer.** None. The paper suggests no change to the decision rule.
