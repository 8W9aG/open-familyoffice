# E-mini S&P 500 futures at a 12% volatility target

Draw `draw-1203194242`: an explore draw for a daily strategy in the futures market. This thesis was written before any test.

## In brief

- **Claim:** E-mini S&P futures scaled each day to a constant volatility earn a higher Sharpe ratio than ES held.
- **Rule:** Each day, hold ES at the share that gives 12% volatility on 60 days, at most 1, else bills.
- **Result:** Sharpe +0.38 against ES's +0.35 from 2000 to 2026, with a drawdown of 30% against 58%; candidate.

## The claim

E-mini S&P 500 futures (ES) earn a higher Sharpe ratio when the position is scaled each day to a constant volatility than when it is held at a constant size. A daily rule that holds ES at the share that gives a 12% volatility a year on its last 60 days, never above 1, and holds bills with the rest, beats ES bought and held on the Sharpe ratio and on the drawdown, after costs.

## The mechanism

The leverage effect. Equity volatility rises after losses and stays high, but the expected return does not rise with it. So a position scaled by the inverse of recent volatility is small in the turbulent spells after a fall, when each unit of risk pays least, and large in calm spells. Selling after losses works like a short-horizon trend rule, so it also cuts the left tail. Harvey et al. find the Sharpe gain only for risk assets, equities and credit, and not for bonds, currencies or commodities. So the rule is tested on the equity future.

Who loses to it: the holders who keep a constant exposure through a volatility spike, and the buyers that the scaled position sells to as volatility rises.

## The sources

- Harvey, C. R., Hoyle, E., Korgaonkar, R., Rattray, S., Sargaison, M. and Van Hemert, O. (2018). *The Impact of Volatility Targeting.* The Journal of Portfolio Management 45(1), Fall 2018, 14–33. Reviewed in [`docs/literature/impact-of-volatility-targeting.md`](../../docs/literature/impact-of-volatility-targeting.md). Its S&P 500 futures test runs from 1988 to 2017 (Exhibit 8), with a Sharpe ratio of 0.50 unscaled and 0.59 scaled. Its sample end is 2017 and its publication 2018, as the source states them.
- Moreira, A. and Muir, T. (2017). *Volatility-Managed Portfolios.* The Journal of Finance 72(4). Reviewed in [`docs/literature/volatility-managed-portfolios.md`](../../docs/literature/volatility-managed-portfolios.md).
- Cederburg, S., O'Doherty, M. S., Wang, F. and Yan, X. (2020). *On the performance of volatility-managed portfolios.* Journal of Financial Economics. Reviewed in [`docs/literature/volatility-managed-portfolios-reply.md`](../../docs/literature/volatility-managed-portfolios-reply.md). It finds that the gain mostly fails in real time.
- This repo's paper [`papers/volatility-managed-spy`](../../papers/volatility-managed-spy/README.md) (#605) tested Moreira and Muir's monthly variance rule on SPY. None of its 12 variants reached a paper-trade verdict. The margin spread on borrowed cash took most of the uncapped rule's gain. This unit differs: it is daily, it scales by volatility and not variance, as Harvey et al. do, it holds the future, and it never borrows.

## The exact rule

