# Does Tax Change Which Strategy Is Best?

A strategy that is ranked by its pretax returns is ranked by a number that no investor keeps. Tax rules differ in how they treat holding periods, wash sales, futures, spread bets, bets and prediction-market contracts, so the same strategies could rank differently from one country to the next. We run eight synthetic strategies, each planned for the same expected pretax result, through the project's encoding of the UK, US, Australian, New Zealand and UAE rules for an individual investor, over ten tax years. The share of the pretax result that each keeps after tax ranges from 9% to 100%. A betting strategy keeps 9% after US tax, because the rules encoded here tax its winnings and deduct only 90% of its losses, while the UK, Australia and New Zealand exempt it. The UK and the USA order the strategies in opposed ways, with a Kendall's $\tau$ of −0.33 to −0.48 across five taxpayers, while the USA and Australia show no agreement either way. The extremes of each order hold for every taxpayer: in the USA, holds of more than a year come first and bets last, and in the UK, the exempt spread bets and bets come first. In this simulation, a ranking of strategies after tax holds for one regime, not in general.

**Status:** Published 2026-11-29. Changes since are in the addenda at the end.

## Introduction

A strategy's backtest reports its return before tax, yet its owner lives on what tax leaves. Tax is not a fixed share of the return. It depends on how long each position is held, whether a loss is followed by a rebuy, what kind of instrument is traded, and where the taxpayer lives. Two strategies with the same pretax result can therefore leave their owners very different amounts.

The literature studies one regime at a time. Chaudhuri et al. (2020) measure the after-tax value of harvesting losses for a US investor, and find that it varies widely with the market. No study we know of runs the same strategies through several countries' rules, to ask whether the order of the strategies survives the move from one regime to another.

This paper answers the project's seventh research question, how one strategy fares after tax under the UK, the USA, Australia, New Zealand and the UAE ([`docs/research-questions.md`](../../docs/research-questions.md), RQ7). The contributions are these:

- A measurement of the share of the pretax result that each of eight strategies keeps after tax, under five regimes, with the strategies planned for the same expected pretax result.
- A measurement of how far the regimes agree on the strategies' order, by Kendall's rank correlation.
- The same measurements for a smaller and a larger capital, and for lower and higher marginal rates.

## Related work

Chaudhuri et al. (2020) evaluate tax-loss harvesting for a US investor who tracks the 500 largest US stocks, from 1926 to 2018. They find that harvesting added about 1.1% a year after tax, and that its value is largest in a volatile market with high dispersion and low returns. The wash-sale rule cut that gain, to 0.85% a year in the authors' manuscript. Their study holds the strategy fixed and varies the market. This one holds the market's distribution fixed and varies the strategy and the regime.

The tax rules themselves are those that the project encodes in `open_familyoffice/tax.py` for the 2026 tax years. Each regime there names the government pages its rules come from. They are HMRC's capital gains pages for the UK, and the IRS's topics, publications and bulletins for the USA. They are the ATO's pages and ruling TR 2008/1 for Australia, and Inland Revenue's pages for New Zealand. The UAE levies no personal income tax.

## Method

**The regimes.** Each regime taxes an individual resident who is not a trader by profession, at the default marginal rates of `tax.REGIMES`, with the 2026 rules applied to every year:

- **UK:** income 40%, gains 24%. Net gains above a £3,000 exemption a year are taxed, and losses carry forward. A sale is matched first with a buy of the same asset on the same day, then with a buy in the next 30 days (bed and breakfast), then with the average cost of the pool. Spread bets and bets are exempt. Prediction-market contracts are taken as chargeable gains, since HMRC has no guidance.
- **USA:** income 32%, long-term gains 15%. Gains on positions held more than a year are long-term. Regulated futures are split 60% long-term and 40% short-term on their realised gains, with no marking to market at the year's end. A loss followed by a buy of the same asset within 30 days is deferred (a wash sale), for futures and spread bets as well as shares. A net capital loss offsets up to $3,000 of other income a year, which refunds tax at the income rate, and the rest carries forward as short-term. Betting and prediction-market winnings are income. The taxpayer itemizes, so their losses deduct up to 90% of them, capped at the winnings.
- **Australia:** income 39%. Net capital gains are income, after a 50% discount for assets held at least 12 months. Capital losses offset only capital gains, and carry forward. Bets are exempt for a recreational bettor. Prediction-market results are income, and their losses refund tax.
- **New Zealand:** income 33%. Every gain and loss of a strategy that buys to sell is income, so a loss refunds tax at the marginal rate and nothing carries forward. Bets are exempt, and prediction-market results are income.
- **UAE:** no tax on any of them.

