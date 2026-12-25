# An Empirical Evaluation of Tax-Loss-Harvesting Alpha

**Citation.** Shomesh E. Chaudhuri (MIT Laboratory for Financial Engineering), Terence C. Burnham (Argyros School of Business, Chapman University) and Andrew W. Lo (MIT Laboratory for Financial Engineering and Santa Fe Institute). "An Empirical Evaluation of Tax-Loss-Harvesting Alpha". *Financial Analysts Journal* 76(3), 2020, pp. 99–108. [doi.org/10.1080/0015198X.2020.1760064](https://doi.org/10.1080/0015198X.2020.1760064). Working paper: [SSRN 3351382](https://ssrn.com/abstract=3351382), and the authors' manuscript of 26 January 2020 on [MIT DSpace](https://dspace.mit.edu/handle/1721.1/135992), CC BY-NC-SA. The MIT Laboratory for Financial Engineering funded the work. The paper states no conflict of interest and releases no code. The data are CRSP's, which need a licence. **A mismatch:** summaries of the journal version give 1.08% a year, and 0.82% with the wash-sale rule. The manuscript I read gives 1.10% and 0.85%.

**Status.** **Planned.** `open_familyoffice/costs/tax.py` (#9) taxes a year's trades under five regimes, and #87 will report each evaluation after tax. This paper shows what an after-tax comparison must hold fixed, and how much of an after-tax edge is tax, not skill.

**Read.** Read on 2026-11-27 through a subagent, from the authors' manuscript of January 2020, 26 pages. It read the whole text in the authors' words. Its tables are images, which it transcribed. I checked Table 5 against the image, and the quotes against the text. I saw Figures 1 and 2 only through their captions. I did not read the journal version, whose numbers differ a little.

## Summary

**Claim.** Harvesting losses in a portfolio that tracks the 500 largest US stocks added about 1.10% a year after tax from 1926 to 2018. The gain varies widely by period, and it is largest in volatile, dispersed markets with low returns.

**Method.**

- **The portfolio.** The 500 largest US common stocks by market value, weighted by value and rebalanced monthly, July 1926 to June 2018, from CRSP. There are four periods of 23 years.
- **The harvest.** Each month, sell every tax lot below its cost and buy the same shares back at once, highest cost first. There is no threshold.
- **The wash-sale variant.** The proceeds stay in cash for a month before the buy-back, which the authors call "a lower bound on performance".
- **Taxes.** 35% on short-term gains and dividends, and 15% on long-term gains, held constant over the 92 years. The tax saved is reinvested at once, which assumes other gains to offset.
- **The measure.** The alpha against a passive benchmark that harvests nothing, after the tax due on liquidation at the end. The investor adds 1% of the portfolio a month.
- **A check.** A CAPM simulation of 500 stocks over 92 years, 1,000 times, with its median reported.

**Findings, as the source reports them.** Annual tax alpha, in percent.

| Setting | Number | Value |
| --- | --- | --- |
| 1926–2018, after liquidation tax (Table 1) | alpha, and before liquidation | 1.10, 1.47 |
| The four periods (Table 1) | alpha | 2.29, 0.57, 1.04, 0.83 |
| 1926–2018, one rate on all gains (Table 2) | alpha at 20%, 35%, 50% | 0.31, 0.51, 0.67 |
| 1926–2018, monthly flows of −1%, 0%, 1%, 2% (Table 3) | alpha | 0.60, 0.73, 1.10, 1.27 |
| 1926–2018, rates of (20, 0), (35, 15), (50, 30) (Table 4) | alpha | 0.86, 1.10, 1.32 |
| 1926–2018, with the wash-sale rule (Table 5) | alpha | 0.85 |
| The CAPM simulation, without and with it | alpha | 1.15, 0.96 |
| Trading costs at 32% turnover | alpha net of costs | 0.94 |

The authors write that "the ideal environment for tax-loss harvesting is a volatile stock market with high dispersion and low overall market returns". They add that the tax alpha "is highly variable and may be most available at times when it has the least value".

## Where the claims go beyond the evidence

**One path, no errors.** The result is one 92-year history in four windows. There are no standard errors, no intervals and no test. The simulation reports only its median.

**The value depends on gains to offset.** The model reinvests each tax saving at once, which needs other gains in the same year. The authors say that "in an environment without any gains, however, the tax losses will have no immediate value". The US limit of $3,000 against income, and carry-forward, are not modelled.

**Constant 2018-style rates over 92 years.** US rates changed many times since 1926. The paper holds them fixed, so its historical windows don't show what an investor then would have saved.

**The wash-sale case isn't a real harvest.** Buying the same stock back after a month leaves the portfolio out of the market for that month. A real harvest buys a similar stock at once, which adds tracking error. The paper names this and does not measure it.

**Survivorship and delistings are not discussed.** The universe is rebuilt monthly from CRSP, which suggests delisted stocks are kept. The paper doesn't say how delisting returns enter.

**Credit.** The authors report the result before and after liquidation, by period, by rate, by flow and with the wash-sale rule. They state the dependence on gains to offset and on the market's path, and they subtract a cost estimate.

## Use in this repo

**An after-tax edge can be tax, not skill.** Harvesting earned about 1% a year from taxes alone. If #87 reports a strategy after tax, it must compare with a benchmark taxed the same way: same regime, same profile, same liquidation rule. Otherwise a strategy that realises losses often looks better than one that holds. The verdict (#12) should judge skill before tax, and report tax separately.

**The regimes in `tax.py` decide whether harvesting is worth anything.**

- **US:** `matching.first_in(wash=True)` defers a loss when the same asset is bought back within 30 days. That is the paper's wash-sale case, which cut the alpha from 1.10% to 0.85%.
- **UK:** `matching.uk_matching` matches a sell with a buy-back in the next 30 days. A bed-and-breakfast harvest realises no loss at all.
- **Australia:** no mechanical rule, but Part IVA can cancel a loss from a sale and buy-back (TR 2008/1). `tax.py` notes this.
- **New Zealand:** a strategy that buys to sell is on revenue account, so a loss already offsets income when it happens. Harvesting adds only timing.
- **UAE:** no personal tax, so nothing to harvest.

So a harvesting rule is a strategy parameter whose value differs by regime. Its result must name the regime.

**Losses need gains, and `tax.py` tracks that.** The paper's alpha assumes each loss is used at once. `tax.after_tax` returns the losses carried forward, so an evaluation can show how much of a loss was used. #87 should report the carried losses beside the after-tax result.

**Liquidation changes the answer.** The alpha fell from 1.47% to 1.10% when the deferred tax was charged at the end. An after-tax evaluation must state whether it charges the tax on unrealised gains at the end, and `tax.py` charges only realised ones. #87 should add the liquidation case, or say that it leaves it out.

**Start dates matter.** The alpha ran from 0.57% to 2.29% by period. An after-tax result over one window says little about another, the same lesson as for decay (`strategy-decay.md`).
