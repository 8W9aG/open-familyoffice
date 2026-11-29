# Pairs Trading: Performance of a Relative-Value Arbitrage Rule

**Citation.** Evan Gatev, William N. Goetzmann and K. Geert Rouwenhorst. "Pairs trading: Performance of a relative-value arbitrage rule". *Review of Financial Studies* 19(3), 2006, pp. 797–827. [doi.org/10.1093/rfs/hhj020](https://doi.org/10.1093/rfs/hhj020). Working paper: [NBER w7032](https://www.nber.org/papers/w7032), March 1999. The journal details come from Crossref. The working paper's title page is an image, so its affiliations and any funding statement couldn't be read, and Crossref lists none. The data are CRSP daily returns and Ibbotson's factors, which need licences. No code is shared.

**Status.** **Planned.** #425 lists a daily pairs-trading strategy that rests on this paper. #641 first reviews Do and Faff (2010), which tests the rule after this paper's sample. No code in the repo uses the paper yet.

**Read.** Read on 2026-11-29 from the NBER working paper of March 1999, 35 pages. I extracted its text and read Sections I to V, and Tables I to III, in the source's own text. I read the text's account of Tables IV to VI, not the tables themselves. I didn't see the figures, so the decline in profits is as the text describes it. I didn't read the 2006 journal version, whose sample runs to 2002, so every number below is the working paper's, to 1997.

## Summary

**Claim.** Pairs of stocks whose prices moved together for a year can be traded for the next six months. Short the one that rose, and buy the one that fell, when they diverge. This earned about 12% a year on committed capital before costs, from 1962 to 1997. The profit isn't a reward for market risk, and it isn't plain short-term reversal. It survives a conservative estimate of costs, but it fell sharply toward the end of the sample.

**Method.**

- **Formation, 12 months.** Drop every CRSP stock with a day of no trade in the period. Build each stock's total-return index, with dividends reinvested, normalised to start at 1. Pair each stock with the one whose normalised price path has the smallest sum of squared differences from it.
- **Trading, the next 6 months.** Take the 5 or 20 pairs with the smallest distance, or pairs 101 to 120. Open a position when the pair's prices diverge by more than two standard deviations of their spread, as measured in formation. Close at the next crossing of the two prices, or at the end of the six months. Each position is \$1 short in the higher stock and \$1 long in the lower.
- **Portfolios.** A new set of pairs starts each month, so six overlapping portfolios run at once. Returns are on committed capital, which counts every pair, or on the capital in use, which counts only the pairs that opened.
- **The bid-ask check.** Panel B of Table I opens and closes one day after each signal, which removes the bounce between bid and ask prices.
- **Sectors and a null.** Pairs are also matched within four S&P sectors. A bootstrap of random pairs within sectors tests whether plain reversal explains the profit.
- **Risk.** Monthly returns are regressed on the Fama–French factors and on Ibbotson's factors. Standard errors are Newey–West.

**Findings, as the source reports them.** Six-month excess returns on committed capital, February 1963 to December 1997, 408 portfolios, unless stated.

| Setting | Number | Value |
| --- | --- | --- |
| Top 5 pairs, no waiting (Table I, Panel A) | mean, t | 5.98%, 9.14 |
| Top 20 pairs, no waiting | mean, t | 6.01%, 10.89 |
| All pairs, about 1,870 (Panel A) | mean, t | 4.10%, 10.70 |
| Top 5 pairs, one day's wait (Panel B) | mean, t | 3.68%, 7.26 |
| Top 20 pairs, one day's wait | mean, share of periods below 0 | 3.96%, 16% |
| Top 5 pairs | round trips a pair, months open (Table II) | 2.4, 3.8 |
| Top 5 pairs | position opens at a divergence of | 3.99% |
| Top 20, one day's wait (Table III) | annual excess return, volatility, Sharpe ratio | 8.02%, 3.80%, 2.13 |
| The same | monthly serial correlation | 0.34 |
| S&P 500, same period | annual Sharpe ratio | 0.41 |
| Top 20, Fama–French | monthly intercept, t | 0.61%, 11.85 |
| Top 5 pairs | worst week, worst month | −11.18%, −15.93% |
| The cost implied by waiting a day | a round trip, an effective spread | 83 bps, 42 bps |
| After that cost, top 5 to all pairs | six-month net excess return | 1.68% to 0.88% |

## Where the claims go beyond the evidence

**The costs are a lower bound, and the net result is thin.** The cost comes from the drop when trades wait a day: 83 bps a round trip. The authors call it "a conservative estimate (lower bound)". At 2.4 round trips, it takes 200 bps of each six months, leaving 0.88% to 1.68%. Those figures are the one-day wait's, from Panel B. They charge no short-borrow fee and no market impact. The authors also find that the two-standard-deviation trigger opens some pairs "too soon" to cover costs.

**The Sharpe ratios are overstated.** Table III's annual Sharpe ratios, 1.52 to 2.13, come from monthly returns with a serial correlation as high as 0.34. Annualising by $\sqrt{12}$ then overstates the ratio (`docs/soundness.md`, M1). The positive autocorrelation also means that the monthly returns' errors are understated if treated as independent.

**The profit was shrinking.** The text says that pairs trading "declined in profitability dramatically from the 1970's and 1980's to a low point at the end of our sample". Its returns were flat in the sample's last four years. A rule published after that decline starts out of sample at its weakest. That is what #641 tests.

**Snooping, which the authors face.** They write that "data-snooping is a serious concern", because the rule is one that traders already used. The 12-month formation, the 6-month trading period, the 2σ trigger and the one-month stagger are each "chosen arbitrarily". The authors didn't search over them, which is fair. But any change a later user makes to them is a new trial.

**Inconsistencies.**

- Section IV.6 says the return falls "from 5.98 per cent to 3.99 per cent per month". Table I gives 5.98% and 3.68% for six months.
- Section IV.5 says positions stay open about 1.5 months on average. Table II says 3.8 months.

**Utilities drive the top pairs.** On average, 82% of the stocks in the top 20 pairs are utilities. Pairs matched within each sector still earn a positive return. So the result isn't only utilities, but the headline numbers lean on one sector's low volatility.

**Credit.** The authors test random pairs as a null, wait a day to remove the bounce, and report the decline themselves. They also report the worst week and month, and the factor loadings that the rule doesn't remove.

## Use in this repo

**The rule as a strategy unit, for #425 (point 1).** The rule needs only prices.

- **Formation:** each month, the last 12 months of total-return indices, normalised, with no stock that missed a trading day. The pairs are the smallest sums of squared differences.
- **Trading:** the next 6 months, with six portfolios overlapping. Open at a 2σ divergence and close at the crossing, \$1 long and \$1 short.
- **Point-in-time:** with a one-day wait, the paper's Panel B, a signal from today's close is traded at tomorrow's close. That fits the harness's rule that a strategy acts only on what it knew.
- **Universe:** the paper's universe is every liquid CRSP stock. The registry holds one single stock, AAPL, and some ETFs. A pairs strategy needs a universe of many stocks, or pairs of ETFs that move together, such as country or sector funds. Those are closer to the paper's low-volatility pairs.

**The decline (point 2, #641).** The working paper's own sample shows the fall. Do and Faff (2010) extend the same rule, and #641 reviews them before #425's pairs strategy runs. `post-publication-decay.md` predicts a fall of about 58% after publication, and `strategy-decay.md` gives the decay a strategy here should expect.

**Each choice is a trial (point 3, #7).** These choices count in the ledger:

- the formation period (12 months).
- the trading period (6 months).
- the trigger (2σ).
- the number of pairs (5, 20, or 101 to 120).
- the one-day wait or none.
- matching within sectors or across them.
- the liquidity filter.

The paper's choices should be fixed before the first run. Any change after seeing results is one more trial.

**The short leg's cost and survivorship (point 4, #9, #554).**

- **Borrowing:** each pair holds \$1 short for about 3.8 months, twice a period on average. The cost model's default borrow fee is 0.20% a year for an easy stock (`costs.py`), which is small against a 6-month gross return of about 4%. A hard-to-borrow stock costs far more, and the default can't see it.
- **Margin:** the long and short legs net to zero cash, so a pair needs margin but little borrowed cash. The paper's suggestion of five-to-one leverage would need the margin spread too.
- **Spreads:** the paper's implied spread of 42 bps fits the repo's spread estimate (`spreads.py`, #255) for liquid stocks. The strategy trades about 2.4 round trips a pair each six months, so its cost is about 200 bps a period at that spread. #425 must report gross and net side by side.
- **Survivorship:** CRSP keeps delisted stocks, and the paper drops any stock with a missing day only in formation. A stock that delists while a pair is open then ends that position at its last price. Yahoo keeps no delisted stocks, so a Yahoo run can't see a pair whose stock delists. It would overstate the result, and the survivorship check warns of it.

**Benchmark (#261).** A pair is \$1 long and \$1 short, so its market beta is near 0: Table III's market loadings are insignificant. The verdict compares its mean return with buy-and-hold of its universe. That is the market-neutral question again (`docs/soundness.md`, decision 6). The pool score (S2) judges it better, by what it adds at a set risk.
