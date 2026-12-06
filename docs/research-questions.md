# Research questions

The questions that the project's papers answer. Each paper links the question it bears on, and updates its *So far* line.

## 1. How should we evaluate strategies and portfolios?

Which evaluation protocol gives a low rate of false discoveries and still finds real edges? The protocol covers the metrics with their errors, the splits, the multiple-testing corrections, parameter sensitivity, costs, tax and paper trading. It must work for each market and horizon of the project. Issue #5.

*So far* (2026-11-28): [How often does the evaluator promote a strategy with no edge?](../papers/evaluator-calibration/README.md) calibrates the decision rule on synthetic strategies. With no edge, it paper-traded 1% to 7.5% of the best trials. Its first stage, the deflated Sharpe ratio, made up to 39% of them candidates after ten years. A trial that held 1.5 times the benchmark was paper-traded in 29.5% of replicates over 10 years. A Ledoit–Wolf test rejected it near its level. An information ratio of 1 was found in 52% of replicates after 10 years. Its extensions (#307) add costs, PBO, correlated trials, an alpha test and a harder market. StepM on each trial's alpha cut the levered trial's rate from 35.3% to 6.3% at equal power, which is the maintainer's decision (#324). The soundness checklist ([`soundness.md`](soundness.md)) draws the literature reviews together into the protocol's items.

*So far* (2026-12-04), on the benchmark: [Does the Pre-FOMC Drift Still Pay as an Overlay on the S&P 500?](../papers/pre-fomc-drift-overlay/README.md) tests the strategy `pre-fomc-drift-overlay`. It holds SPY always, and a second S&P 500 fund on each FOMC statement day. It has the verdict "paper trade" (DSR 0.988, four trials), with a Sharpe ratio over bills of 0.52 $\pm$ 0.17 against SPY's 0.48. Half of its excess over SPY held, 1.18 of 2.22 percentage points a year, comes from the benchmark. The harness's buy and hold leaves its dividends in cash, so SPY at a weight of 1 beats it with no signal (#1903). The statement days beat placebo days (p = 1.5%), but they added nothing from 2016 on.

## 2. Inference for the Sortino ratio

Confidence intervals for the Sortino ratio, and a deflated Sortino ratio that corrects for the number of trials. Issue #29.

*So far* (2026-11-30): [Inference for the Sortino ratio](../papers/sortino-inference/README.md) measures four 95% intervals by simulation. With independent daily returns, the independent delta interval covered 92.8% to 96.5% of the time. With an autocorrelation of 0.2 it covered 86.6% to 90.2%, and a Newey–West version covered 91.7% to 95.2%. With fewer than 10 returns below the target, coverage fell as low as 79.4%, so an estimate needs about 20. A paired test of two Sortino ratios held its 5% level. A deflated Sortino ratio, built as the DSR is, held false promotion at or below 3.8%, with power as low as the DSR's. #709 puts the HAC error into the metrics. A threshold from the bootstrapped null distribution of the maximum promoted 4.3% to 6.8% of edgeless searches, 5.6% on average. It found an edge with an annual Sortino ratio of 2 among 10 trials over 10 years in 94.5% of replicates. The deflated ratio found it in 43.6%. On bootstrap samples of six real return series, the HAC interval covered 92.5% to 95.5% with daily data. With three years of months it covered 86.9% to 92.5% (#710).

## 3. Inference for capital efficiency

A definition of capital efficiency that works across the markets, and its error. Issue #30.

*So far* (2026-11-29): [How precisely can a backtest measure its return on capital?](../papers/capital-efficiency/README.md) defines the return on capital as mean profit over mean capital locked. The capital is what the venue locks, for stocks, futures, options, prediction markets and bets. On synthetic markets, the delta method with a Newey–West variance and a circular block bootstrap cover 93.8% to 95.1% with 250 periods or more. That holds without crash risk. With rare crashes, they cover 73% at 60 periods and 93% at 1,000, because records with too few crashes overstate the return. The mean of per-period ratios overstated a prediction-market strategy's return on capital by 37%. Unadjusted, the best of 100 trials with no edge looked positive 99.6% of the time. A Šidák bound lowered that to 7.9%, and a deflation by the expected maximum to 0.2%. No real strategy's margin is recorded yet.

## 4. Purge and embargo length for each horizon

What purge and embargo keep the test period clean, for quarterly, monthly, weekly, daily and hourly horizons. Issue #31.

*So far* (2026-11-30): [How long should a purge and an embargo be?](../papers/purge-embargo/README.md) measures the leak of cross-validation on simulated paths. The leak is the score less the same model's score a year later. Shuffled five-fold cross-validation overstated the rank IC by up to 0.80 when labels overlapped. It overstated it by at most 0.02 when they did not. Contiguous folds removed nearly all of it. A purge and an embargo of one label horizon removed the leak of a learner that memorises time, in all 15 settings. Past one horizon, embargoes up to 252 days moved the leak by at most 0.008. Ridge regression and nearest neighbours kept a leak of up to 0.09 with five folds, which no embargo removed. For ridge regression, walk-forward kept the most, so training on both sides does not explain it. Scored in blocks as long as the folds, the forward score closed most of the gap (#738). #737 sets the splitters' defaults.

## 5. How long to paper trade

How long a paper trade must run, for each horizon, to confirm or reject a candidate. Issue #32.

*So far* (2026-11-29): [How long must a paper trade run?](../papers/paper-trading-length/README.md) shows that for returns, the length is to first order a calendar time. It does not depend on the sampling frequency. It is about 6.2/S² years at 5% with 80% power, for a live annual Sharpe ratio S. That is 6.2 years at S = 1, and four times as long if the backtest's Sharpe ratio is expected to halve. Bets are counted in bets: a 3% edge at odds of 2.3 needs about 9 seasons of 988 bets. Testing at every look confirmed up to 40% of paper trades of returns with no edge. A sequential probability ratio test kept false confirmations near 5%. It decided in about half the time when the edge was as planned or absent.

## 6. Closing line value

Does closing line value predict future betting profit, and in which markets? Issue #33.

*So far* (2026-11-30): [Does closing line value predict betting profit?](../papers/closing-line-value/README.md) tests it on 98,493 European football matches from 2012 to 2025. Bet by bet, realised return followed the return that Pinnacle's closing odds imply, with a slope of 1.02 (0.93 to 1.12). Profit needed about 300 times as many bets as closing line value for the same precision. Across kinds of betting rule, closing line value in one season ranked the next season's return with a correlation of 0.31. Past return gave 0.13. Within one kind of rule in one league, neither measure predicted the next season. Closing line value also predicted profit in over/under 2.5 goals, with a slope of 1.19. One season of Betfair's close was too imprecise to compare with Pinnacle's. The shortfall at large CLV was largest per bet where the best price stood far above the second best (#793). [Does Closing Line Value Predict Profit in the NFL?](../papers/closing-line-value-nfl/README.md) repeats the tests in a second sport. It takes 6,864 NFL money-line bets from 2014 to 2026, against the same bookmaker's close. The slope was 0.98 (0.73 to 1.23), and profit needed about 57 times as many bets as CLV. With 11 rules over 12 pairs of seasons, the bettor-level test was too imprecise to decide (#913).

## 7. Evaluation after tax

How much the after-tax ranking of strategies changes between the tax regimes of the UK, the USA, Australia, New Zealand and the UAE. Issue #34.

*So far* (2026-11-29): [Does tax change which strategy is best?](../papers/after-tax-ranking/README.md) runs eight strategies, planned for the same pretax result, through five regimes' rules. They keep 9% to 100% of it after tax. The UK and the USA order them in opposed ways, with a Kendall's τ of −0.33 to −0.48. The USA and Australia show no agreement either way. A US betting strategy keeps 9%. Its winnings are taxed, and only 90% of its losses deduct. Each regime's extremes, its exempt instruments and its long holds, hold across the taxpayers tried.

## 8. Which series help to predict which?

Which public macro and market series help to predict which others? A link must hold out of sample and after a correction for the search, with every input read as first published. The answer is a dependency graph whose edges a strategy can cite. Issue #187.

*So far* (2026-11-28): [Which macro and market series predict which?](../papers/dependency-graph/README.md) tests 33 series pairwise. Of 1,056 ordered pairs, 162 keep an edge after a 10% false discovery rate, a stable sign in three periods and a held-out period. The largest group runs from market prices to macroeconomic series, with the dollar index as a hub. Dating values by release instead of by the period described created edges with adjusted p-values near $10^{-99}$. PCMCI, which conditions on the other series, keeps 22 of the 162 pairs, all with the same sign.

*So far* (2026-12-04), for one series and one asset: [Do Bank Lending Standards Time High-Yield Bonds Over Five Credit Cycles?](../papers/vwehx-lending-standards/README.md) tests the strategy `vwehx-lending-standards`. Each quarter from 1990 to 2026, it holds the high-yield fund VWEHX or bills. It holds the fund when the Federal Reserve's survey of lending standards (`DRTSCILM`) shows less net tightening than before. It has the verdict "paper trade" (DSR 1.000, two trials). Its Sharpe ratio over bills is 0.94 $\pm$ 0.17 against the fund's 0.67, and its alpha over the fund has a t-statistic of 2.46. Outside July 2007 to December 2009, the two Sharpe ratios are equal (0.74). So the survey timed the large credit crises of 2008, 2020 and 2022, but not the cycles of 1990 and 1998 to 2002.

*So far* (2026-12-05), on news and trading: [Does News Volume Predict a Stock's Next-Day Volatility and Trading Volume?](../papers/news-count-volatility/README.md) tests a company's abnormal GDELT news count. It adds the count, known by the close, to a HAR forecast of the next day's range variance and log volume. Over 722 trading days from 2024 to 2026 and 119 large US stocks, out of sample, the count lowered the losses by 0.07% to 0.14%. Its coefficient was positive at all 35 refits, but none of the three forward trials passed Holm's correction (smallest p = 0.020). Past variance and abnormal volume lowered the loss of a forecast of the next day's count by 0.99% (p < $10^{-6}$). So the count follows trading more than it leads it.

## 9. Does betting against beta survive financing, borrow fees and a large-cap universe?

Does Betting Against Beta pass the harness after spreads, margin interest, borrow fees and deflation? Issue #588.

*So far* (2026-12-01): [Does Betting Against Beta Survive Financing, Borrow Fees and a Large-Cap Universe?](../papers/betting-against-beta/README.md) tests BAB across five universes under `PROTOCOL_VERSION = 5` with `benchmark: cash`. The universes span 16 country ETFs, nine sector ETFs, five Treasury ETFs, seven bond ETFs and 101 S&P 100 stocks. Every pre-registered baseline fails net of IBKR costs, with excess Sharpe ratios from −0.28 to 0.00. Segregated short collateral cuts another 0.8% to 2.1% a year. Unshrunk 4.2× Treasury leverage collapses to −0.80 Sharpe under IBKR financing. Zero of 50 construction trials survive multiple-testing deflation. Over 354 months (1997–2026), Yahoo S&P 100 BAB correlates at 0.58 with AQR's all-CRSP factor but trails it by 0.91% a month gross.

## 10. Does volatility scaling of SPY beat buy-and-hold after costs, financing and a real-time scale?

Does Moreira and Muir's (2017) volatility-managed rule beat buy-and-hold on SPY after real-time scaling, spreads, IBKR margin financing, tax and deflation? Issue #605.

*So far* (2026-12-01): [Does Volatility Scaling of SPY Beat Buy-and-Hold After Costs, Financing and a Real-Time Scale?](../papers/volatility-managed-spy/README.md) tests 12 pre-registered variants on SPY (1993–2026) under `PROTOCOL_VERSION = 5`. Zero of 12 reach paper trade against SPY buy-and-hold. Uncapped inverse-variance scaling loses 1.91% a year to IBKR's 1.50% margin spread. It hits a 79.9% maximum drawdown and trails SPY buy-and-hold on excess Sharpe (0.53 vs 0.56). Capped 1× and 1.5× rules trim drawdowns to 26%–44% and lift excess Sharpe to 0.62–0.66 (± 0.17), inside one standalone SE. Eleven of 12 variants trail exposure-matched SPY, and 12-trial PBO is 62.0%. Across 100 years of Kenneth French `ff3.Mkt-RF` data (1926–2026), the net Sharpe gain depends on 1926–1939 (0.62 vs 0.23). It reverses over 1940–2026 (0.51 vs 0.57 gross, 0.48 net) and post-publication 2016–2026 (0.65 vs 0.87 gross, 0.62 net).

*So far* (2026-12-04), in spot crypto: [Does Quarterly Volatility Targeting of Bitcoin and Ether Earn Its Paper Trade?](../papers/crypto-vol-managed/README.md) tests the strategy `crypto-vol-managed`. It holds Coinbase Bitcoin and Ether (2016–2026), net of fees and spreads. It has the verdict "paper trade" (DSR 1.000, one trial). Its Sharpe ratio over bills is 1.11 $\pm$ 0.30, against 1.07 for quarterly 1/N and 1.10 for 1/N at the same 77% mean exposure. Its timing alpha has a t-statistic of 1.19. Its maximum drawdown is 69.0%, against 88.0% for 1/N and 77.7% for 1/N at 77%. As in SPY, the gain is a smaller drawdown, not a higher Sharpe ratio.

## 11. Does time-series momentum work on the free instruments?

Does Moskowitz, Ooi and Pedersen's (2012) 12-month, 40%-volatility-targeted trend rule pass the harness on 12 free instruments after costs, financing and deflation? Issue #652.

*So far* (2026-12-01): [Does Time-Series Momentum Work on Free Instruments?](../papers/time-series-momentum/README.md) tests 12 pre-registered variants on 12 free instruments under `PROTOCOL_VERSION = 5` (`benchmark: cash`). Over 1994–2026, the 12-instrument rule earns 10.23% a year net (0.48 ± 0.17 excess Sharpe, 0.45 under Reg T collateral), trailing SPY (0.55) and 60/40 (0.63). On the balanced all-12 window (2008–2026), it falls to 0.21 ± 0.23 Sharpe (`rejected`). Zero of 12 trials survive StepM against cash, Huang et al.'s expanding-mean TSH or SPY (PBO 39.1%). Yahoo's continuous futures lose 8.75% a year to roll and spread drag, cutting the four-futures sleeve from 0.40 gross to 0.08 net. All net profit comes from the long leg (+12.43%, 0.60 Sharpe vs −1.95% on shorts). TSMOM still beats TSH in protracted bear markets (+23% to +49% in Dot-com, 2008 and 2022), cutting 60/40 max drawdown from 31.5% to 18.8%–21.1%. Yet zero variants clear the 5% stationary-bootstrap S2 pool-score bar. Post-2010 trend decay cut AQR's 58-futures gross Sharpe from 1.27 (1994–2009) to 0.40 (2010–2026), beside our 0.31 net Sharpe (correlation 0.62).

## 12. Does copying what members of Congress disclose beat the market?

Do the stocks that members of Congress disclose buying beat the market, for an investor who buys on the day after the filing, after costs? Issue #814.

*So far* (2026-12-05): [Does Buying What Members of Congress Bought Beat the Market After the Filing?](../papers/congress-trades/README.md) tests 28,641 disclosed purchases filed from 2014 to 2026. It runs nine trials, each set before any price was read. No trial rejects the null under Holm's correction. All nine means are negative (−0.80% to −0.08%), and the smallest one-sided p-value is 0.58. Purchases do no better than the same members' sales, random tickers, or characteristic-matched tickers (#976, #1386, #1764). Measuring from the trade date (not tradable) still rejects zero of nine trials. Pooled equal- and member-weighted purchases trail SPY before filing (−0.25% and −1.02%) and across every hold. Neither chamber beats SPY significantly from the trade date. Post-filing returns fall with filing delay at 60 and 120 days. That slope comes from late filings past 45 days trailing SPY (−1.64% and −1.94%), not from prompt filings beating SPY (#1766).

## 13. What have the strategies with the verdict "paper trade" found?

Each strategy and portfolio that the evaluator gives the verdict "paper trade" gets a paper. What does its edge rest on, how far can the result be trusted, and what must its paper trade show? Issue #1846.

*So far* (2026-12-04): [High-Yield Bonds While Banks Ease Their Lending Standards](../papers/hyg-lending-standards/README.md) tests a quarterly rule on HYG, a high-yield bond fund. The rule holds HYG when the Fed's loan officer survey shows less net tightening than before. From 2007 to 2026 it had a Sharpe ratio of 0.58 against HYG's 0.26, with a drawdown of 10.3% against 35.2%. It held bills in each of HYG's three largest falls. From 2010 its Sharpe ratio equalled HYG's (0.35), and random timing matched it in 32% of draws. So its excess over HYG comes from 2007–2009 alone, and its record rests on one credit crisis (#1854).

*So far* (2026-12-04): [Does Fading One-Sided Taker Flow Pay in Polymarket's Monthly Bitcoin Markets?](../papers/polymarket-btc-monthly-taker-flow-fade/README.md) tests a rule on Polymarket's monthly Bitcoin markets. The rule buys the side that takers did not buy over a week. From 2024 to 2026 it earned 14.0% a year, with a Sharpe ratio of 1.24. Its faded side won 19 of 28 times, against 14.7 that the prices implied. The flow, not the markets or the sides, explains the result. But four cheap positions carry all of the return. The fills allow about $11,000 a position. A paper trade would need about eight years to show the edge (#1982).

*So far* (2026-12-04): [A Bubble Cap on Bitcoin and Ether That Closed Twice and Cost Money](../papers/crypto-mayer-multiple/README.md) tests a quarterly rule on bitcoin and ether. It leaves out a coin that starts a quarter at 2.4 times its 200-day mean or more. The cap closed only twice in ten years, both times on ether in 2017. Both times it cost the rule money: the same rule with no cap ended with 40% more wealth. The verdict came from the rule's quarterly reset against the harness's daily 1/N, and from its 200-day warm-up in 2016. From 2018 the rule was a 50/50 book of the two coins. A paper trade cannot test the cap until a coin starts a quarter above it (#2011).

## 14. Do published mood effects survive out of sample, on instruments the project can trade?

A mood effect has an event outside the market, a known time and a sign that psychology gives before the test. Does such an effect hold after its source's sample ends, on funds that an investor outside each country can trade, after costs? Issue #1912.

*So far* (2026-12-05): [Does the Soccer Loss Effect Survive Out of Sample, on Country Funds, After Costs?](../papers/soccer-loss-effect/README.md) tests the effect of Edmans et al. (2007) again. It takes the World Cup and the continental cups from 2005. Over 198 date portfolios, 332 losses gave +1.7 bp on the losers' US-listed funds (one-sided p = 0.60). On 28 local indices they gave +1.9 bp. The 95% interval, −11.5 to +14.9 bp, leaves out the source's −21.2 bp. Shorting both teams' funds over a match earned 24.2 bp a trade before costs from 1996 to 2004. From 2005 it earned −2.5 bp over 953 trades. The harness rejects both registered strategies. Close qualifiers, the Elo test and kick-off times wait on #2063.