The regimes' prediction-market treatments rest on no guidance in any country. `tax.py` takes the reading that charges tax, and says so in each result's notes. A spread bet held outside the UK is taxed as an ordinary security. The project's New Zealand FIF rules, for a portfolio of foreign shares over NZD 50,000, are not applied: the synthetic assets are treated as held to sell.

**The strategies.** Eight strategies trade on synthetic markets, each planned for an expected pretax result of 8% a year on its capital, with a volatility of 15% a year. Each roll buys the same amount of capital again, and a hold compounds only within itself. Prices follow daily returns with a normal distribution, over the 261 weekdays of each calendar year, with each strategy's daily mean set so that its holds expect 8% a year pro rata.

- **Buy and hold:** one purchase on the first day, sold on the last day of the ten years.
- **13-month hold:** a position held 273 weekdays, about 12.5 calendar months, then sold and replaced by a second asset, alternating, so that no rebuy is a wash sale.
- **Monthly rotation:** a position held 21 weekdays, rotating among three assets, so that each asset is bought again about two months after its sale.
- **Weekly round trips:** one asset bought on Monday and sold on Friday, every week.
- **Futures:** a regulated future, held a month and rolled.
- **Spread bet:** a spread bet on one asset, held a month and rolled.
- **Sports bets:** 400 bets a year at decimal odds of 2, with a stake of 750 and an edge of 2.7% at 100,000 of capital, for the same expected result and volatility.
- **Prediction contracts:** the same bets, with the same random draws, taxed as prediction-market contracts.

The weekly, futures and spread-bet strategies sell the day before they buy the same asset again. That keeps the UK's same-day rule out of them, but not its 30-day rule or the US wash-sale rule, which both apply to their rolls.

**Tax.** Each regime's dates are shifted so that the window starts on the first day of its own tax year, and holds exactly ten of its tax years. Each strategy's trades and payoffs run through the regime's rules, year by year, with its losses carried forward (`tax.after_tax`). Losses still carried at the end are lost, and the study records them. Costs, dividends and currency are left out. The default capital is 100,000 in the regime's own currency.

**The keep rate.** A strategy's keep rate under a regime is its mean after-tax result over its mean pretax result, over 200 replicates of ten years. With the same planned pretax result, the keep rates order the strategies by tax. The realised pretax results differ by sampling noise, from 7.4% to 8.8% a year, and a strategy whose tax depends on its turnover, not its profit, keeps a share that moves with that noise. Each keep rate has a 95% bootstrap interval over the replicates.

**Agreement.** For each pair of the four regimes that tax, Kendall's $\tau_b$ compares their orders of the eight strategies. A pair of strategies counts as tied in a regime when their keep rates' intervals overlap, so that simulation noise orders no pair. With more replicates the intervals narrow, so the ties, and $\tau$, depend on the replicate count. New Zealand taxes every strategy but the bets at one rate, so its order has two levels: the bets, then the rest. Its $\tau$ with any other regime says only where that regime puts the bets.

**The variants.** The default taxpayer has 100,000 of capital. The study repeats every measure at 25,000 and 1,000,000, where fixed amounts such as the UK's £3,000 exemption and the US $3,000 offset weigh more or less, and at lower and higher marginal rates:

- **Lower rates:** UK 20% and 18%, USA 22% and 15%, Australia 30%, New Zealand 30%.
- **Higher rates:** UK 45% and 24%, USA 37% and 20%, Australia 45%, New Zealand 39%.

**The setting.** The markets are synthetic, and no real strategy was tried. A first run used 252 days a year for 261 weekdays, and left out the day between a sale and the next purchase. It also gave the bets and the prediction contracts different draws, and the UK a partial first tax year. A second agent's review found these, and the run reported here removes them (Appendix A). The seeds are set in the code.

## How much does each regime keep?

**Question.** What share of the planned pretax result does each strategy keep after tax, under each regime?

**Result.** The keep rates range from 9% to 100% for the default taxpayer (Table 1, Figure 1):

