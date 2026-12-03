# Commodity ETFs while futures open interest grows faster than usual

## The claim

Commodity futures earn more in the months after their open interest has grown faster than usual, and less after it has grown slower. So a basket of commodity ETFs held only while the open interest of commodity futures grows faster than its usual rate should earn more for each unit of risk than the basket held all the time.

## The mechanism

Hong and Yogo (2012) read open interest as a measure of the hedging demand and the activity in the commodity markets. When producers and users expect more activity, more of them hedge, and open interest grows before prices and economic data show the change. Prices adjust slowly to this information, because the futures' price is set by the hedgers and the speculators who take the other side, and the speculators' capital is limited. So a rise in open interest comes before higher returns. The ones who lose are the holders who sell the futures when the demand to hedge is about to increase prices, and the speculators who are short when the hedgers' demand grows.

## Sources

- **Main source:** Hong, H. and Yogo, M. (2012), "What does futures market interest tell us about the macroeconomy and asset prices?", *Journal of Financial Economics* 105(3), 473–490. NBER Working Paper 16712 (January 2011). Its commodity sample is 1965:1–2008:12, so its sample end is 31 December 2008. The journal issue is of 2012, and the paper gives no exact day.
  - The predictor: "we first compute the dollar open interest for each commodity as the spot price times the number of futures contracts outstanding. We then aggregate dollar open interest within each of the four sectors and compute its monthly growth rate. Finally, we compute the aggregate growth rate of open interest as an equally weighted average of the growth rate for each of the four sectors." They smooth it as "a 12-month geometric average".
  - The result: with the short rate, the yield spread and the basis in the regression, "Commodity market interest enters with a coefficient of 0.72 and a t-statistic of 2.47", that is +0.72 percentage points of monthly expected return for each standard deviation of the predictor. The R² goes from 2.48% to 4.81%. Past commodity returns (momentum) enter with a t-statistic of only 1.27.

## The rule

- **Tickers held:** DBA (agriculture), DBE (energy), DBB (industrial metals) and SLV (silver), in equal shares. They are four of the sectors that the predictor reads, and they hold futures with their real roll costs.
- **The predictor:** the 52-report growth of the open interest, in contracts, of each of the eight futures that the CFTC's legacy Commitments of Traders report gives (`cftc-cot`, `legacy.<ticker>`, `open_interest`): CL, LE, GC, SI, HG, ZC, ZW and ZS. Within a sector, the growths are averaged: metals (GC, SI, HG) and grains (ZC, ZW, ZS). The four sectors (energy CL, livestock LE, metals, grains) are added in equal weights, as in the source. Each report is read only from its release.
- **The gate:** at the start of each quarter, hold the four ETFs in equal shares while the predictor is above its mean of the last 260 reports (five years), and three-month bills while it is not.
- **Parameters:** `year: 52` reports, `history: 260` reports, `three: 3`.
- **Deviations from the source:**
  - It counts contracts, not dollars. Dollar open interest is contracts times price, so its growth also holds the past price change, which the source tests apart as momentum. The count of contracts holds only the change in the interest.
  - It reads eight futures, not the source's broad cross-section, and it averages the growths in a sector, not the sum of the dollar values.
  - It uses a sign on a deviation from a trailing mean in place of a regression. The source's coefficients are on the standardized predictor, so the predictor above its mean is the half of the time with the higher expected return.
- **The benchmark:** 1/N of the four ETFs, bought and held.

## The result expected, and what refutes it

- **Expected:** a Sharpe ratio above the benchmark's, with a smaller drawdown, because the gate should be out of the basket after the open interest stops growing, as in 2008 and 2014. The mean excess over the benchmark after 31 December 2008 should be above 0.
- **Refuted:** a Sharpe ratio no better than the benchmark's, or an excess after 2008 that is not above 0. The whole ETF sample (from 2007) is nearly all after the source's sample end, so this test is nearly all out of sample.
