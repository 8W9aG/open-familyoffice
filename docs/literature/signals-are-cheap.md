# Signals Are Cheap, Trading Is Not: Why Vibe Trading Is Harder Than Vibe Coding

**Citation.** Haochuan Wang (MIT). "Signals Are Cheap, Trading Is Not: Why Vibe Trading Is Harder Than Vibe Coding". SSRN working paper, [abstract 7734982](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7734982), DOI [10.2139/ssrn.7734982](https://doi.org/10.2139/ssrn.7734982), 21 pages. Preprint, no venue given. SSRN's page dates it 15 November 2026, but the PDF's own metadata says 20 November. The paper names a script and a pre-registration file, with its hash, but gives no link to a repository. The stock data are CRSP's, which aren't free. It states no funding and no use of tools.

**Status.** **Planned.** #1390 would measure how fast a strategy's return falls when its entry is late. That is the input that the paper's formula needs. No code in the repo uses the paper.

**Read.** Read on 2026-12-19 from the maintainer's PDF, extracted with `pdftotext`. A language model read the whole text, with Appendices A and B and Tables 1 to 12. Figures 1 and 2 came through as captions and labels only. That model also recomputed Table 1, the worked examples of Rules 1 to 4 and the constant of Proposition 4. All of them agree with the paper. It didn't recompute Rule 5 or the empirical tables. The PDF is not in the repo.

## Summary

**Claim.** Language models make signals cheap. What stays scarce is the ability to trade on them, because a fund's own orders move the price. The share of a backtest's profit that a fund keeps depends on two speeds. One is how fast the signal fades. The other is how fast the fund can build its position.

**Method.**

- **The model.** One stock, hedged against common factors, in continuous time. The fund earns the signal and pays a penalty for variance, with risk aversion γ. It also pays a cost that grows with the square of its trading speed.
- **The kept share.** The fund's risk-adjusted profit with trading costs, divided by the risk-adjusted profit with no costs.
- **The two times.** The signal's half-life is h. The fund's halfway time T is the time it needs to close half the gap to its target. T grows with the square root of the fund's size.
- **The five rules:**
  1. A fund that reacts to an exponential signal keeps (h / (h + T))². A fund that knows the signal in advance keeps h / (h + T).
  2. For a signal of any shape, the fund keeps the slow part.
  3. If the signal is over within a window of length τ, the kept share has a cap that needs no shape. For a fund that reacts, the cap is (2ωτ/π)², with ω = ln 2 / T.
  4. A fast signal has a maximum value in dollars. It depends on the stock and the signal, not on the fund's size.
  5. Under square-root impact, the fund trades a larger signal faster, and keeps more of it.
- **What is new.** The author takes the trading policies from Gârleanu and Pedersen (2013) and Bank et al. (2017). The paper calls Rules 1 and 2 restatements, and claims Rules 3 to 5.
- **The example.** The same-day reversal of large overnight moves in US stocks. The data are CRSP's daily file, with 44,933 events from August 2011 to 2022 and a holdout of 15,033 events from 2023 to 2025. Impact follows the square-root law with a constant of 0.6. The quadratic cost matches it at 1% of the day's volume. The standard errors allow for clusters by date and by month.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Rule 1 | kept by a fund as fast as its signal, and by one three times slower | 25% and 6.2% |
| Table 1, mid-sized stock, γ = 80 | halfway time at $10M, $100M, $1B and $10B | 1.3, 4.1, 13 and 41 days |
| Table 1, $100M fund | kept at a half-life of 1, 5 and 20 days | 3.8%, 30% and 69% |
| Table 3, 2011–2022 | share of the overnight move that reverses in the session | 5.5% (t = 5.7), 31 bp |
| Table 3, 2023–2025 | the same, in the holdout | 0.3% (t = 0.2) |
| Table 4, $100M, γ = 80 | kept share at the decay floor, by size group | 0.55% to 1.3% |
| Table 5, $100M | profit a year with no costs, with quadratic cost, with square-root cost | $122M, $1.5M and $1.4M |
| Table 5, $10B | the same | $12.2B, $1.8M and $2.2M |

## Where the claims go beyond the evidence

**"At most" holds only inside a model.** The abstract says that a $100M fund "could have kept at most about 1–2%". That figure assumes a quadratic cost, γ = 80 and one exponential decay rate for all events. Appendix B.2 says that "The quadratic bound does not survive as a bound". Under the square-root law, the kept share of a mean event is above it in 81% of the cases. With other settings in the paper, the figure reaches 7.0%.

**The dollar cap moves by more than ten times with the assumptions.** The headline is $1.5M a year. Table 8 gives $24M for a signal with any fading shape, when the reversal is proportional to the move. Appendix B.3 adds that a slow 3.9% of events could raise the cap for mid-sized stocks by 8 times. The author states both, but the abstract states neither.

**The title's subject has no test.** The paper tests no strategy that a language model wrote, and it measures none of their half-lives. The author says so. The claim that mass generation pushes towards fast signals is an argument.

**The example fails its own holdout.** The author says this plainly, and calls the example a demonstration. The paper also finds that about two fifths of the reversal could be noise in the opening price.

**The kept share depends on a benchmark that no one can trade.** With no costs, the fund would buy about a whole day's volume at the open. A small share of an impossible profit says little alone. The paper gives dollars beside it for that reason.

**The risk aversion is a choice.** T falls with the square root of γ. For mid-sized stocks, the kept share goes from 0.36% to 4.1% as γ goes from 20 to 320. The paper gives no way to choose γ for a real fund.

**Costs that matter to a small fund are absent.** The model has no spread, fee or commission, and it assumes that each trade's impact is gone by the next day. The author states that the figures are upper limits for this reason.

**Credit to the author.** The paper reports that the author committed each specification before its run, and ran the holdout once. It credits earlier work rule by rule.

## Use in this repo

**It agrees with Gârleanu and Pedersen.** [`dynamic-trading-transaction-costs.md`](dynamic-trading-transaction-costs.md) gives the same two-part policy: aim below the full target for a fast signal, and trade part of the way. Wang's fraction h / (h + T) is that aim for one signal. A numerical solver written for this review gives 25% and 6.25% for the two cases of Rule 1, as the formula does.

**It agrees with Webster on what impact takes.** [`price-impact-handbook.md`](price-impact-handbook.md) says that an optimal order pays two-thirds of its paper profit under square-root impact. Wang's simple trade, in at the open and out at the close, keeps one third at its best size. The two differ on decay. Webster quotes impact that lasts for weeks, and Wang assumes none after a day. So Wang's figures are too high for a fund that trades the same way for days.

**The repo already has Rule 4, as its capacity report.** `open_familyoffice/fees/capacity.py` finds the capital at which square-root impact takes the whole edge (#1382). It notes that the capital of the most profit is 2.25 times smaller. Wang's simple trade gives the same 2.25. The repo's report uses each run's own fills, volumes and volatility, so it needs no γ and no size group.

**A test on the repo's own strategies.** This review read the cached runs of 275 strategies that trade only US-listed stocks and funds and have a capacity figure. It ran no backtest, so this adds no trial.

- **The half-life.** It is the lag at which the autocorrelation of the held weights falls to one half. This measures how long a position lasts, not how long the forecast lasts. The two can differ, for example when a rule holds for a fixed time.
- **The halfway time.** It is the paper's 4.1 days for a $100M fund in a mid-sized stock, scaled by the square root of the capital. At the harness's $100,000, it is 0.13 days.

| Group | Strategies | Median half-life | Median kept at $100,000 | At $100M | Keep under half at $100,000 | At $100M |
| --- | --- | --- | --- | --- | --- | --- |
| Candidate or paper trade | 48 | 41 days | 99% | 83% | 0 | 6 |
| Rejected | 227 | 14 days | 98% | 59% | 31 | 108 |

**At the repo's capital, impact from slow trading is not the obstacle.** Most strategies keep nearly all of their profit under this model. The spread and the fee decide the fast ones, and the paper leaves both out.

**It would not work as a screen on draws.** At $100,000, a pass level of one half flags 31 strategies. The harness rejected all 31, and 27 of them had no profit left after the costs it already charges. So the screen finds little that the backtest doesn't. It also misjudges liquid funds. `pre-fomc-drift-hourly` trades SPY with a half-life of 0.35 days. At $10M, the paper's setting for a mid-sized stock gives it a kept share of 4%, but its recorded capacity is $66M. SPY trades about a thousand times more than such a stock. A pass level would also be a new choice with no evidence for its value.

**It should not be a row in the tearsheet.** Over the 182 strategies with a capacity above zero, the paper's half-capacity and the recorded capacity have a rank correlation of 0.53. The middle 80% of their ratios runs from 0.003 to 13. The capacity report is the better number, because it reads each ticker's own volume. A second figure for the same question, with a chosen γ, would add doubt and no information.

**What would help is the signal's own half-life.** #1390 reruns a strategy with its entry 1, 2 and 3 bars late. The kept share at each delay measures the decay directly, with the repo's real costs and with no model of impact. That is the paper's first question, answered better than the weights can. A comment on #1390 gives this and the paper's formula.

**Rule 5 supports the repo's form of impact.** The square-root law is the form in `open_familyoffice/fees/impact.py`, and #3492 sets its constant. Wang uses 0.6, from Kyle and Obizhaeva (2016). That is close to the 0.5 that #3492 proposes.

**No-trade bands stay as they are.** The quadratic cost leads to trading part of the way. The repo's main costs are linear, and for those a band is right. #1640 built the band, and nothing in this paper changes it.

**This review opens no new issue.** #1390 and #3492 hold the work.