- **USA.** Holds of more than a year keep the most of the taxed strategies: 84.5% for buy and hold and 85.0% for the 13-month hold, taxed at the 15% long-term rate. The monthly, weekly and spread-bet strategies keep 66.3% to 67.2%, taxed as income at 32%. Futures keep 77.5%, between the two, from the 60/40 split. The bets and the prediction contracts keep 9.0%, with an interval of 3.4% to 13.5%.
- **UK.** Spread bets and sports bets keep all of their result, because they are exempt. The share strategies keep 75.7% to 81.6%, and buy and hold keeps the least of them, because its one sale uses one year's exemption in ten. Prediction contracts keep 79.9%.
- **Australia.** Bets keep all of their result. Buy and hold keeps 79.6% and the 13-month hold 77.4%, after the 50% discount. The strategies that hold for less than a year keep 57.4% to 59.0%, and prediction contracts 61%.
- **New Zealand.** Every strategy keeps 67%, the complement of its 33% rate, except the exempt bets, which keep all.
- **UAE.** Every strategy keeps all of its result.

**Table 1.** Each strategy's realised pretax result a year and its keep rate under each regime that taxes, for the default taxpayer at 100,000. Each keep rate is the mean after-tax result over the mean pretax result, over 200 replicates of ten years. The UAE keeps 100% of each.

| Strategy | Pretax a year | UK | USA | Australia | New Zealand |
| --- | --- | --- | --- | --- | --- |
| buy and hold | 7.9% | 75.7% | 84.5% | 79.6% | 67.0% |
| 13-month hold | 8.0% | 78.2% | 85.0% | 77.4% | 67.0% |
| monthly rotation | 8.2% | 79.3% | 66.3% | 57.4% | 67.0% |
| weekly round trips | 8.6% | 78.8% | 66.4% | 59.0% | 67.0% |
| futures | 8.1% | 81.6% | 77.5% | 58.4% | 67.0% |
| spread bet | 8.4% | 100.0% | 67.2% | 58.0% | 67.0% |
| sports bets | 8.1% | 100.0% | 9.0% | 100.0% | 100.0% |
| prediction contracts | 8.1% | 79.9% | 9.0% | 61.0% | 67.0% |

**Figure 1.** Each strategy's keep rate, after-tax over pretax result, under the UK, US, Australian and New Zealand rules, with 95% intervals over 200 replicates. The regimes appear one at a time. The grey line is 1, the UAE.

