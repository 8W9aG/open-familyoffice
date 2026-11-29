# Market Intraday Momentum

**Citation.** Lei Gao (Iowa State University), Yufeng Han (University of North Carolina at Charlotte), Sophia Zhengzi Li (Rutgers University) and Guofu Zhou (Washington University in St. Louis, and Shanghai Jiao Tong University). "Market intraday momentum". *Journal of Financial Economics* 129(2), 2018, pp. 394–414. [doi.org/10.1016/j.jfineco.2018.05.009](https://doi.org/10.1016/j.jfineco.2018.05.009). Working paper: [SSRN 2440866](https://doi.org/10.2139/ssrn.2440866), first draft March 2014. The journal details come from Crossref. Gao thanks a research grant of the Ivy College of Business, and Han and Zhou thank the National Science Foundation of China. The data are NYSE TAQ and Ancerno's institutional trades, which need licences. No code is shared.

**Status.** **Planned.** #425 lists an hourly intraday momentum strategy on SPY, which rests on this paper. No code in the repo uses it yet.

**Read.** Read on 2026-11-29 from the journal's accepted manuscript (version of May 2018, accepted 18 October 2017), 57 pages, which the maintainer supplied. It precedes copyediting. I extracted its text and read Sections 1 to 4, and Sections 6.2 to 6.6, in the source's own text. I skimmed Section 5, on macroeconomic news, and Section 6.1. The tables sit at the end, so I have their numbers where the text quotes them. I didn't read the Internet Appendix.

## Summary

**Claim.** SPY's return from the previous close to 10:00 predicts its return in the last half-hour of the same day. A strategy trades the last half-hour in the direction of that signal. It earned 6.67% a year, with a Sharpe ratio of 1.08, before costs, from 1993 to 2013. The effect is stronger on volatile and high-volume days, in the financial crisis, and on days of major macroeconomic news. It also appears in ten other heavily traded ETFs.

**Method.**

- **The data.** SPY's trades from TAQ, 1 February 1993 to 31 December 2013. Days with fewer than 500 trades are dropped. Each day has 13 half-hour returns, and the first runs from the previous day's close to 10:00.
- **The regression.** $r_{13,t} = \alpha + \beta\, r_{1,t} + \varepsilon_t$, where $r_1$ is the first half-hour's return and $r_{13}$ the last's, 15:30 to 16:00. A second predictor is $r_{12}$, the half-hour before the last.
- **Out of sample.** Recursive regressions, adding a month at a time from January 1998, against the historical mean. The paper reports $R^2_{OS}$ as in Campbell and Thompson (2008).
- **The timing strategy.** Each day at 15:30, buy SPY if $r_1 > 0$, or sell it short if not, and close at 16:00. A second version trades only when $r_1$ and $r_{12}$ have the same sign.
- **Costs.** From July 2001, the strategy buys at the 15:30 ask or sells at the 15:30 bid. It closes at the 16:00 closing price, where the paper charges no spread. Commissions of \$2 or \$10 a side for 1,000 shares are added.
- **Benchmarks.** "Always long" in the last half-hour, and buy-and-hold.

**Findings, as the source reports them.** Before costs, 1993–2013, unless stated.

| Setting | Number | Value |
| --- | --- | --- |
| $r_{13}$ on $r_1$ (Table 1) | slope ×100, $R^2$ | 6.94, 1.6% |
| $r_1$ and $r_{12}$ together | $R^2$ | 2.6% |
| Out of sample, $r_1$ alone, from 1998 | $R^2_{OS}$ | 1.4% |
| Financial crisis, Dec 2007 to Jun 2009 (Table 2) | slope, $R^2$ | 13.6, 4.1% |
| Outside the crisis | $R^2$ | 0.8% |
| Timing on $r_1$ (Table 6) | return, volatility, Sharpe ratio | 6.67%, 6.19%, 1.08 |
| The same | share of days at or above 0 | 54.37% |
| Always long in the last half-hour | return, Sharpe ratio | −1.11%, −0.18 |
| Buy-and-hold | return, Sharpe ratio | 6.04%, 0.29 |
| Timing on $r_1$, after the spread, July 2001 to 2013 (Table 11) | return | 4.46% |
| Timing on $r_1$, after the spread, 2005 to 2013 | return, before the spread | 6.52%, 7.96% |
| SPY's proportional spread after 2005 | bps | about 1.2 |
| Ten other ETFs, $r_1$ alone (Table 13) | out-of-sample $R^2$ | 0.70% (QQQ) to 6.53% (EEM) |
| $r_1$ split in two (Table 15) | where the prediction comes from | "largely" the close to the 9:30 open |

## Where the claims go beyond the evidence

**The closing trade is charged no spread.** The cost test buys or sells at the 15:30 quote, but closes at 16:00 at the closing price with no spread. The authors argue that the close is a single auction price. That holds for a market-on-close order, which a strategy can use. A trader who closes in the continuous market would pay a second spread.

**The crisis carries much of the effect.** The $R^2$ is 4.1% inside the 19 months of the financial crisis, against 0.8% outside it. So the full-sample numbers lean on a short, unusual period. The authors report both, which is fair.

**The search is larger than the data-snooping section allows.** The paper argues against snooping by the t-statistic of 4.08 and the many subsamples. But it tests two predictors and a joint rule. It also splits the sample by volatility, volume, trade size, liquidity, institutional holdings, order imbalance, the month's end, recessions and four news releases. It adds ten ETFs that were, by footnote 17, "found much later in response to helpful comments". None of these gets a multiple-testing correction.

**The Sharpe ratio is high for a reason.** The strategy holds SPY for half an hour a day. Its volatility, 6.19% a year, is that of half an hour, and its return is annualised by 252. So a Sharpe ratio of 1.08 is not comparable to a full-day strategy's. The kurtosis of 15.65 also means that the normal-theory error of the Sharpe ratio understates its spread (`docs/soundness.md`, M1).

**Out of sample, then not since.** The recursive test starts in 1998, which is fair. But the sample ends in 2013, five years before publication. The repo has no review of the evidence since.

**Credit.** The authors run a real out-of-sample test, charge the spread, test other ETFs, and say where the effect is weak, such as on low-volatility days. They find that most of the signal is in the overnight return, which simplifies the rule.

## Use in this repo

**The rule as a strategy unit, for #425 (point 1).** The signal is SPY's return from the previous close to the morning, and the trade is the last half-hour.

- **Signal:** the paper's $r_1$ runs from the previous close to 10:00. Yahoo's hourly bars start at 9:30, so the first bar runs to 10:30, not 10:00. But the paper finds that the prediction comes "largely" from the close to the 9:30 open. The first hourly bar's open gives that overnight return, so the signal survives hourly bars.
- **Trade:** Yahoo's last hourly bar starts at 15:30 and ends at the close, so it is exactly the paper's last half-hour. I checked the bars' times against Yahoo on 2026-11-29. The policy buys or sells at that bar's open, and closes at its close.
- **Point-in-time:** the signal is known by 10:30, five hours before the trade.
- **Other tickers:** QQQ, IWM, EEM and TLT are in the registry, and the paper finds the effect in each (Table 13). Each is one more trial.

**730 days of hourly bars, and the evaluator's power (point 2).** Two years give about 500 trading days, and so about 500 trades. With an annual Sharpe ratio of 1.08, Lo's error over two years is about $\sqrt{(1 + 1.08^2/2)/2} \approx 0.89$ (`docs/soundness.md`, M1). The t-statistic is then about 1.2, which can't tell the edge from noise. That is my own estimate, before the kurtosis that widens it further. #425 should run the same rule on daily data too: the overnight return and the close are in Yahoo's daily bars from 1993. The daily run can't trade the last half-hour, so it would test only the signal's sign against the day's later return. A real test of the trade needs a longer intraday record, which Yahoo doesn't keep.

**Costs (point 3, #9).** The paper's after-spread return after 2005 is 6.52% a year, against 7.96% before, at a spread of about 1.2 bps. The repo's IBKR model charges a fixed fee a share plus half the spread that `spreads.py` estimates from daily highs, lows and closes (#255). A daily estimate is likely to overstate SPY's spread, which is about 1 bp. #425 should check that estimate against SPY's quoted spread before trusting a net result. The strategy trades every day, so the yearly cost is about 252 round trips. A cost of 1 bp each way, on both trades, is about 5% a year. That is most of the gross return, unless the close is a market-on-close order with no spread. The exact cost model decides the result.

**Later evidence (point 4, #65).** The sample ends in 2013. The repo has no review of the evidence since. The paper says nothing about markets outside the US, except through US-listed ETFs of foreign indices. `post-publication-decay.md` predicts a fall of about 58% after publication. A repo run on 2024–2026 data is entirely out of sample.

**Benchmark (#261).** The strategy is in the market half an hour a day, long or short. Buy-and-hold of SPY is the verdict's benchmark, and it earns the equity premium all day. The paper's own better benchmark is "always long" in the last half-hour. That is the market-neutral benchmark question again (`docs/soundness.md`, decision 6).
