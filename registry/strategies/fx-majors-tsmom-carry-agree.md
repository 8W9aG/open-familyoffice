# Currency trend held only when carry agrees, across seven major pairs

Draw `draw-1203012657`: a revise draw for a weekly FX strategy. It revises `fx-majors-tsmom`, and it is trial 3 in the `fx-majors-tsmom` family. The earlier units stay published unchanged. This thesis is committed before any test.

## What failed in the family

- **`fx-majors-tsmom` (trial 1)** held all seven pairs every week, long or short by the sign of the 12-month return. It earned a little before costs. Costs took 58% of its Sharpe ratio, and after Moskowitz, Ooi and Pedersen's 2009 sample end its net Sharpe ratio was −0.13.
- **`fx-majors-tsmom-confirmed` (trial 2)** held a pair only when its 12-month and 3-month returns agreed. That raised turnover (5.6% a rebalance against 2.7%), costs took 111% of its Sharpe ratio, and its net Sharpe ratio after 2009 was −0.57.

Both trials filtered the trend with more price data. Neither used the pair's carry. A short trend position in a high-yield currency pays the rate gap every day, and a long one in a low-yield currency pays it too. So when trend and carry disagree, the position fights its own financing cost.

## The claim

Trend in the seven major dollar pairs earns more when the pair's carry points the same way. Hold a pair long only when its price is above its one-year moving average and its carry is positive. Hold it short only when its price is below that average and its carry is negative. Otherwise hold bills. This earns a positive mean return over bills after costs, and it does better than trial 1 after 2009.

## The mechanism

Bhansali, Davis, Dorsten and Rennison (2015) sort each market's days into four groups by the sign of carry and the sign of trend. In their five currencies (AUD, GBP, EUR, JPY, CHF), the long side earned 4.3% a year with positive carry and positive trend, and −4.4% a year with negative carry and negative trend. So a short earned about 4.4% there. With carry against the trend, the result was mixed: 4.5% with positive carry and negative trend, and 1.6% with negative carry and positive trend. They conclude that "trend-following works far better when carry is in agreement".

Two effects can explain this. First, the carry is paid or earned every day, so a position with carry behind it starts each day ahead. Second, a rate gap that favours one currency draws carry-trade flows into it. Those flows can sustain a trend, and when they unwind the trend breaks. Whoever holds the trend against the carry, or holds the carry against the trend, loses to this rule.

The filter also trades less. A pair's carry changes sign rarely, so the agreement gate mostly removes the pairs whose trend opposes a stable rate gap. Those are positions that trial 1 held and paid for.

## The sources

- **Main source:** Bhansali, Davis, Dorsten and Rennison (2015), "Carry and Trend in Lots of Places", *Journal of Portfolio Management*, Summer 2015. The paper says its sample runs "from 1960 to 2014", and the Bund example runs to "December 2014". It says it "will appear in the Summer 2015 issue of the Journal of Portfolio Management". So the sample end is 2014 and the publication is 2015. Their trend is the futures price above or below its one-year trailing moving average. Their currency carry is the futures roll yield, or before futures the short-term deposit-rate gap.
- Moskowitz, Ooi and Pedersen (2012), for time-series momentum, which the family rests on.
- Koijen, Moskowitz, Pedersen and Vrugt (2018), for carry as the expected return if the price stays the same.

The paper's own results are not evidence here. Only the harness's result is.

## The exact rule

- **Tickers:** EURUSD, USDJPY, GBPUSD, AUDUSD, NZDUSD, USDCAD and USDCHF, as in trials 1 and 2.
- **Horizon:** weekly.
- **Score:** the price less its mean over the last 252 bars (`window: 252`). The sign of the score is the trend.
- **Gate:** hold the pair only when the score is above 0 and `carry` is above 0, or the score is below 0 and `carry` is below 0. `carry` is the base currency's three-month rate less the quote currency's, as known at the bar (#1415).
- **Sizing:** `side: sign`, equal weights across the pairs held, the rest in bills.
- **Benchmark:** `cash` (the three-month bill rate), as in trial 2, because the rule is often partly in bills.
- **Family:** `fx-majors-tsmom`. Source dates: sample end 2014, published 2015.

## The result expected, and what refutes it

Expected: a positive mean return over cash after costs, with a net Sharpe ratio of about 0.2 to 0.4. Turnover and costs' share of the Sharpe ratio lower than in trial 1. A net Sharpe ratio after 2009 above trial 1's −0.13.

Refuted if the mean excess return over cash after costs is at or below 0, or the deflated Sharpe ratio over the three family trials is below 0.95. It is also refuted if the excess after the source's 2014 sample end is at or below 0.