![Each strategy's keep rate under each regime](media/keep-rates.svg)

The US betting result needs explaining. A strategy that bets 400 times a year at an edge of 2.7% wins about 154,000 on its winning bets and loses about 146,000 on its losing ones, for a pretax result of about 8,000. The rules encoded here tax the winnings as income, and deduct only 90% of the losses: about 131,400. So about 22,600 is taxed at 32%, a tax of about 7,200, or about 90% of the pretax result. At the higher rates, the bets keep −5.8%, with a 95% interval of −12.1% to −0.3%: the tax exceeds the profit. Under these rules, a betting strategy's tax grows with its turnover, not only with its profit.

Losses left over at the end are small but not zero. For the default taxpayer, the mean losses still carried after ten years are up to 9.5% of the capital, for the UK's 13-month hold, and they are lost. New Zealand carries none, because it refunds each loss in the year.

## Do the regimes agree on the order?

**Question.** Do two regimes order the eight strategies the same way?

**Result.** Not in general (Figure 2). For the default taxpayer, Kendall's $\tau$ between the UK and the USA is −0.48. The USA puts the long holds first and the bets last, while the UK puts the exempt bets and spread bets first and buy and hold last. The UK and Australia show a weak opposition, at −0.17, and the USA and Australia none, at 0.00. The three pairs with New Zealand say only where the other regime puts the bets: 0.55 with Australia and 0.47 with the UK, which both exempt them, and −0.47 with the USA, which taxes them most.

**Figure 2.** Kendall's $\tau$ between each pair of regimes' orders of the eight strategies, for the default taxpayer (bars) and the four other variants (dots). A pair of strategies counts as tied when their intervals overlap. New Zealand's order has two levels, the bets and the rest.

![The rank agreement between each pair of regimes](media/rank-agreement.svg)

The signs hold across the variants, though the sizes move. Over all five variants, $\tau$ between the UK and the USA is −0.33 to −0.48, and between the UK and Australia −0.09 to −0.19. Between the USA and Australia it is −0.04 to 0.04.

## Does the taxpayer change the answer?

**Question.** Do the keep rates and the orders change with the size of the capital and the marginal rate?

**Result.** In the code, the capital acts only through two fixed amounts, the UK's £3,000 exemption and the US $3,000 offset. So it moves mainly the UK's share strategies (Table B1). At 25,000 of capital, the exemption covers more of each year's gains, and those keep rates rise to 78.0% to 91.6%. At 1,000,000 the exemption is negligible, and they fall to 74.3% to 76.3%. At that capital, the 13-month hold and buy and hold tie within their intervals in the UK. The US bets keep 6.8% at 25,000 and 4.0% at 1,000,000. Their tax is proportional to the capital, so their expected keep rate is the same at every capital, and these differences are noise.

The marginal rate moves every keep rate, but not the extremes of each order. At the lower rates, the US bets keep 39.1%, and at the higher rates −5.8%. In every variant, the USA puts its long holds near the top and its bets at the bottom, and the UK puts its exempt instruments at the top.

## Discussion

The results suggest that, in this simulation, a strategy's ranking after tax is a statement about a regime as well as about a strategy. Buy and hold and the bets keep 84.5% and 9.0% of the same planned pretax result in the USA, and 75.7% and 100% of it in the UK. A comparison of the strategies by their pretax results would be complete only for the UAE's taxpayer.

The results point to the instrument and the holding period as the features that separate the strategies most, since the exempt instruments and the long holds sit at the extremes of the orders. The study does not switch any rule off, so it does not attribute the spread to one rule. In particular, it does not measure the wash-sale and bed-and-breakfast rules' own effect. Chaudhuri et al. (2020) found that the wash-sale rule cut harvesting's gain from 1.10% to 0.85% a year in the authors' manuscript, which suggests that it can matter for a strategy built to harvest losses.

This bears on the project's own evaluations. An evaluation that reports a strategy after tax must name the regime and the taxpayer, as `tax.py` requires, and a ranking after tax holds for that taxpayer. An after-tax edge also needs a benchmark taxed the same way.

## Limitations

- **Synthetic strategies.** The eight strategies are stylised, on one synthetic market, with the same planned pretax result. Real strategies differ in their pretax results too, and those differences can outweigh tax.
- **One reading of the rules.** The rules are those that `tax.py` encodes for 2026, applied to every year. Prediction-market contracts have no guidance in any regime, and `tax.py` takes the reading that charges tax, where a range of readings would be fairer. A trader by profession, a company, a taxpayer who doesn't itemize, or a tax-advantaged account would be taxed differently.
- **No time value.** The keep rate sums ten years without discounting, so it leaves out the value of deferring tax, which favours buy and hold where gains are deferred.
- **Losses left over.** Losses still carried after ten years are lost, which understates the keep rate of strategies that end with carried losses.
- **No costs, dividends or currency.** The study leaves out trading costs, dividends and their withholding tax, and currency conversion.
- **Ties and replicates.** The rank correlations count overlapping intervals as ties, so they depend on the replicate count.

## Conclusion

The same eight strategies, planned for the same pretax result, keep between 9% and 100% of it after tax, depending on the regime. The UK and the USA order them in opposed ways, while each regime's extremes, its exempt instruments and its long holds, hold across taxpayers. In this simulation, a ranking of strategies after tax holds for one regime and one taxpayer, and an evaluation that ranks strategies must say which.

## References

- Chaudhuri, S. E., Burnham, T. C., & Lo, A. W. (2020). *An empirical evaluation of tax-loss-harvesting alpha*. Financial Analysts Journal, 76(3), 99–108. [doi.org/10.1080/0015198X.2020.1760064](https://doi.org/10.1080/0015198X.2020.1760064).

## Appendices

### Appendix A: Reproduce

The study needs no data. Every number in this paper comes from one script, with its seed set to 34:

```bash
uv run python scripts/tax_ranking_study.py
uv run python scripts/paper_figures.py
```

The first command writes `papers/after-tax-ranking/results.jsonl`, one line per variant and strategy, and one line of rank correlations per variant. It takes several minutes on 8 processes. The second draws the two figures, through `scripts/tax_figures.py`. The tax rules are `open_familyoffice/tax.py` and `open_familyoffice/matching.py`, as they stand at this paper's commit, and their docstrings name each rule's source.

The maintainer chose the research question. Claude Opus 5.5, as an agent of the project, designed the study, wrote its code and figures, and wrote this paper. A second agent, which did not write it, reviewed a first draft against the code, the results and the review pages. Its findings led to the new calendar and drift, the shared draws for the bets, the exact ten tax years, the record of carried losses, and corrections of the method and the claims.

### Appendix B: Every variant

**Table B1.** Each variant's realised pretax result a year and its keep rates, by strategy and regime, over 200 replicates of ten years. The UAE keeps 100% of each.

| Variant | Strategy | Pretax a year | UK | USA | Australia | New Zealand |
| --- | --- | --- | --- | --- | --- | --- |
| default | buy and hold | 7.9% | 75.7% | 84.5% | 79.6% | 67.0% |
| default | 13-month hold | 8.0% | 78.2% | 85.0% | 77.4% | 67.0% |
| default | monthly rotation | 8.2% | 79.3% | 66.3% | 57.4% | 67.0% |
| default | weekly round trips | 8.6% | 78.8% | 66.4% | 59.0% | 67.0% |
| default | futures | 8.1% | 81.6% | 77.5% | 58.4% | 67.0% |
| default | spread bet | 8.4% | 100.0% | 67.2% | 58.0% | 67.0% |
| default | sports bets | 8.1% | 100.0% | 9.0% | 100.0% | 100.0% |
| default | prediction contracts | 8.1% | 79.9% | 9.0% | 61.0% | 67.0% |
| small | buy and hold | 7.9% | 78.0% | 85.0% | 79.7% | 67.0% |
| small | 13-month hold | 7.5% | 89.4% | 88.9% | 77.6% | 67.0% |
| small | monthly rotation | 8.5% | 91.6% | 67.7% | 58.1% | 67.0% |
| small | weekly round trips | 7.6% | 84.4% | 66.6% | 57.3% | 67.0% |
| small | futures | 8.3% | 90.6% | 78.5% | 58.3% | 67.0% |
| small | spread bet | 8.6% | 100.0% | 68.5% | 58.5% | 67.0% |
| small | sports bets | 7.8% | 100.0% | 6.8% | 100.0% | 100.0% |
| small | prediction contracts | 7.8% | 91.9% | 6.8% | 61.0% | 67.0% |
| large | buy and hold | 8.8% | 75.3% | 84.5% | 79.9% | 67.0% |
| large | 13-month hold | 7.9% | 74.5% | 83.0% | 77.7% | 67.0% |
| large | monthly rotation | 7.9% | 74.3% | 65.1% | 57.3% | 67.0% |
| large | weekly round trips | 8.2% | 75.9% | 66.1% | 58.9% | 67.0% |
| large | futures | 8.1% | 76.3% | 76.2% | 57.8% | 67.0% |
| large | spread bet | 8.0% | 100.0% | 66.1% | 58.0% | 67.0% |
| large | sports bets | 7.5% | 100.0% | 4.0% | 100.0% | 100.0% |
| large | prediction contracts | 7.5% | 74.7% | 4.0% | 61.0% | 67.0% |
| lower rates | buy and hold | 8.7% | 81.7% | 84.4% | 84.3% | 70.0% |
| lower rates | 13-month hold | 7.9% | 84.0% | 84.6% | 82.9% | 70.0% |
| lower rates | monthly rotation | 8.2% | 84.5% | 76.8% | 67.3% | 70.0% |
| lower rates | weekly round trips | 8.0% | 84.1% | 76.6% | 68.3% | 70.0% |
| lower rates | futures | 7.7% | 86.4% | 81.0% | 67.3% | 70.0% |
| lower rates | spread bet | 7.4% | 100.0% | 76.5% | 67.0% | 70.0% |
| lower rates | sports bets | 8.4% | 100.0% | 39.1% | 100.0% | 100.0% |
| lower rates | prediction contracts | 8.4% | 84.6% | 39.1% | 70.0% | 70.0% |
| higher rates | buy and hold | 8.6% | 75.7% | 79.4% | 76.5% | 61.0% |
| higher rates | 13-month hold | 8.3% | 79.2% | 80.0% | 74.8% | 61.0% |
| higher rates | monthly rotation | 7.5% | 79.3% | 60.9% | 50.4% | 61.0% |
| higher rates | weekly round trips | 7.5% | 78.9% | 60.7% | 52.1% | 61.0% |
| higher rates | futures | 7.9% | 81.9% | 72.0% | 51.4% | 61.0% |
| higher rates | spread bet | 8.2% | 100.0% | 61.2% | 51.1% | 61.0% |
| higher rates | sports bets | 8.0% | 100.0% | -5.8% | 100.0% | 100.0% |
| higher rates | prediction contracts | 8.0% | 79.8% | -5.8% | 55.0% | 61.0% |