- Ticker: ES (Yahoo's `ES=F`, the continuous front month).
- Score: `price`, so ES is always a candidate.
- Sizing: `weights: equal`, `side: long`, `gross: 1`, `target_volatility: target` with `target: 0.12`, over `window: 60` daily bars. The interpreter scales the book down to 12% a year on the last 60 bars, and never up. The rest earns the bill rate.
- Horizon: daily, so the share is reset each day.
- Benchmark: ES bought and held.
- The parameters are set here, before the test, and not tuned. Harvey et al. use an exponentially weighted volatility with a 20-day half-life. A 60-bar simple window has about the same centre of mass as a half-life of 20 to 30 days, and the literature review suggests a slower window to trade less. Their target is 10% with leverage. Without leverage, a 12% target, below ES's usual 15 to 20%, makes the scale bind most of the time.

## The result expected, and what refutes it

Expected: a Sharpe ratio about 0.1 above ES's, as in Harvey et al., and a much smaller maximum drawdown, because the share falls in 2008, 2020 and 2022. The mean return is lower than ES's, because the mean share is below 1.

Refuted if the Sharpe ratio after costs is at or below ES's over the whole span, or after the source's sample end (2018 on). The harness's deflated Sharpe ratio decides the verdict label.

**A bias to note.** The harness funds a futures position from cash (#1129). So a future held at share w earns its price change on w of capital, and only 1 − w earns bills, where a real holder earns bills on the whole collateral. This understates ES held at 1 by the bill rate a year, and understates the rule by w times the bill rate. The rule's mean share is below 1, so the bias favours the rule a little against its benchmark.

## The result

The test: `scripts/backtest.py es-vol-target`, on Yahoo's daily `ES=F` from 2000-12-14 to 2026-12-03 (6,556 periods), with idle cash at the three-month bill rate and UK tax.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.904 against the level 0.95, over 1 trial. StepM does not reject a zero alpha, and the mean excess over ES after costs and tax is below 0.

| Metric | Strategy, net | ES bought and held |
| --- | --- | --- |
| Total | +198.9% | +256.5% |
| A year | +4.3% | +5.0% |
| Volatility | 12.1% | 19.3% |
| Sharpe ratio | +0.26 | +0.25 |
| Max drawdown | −32.2% | −58.9% |

Its mean share of ES was 79%, and its beta to ES 0.57. Costs take 31% of its Sharpe ratio before costs, within Carver's limit of a third. The daily resizing turns the book over about 1.6 times a year.

**The thesis held only in part.** The scale cut the tail as Harvey et al. found: the drawdown fell from 59% to 32%. In the falls of 2007 to 2009 it lost 28.7% against ES's 58.9%, in 2020 20.4% against 34.7%, and in 2022 17.3% against 26.2%. But the Sharpe ratio rose by only 0.002, not the 0.1 that the source found, and that is within noise. The scale gave back in the rebounds what it saved in the falls. In 2020 it lost 0.9% where ES gained 12.8%: the share was smallest after the crash in March, when ES rose fastest. In 2009 it gained 12.8% against 20.4%.

**After the source.** The source's sample ends in 2017. Up to 2017 the rule's Sharpe ratio was +0.32 against ES's +0.22, close to the gain that the source found. From 2018 it was +0.56 against ES's +0.60, and its mean excess over ES was below 0. So the gain did not hold after the source, as Cederburg et al. found for the monthly rule in real time.

**Update (#1129).** After the harness stopped funding futures from cash, the 2000-12-14 to 2026-12-08 rerun moved the rule to **candidate** (DSR 0.973): +5.9% a year, Sharpe +0.38 and −30.3% max drawdown against ES's +6.9% a year, Sharpe +0.35 and −58.0% max drawdown.

## What it did without

- **Leverage.** Harvey et al. scale up in calm spells too. The interpreter scales a book down to its target and never up (#1429). A book with `gross` above 1 would pay the margin spread on its borrowed cash, which a future does not pay (#1129). So the rule holds at most one ES, and gets the tail benefit but not the full scale.
- **The bill rate on the collateral.** The harness funds a future from cash (#1129). The note in the thesis gives the bias: it favours the rule a little, and the rule still did not beat ES.
- **A back-adjusted series.** Yahoo's `ES=F` is the front month with an unstated roll, so each roll is a jump in the returns (#464). The roll jumps of ES are small, because its basis is only the carry of the index over the quarter.
- **An exponential weighting.** The source uses an exponentially weighted volatility with a 20-day half-life. The grammar's `target_volatility` reads a simple window, so the rule used 60 bars.

## Literature

The three sources that the thesis cites have reviews in `docs/literature/`, so no literature issue was opened.
