# Does Ranking Insiders on Their Purchases Alone Find Better Ones to Copy?

An earlier study in this repository ranked the insiders of S&P 100 companies by how well their past trades did, and found that copying the best of them did not pay. Most of those trades were sales, which say little about what an insider knows. This paper removes that noise in two steps, and then moves to smaller companies. First, an insider's record holds purchases only. Second, it also leaves out routine purchases, those made in the same calendar month as in each of the three years before. Third, the purchases-only rule is tested on 92 companies that were spun off from a parent, whose typical stock trades about a twentieth of the dollars a day. Neither step helps. In the S&P 100, the purchases of the insiders with the best records trailed an equal-weighted book of the universe by 2.4% over the next 126 trading days (t = −1.3). The top fifth of buyers did worse than the bottom fifth, by 5.5 points (t = −2.6). Without routine purchases, the numbers barely move. In the spin-offs, the chosen insiders' purchases trailed the universe by 0.8% (t = −0.1), with an error too wide to exclude a large gain or loss. Six pre-registered weekly rules follow from these choices, and the harness rejects all six. In the S&P 100, the skilled rules have Sharpe ratios of 0.44 and 0.41, against 1.00 for buy-and-hold of the universe.

**Status:** Published 2026-12-19. Changes since are in the addenda at the end.

## Introduction

An investor who wants to copy company insiders must first choose which ones. United States law makes the choice possible in principle. Officers, directors and holders of more than 10% of a company's shares must report each trade by the second business day after it ([15 U.S.C. § 78p](https://www.law.cornell.edu/uscode/text/15/78p)). So anybody can build each insider's record from these reports, on Form 4. Whether that record helps is an open question. The earlier study, [Does Copying Skilled Insiders Pay in S&P 100 Stocks?](../insider-copy/README.md), ranked insiders by the t-statistic of the stock's return after each of their trades, and found that the ranking did not predict the next trade.

That result had three explanations that did not depend on whether insiders have skill. An insider's record counted sales, which were 94% of all the trades, and Lakonishok and Lee (2001) find no predictive ability in sales. Some insiders trade to a calendar, and Cohen et al. (2012) find that such routine trades do not predict returns, whereas the other, opportunistic trades do. And the companies were the largest in the market, whereas Lakonishok and Lee (2001) find that insiders predict returns mostly in smaller firms. Each explanation gives the ranking a better chance once its cause is removed. This paper removes them.

The contributions are these:

- A ranking of insiders on their purchases alone, and one that also leaves out routine purchases, each read only as it stood at the time of every decision.
- A test of both rankings in 140 stocks that are or were S&P 100 members, and of the first in 92 spun-off companies, 22 of them delisted.
- A comparison of what stocks do after routine and after opportunistic trades, in the same data.
- Six pre-registered weekly rules, replayed with costs and tax, each skilled rule beside a control that copies insiders chosen by a hash.

The paper bears on research question 18 in [`docs/research-questions.md`](../../docs/research-questions.md), which asks whether a follower can earn by copying other investors' public positions.

## Related work

Cohen et al. (2012) sort the insiders who traded in each of the three years before into two groups. A routine insider traded in the same calendar month for at least three consecutive years, and every other one is opportunistic. Their data run from 1986 to 2007. A portfolio that buys what opportunistic insiders buy and sells short what they sell earns value-weighted abnormal returns of 82 basis points a month. The abnormal returns of routine insiders are essentially zero. This paper tests only the side that a follower can hold without selling short. They report the same pattern when single trades are sorted in place of insiders, and in large stocks as well as small ones. This paper borrows their rule for single trades and differs in its question. They ask whether opportunistic trades as a group predict returns. We ask whether an insider's own past purchases pick out the insider whose next purchase is worth copying.

Lakonishok and Lee (2001) study all companies on the NYSE, AMEX and Nasdaq from 1975 to 1995. They find that the information in insider trades comes from purchases, and mostly in smaller firms. Both findings motivate the design here. Our smaller firms are spin-offs, because the repository holds their prices, including those of companies that were later delisted. Cusatis et al. (1993, [review](../../docs/literature/spinoff-returns.md)) study such firms from 1965 to 1988, and most of theirs are small too.

Two neighbouring studies in the repository rank other investors in the same way. Fund managers' disclosed positions in S&P 100 stocks showed no skill that lasts ([Does Copying Skilled Fund Managers' 13F Positions Pay in S&P 100 Stocks?](../fund-copy/README.md)). Polymarket wallets did, but a follower could not earn from it ([Does Copying Skilled Wallets Pay in Polymarket's Daily Bitcoin Markets?](../polymarket-wallet-copy/README.md)). The evaluation rests on the deflated Sharpe ratio of Bailey and López de Prado (2014, [review](../../docs/literature/deflated-sharpe-ratio.md)), the StepM test of Romano and Wolf (2005, [review](../../docs/literature/stepwise-multiple-testing.md)) and the standard errors of Newey and West (1987, [review](../../docs/literature/newey-west-hac.md)).

## Method

**Terms.** An *insider* is a reporting owner on Form 4. An *open-market* trade is a purchase (code P) or a sale (code S) on the exchange, so grants and option exercises do not count. A *purchase* is one insider's net open-market purchase in one company on one filing day. It is *public* at the first daily bar at or after the start of the day after its filing, or after its acceptance time when it is read from its own filing. A *bar* is one trading day. The *outcome* of a purchase is the stock's return from the close of the bar at which it was public to the close 126 bars later. An insider's *skill* at bar $j$ is the t-statistic of the mean of the outcomes that had ended by then:

$$
t_{i,j} = \frac{\bar{o}}{s_o / \sqrt{n}}
$$

Here $\bar{o}$, $s_o$ and $n$ are the mean, the standard deviation and the count of those outcomes. No ranking therefore reads a price later than its decision. The form of the measure follows Reichenbach and Walther (2026, [review](../../docs/literature/polymarket-market-selection.md)), who rank Polymarket wallets by the t-statistic of their gains.

**Which purchases count.** The *purchases* record holds every net purchase. The *opportunistic* record leaves out each *routine* purchase, one whose insider filed an open-market trade in the company in the same calendar month of each of the three years before. This is the rule of Cohen et al. (2012) for single trades, with three differences. It reads the month of the filing, because the dataset does not hold the date of the trade. It needs the three years just before the purchase, whereas theirs keeps the label on each later trade in the month once three years in a row have set it. It also keeps the purchases of insiders with less than three years of history, which Cohen et al. (2012) set apart and find closer to opportunistic trades. Wherever this paper compares the two classes directly, it sets those insiders apart as well.

**The choice.** An insider is *eligible* with at least 3 purchases whose outcomes have ended. Within each company, the *skilled* insiders are the top fifth of the eligible ones by skill, at least one, with a skill above 0. The *hash* chooses an eligible insider when the fractional part of the insider's identifier times the golden ratio is below 0.2. It is a control: the same insiders, with no skill in the choice. The earlier study needed 5 outcomes. We set 3 before any run, from counts of purchases alone, because 5 leaves few insiders in the S&P 100. Only 89 bought again after 5 of their purchases had a known outcome, against 185 after 3. The appendix gives the results for 5.

**The data.** The repository's dataset `sec-insider-owners` holds each insider's open-market trades from the SEC's Form 4 data sets from 2006. The first universe is 140 stocks that are or were S&P 100 members and have prices here. They have 3,726 purchases by 1,384 insiders, of which 902 are by eligible insiders. The second is 92 companies that were spun off from a parent, 22 of them delisted or acquired since. They have 1,885 purchases by 626 insiders, 391 of them by eligible ones. The spin-offs are much smaller. From 2012, the median company's median day has 23 million dollars of trading, against 463 million in the S&P 100. The opportunistic record is not tested on the spin-offs as a rule, because only 7 of their purchases are routine. The closes are adjusted for splits but not for dividends.

**The rules.** Each week, a rule holds in equal shares the stocks where its chosen insiders bought in the last 126 bars, and holds bills when none qualify. The S&P 100 rules hold only members of the index at that time. Six rules are new: skilled and hash for purchases and for opportunistic purchases in the S&P 100, and for purchases in the spin-offs. They join the two rules of the earlier study in one family, so the family has eight *trials*, the rules that were tested. The thesis, the numbers and the result that would refute it were written down before any run, and no other set of numbers was tried as a rule.

**Costs, tax and the verdict.** Each fill pays Interactive Brokers' commission for US stocks and half of the stock's spread. The returns here are net of costs and before tax. A *Sharpe ratio* is the mean daily return over three-month Treasury bills, over its standard deviation, times $\sqrt{252}$. The *maximum drawdown* is the largest fall of wealth from a past peak. The *deflated Sharpe ratio* (DSR) is the probability that the true Sharpe ratio is above the best that the family's trials would give by chance. The repository's harness gives the verdict *rejected*, *candidate* or *paper trade*, where a *paper trade* runs a strategy forward with no money at risk. That verdict needs a DSR of at least 0.95 and a StepM rejection of zero alpha at a 10% family-wise error. It also needs a Sharpe ratio above the benchmark's after costs and UK tax, and a maximum drawdown of at most 50%, either as it is or once the rule is scaled down to its benchmark's volatility. The benchmark is buy-and-hold of the universe.

**The diagnostics.** They measure each stock's return less that of an equal-weighted book of its universe, reset each day. We call this the *excess* return. Each month is averaged first, and the months have Newey-West errors with six lags, because a 126-bar outcome spans about six months. The spin-offs' outcomes start on 12 December 2011, when ten of them first had prices. No diagnostic is a trial, because none is a rule that could be held.

## Are opportunistic trades worth more than routine ones?

The second step rests on the claim that routine trades carry less information. Figure 1 tests the claim on the S&P 100 stocks of this paper before any ranking. It splits each trade of an insider with three years of history into routine and opportunistic, and sets the insiders with a shorter history apart.

![Figure 1. Dots with error bars for six groups: the excess return over 126 bars after routine, opportunistic and other purchases, and after the same three classes of sales. Each mean after purchases is near or below zero, and each mean after sales is above it, with error bars that reach zero.](media/classes.svg)

**Figure 1.** The mean excess return of S&P 100 stocks in the 126 bars after each class of insider trade. Each line spans two Newey-West standard errors on each side of the mean.

The split does not separate good purchases from bad ones at the horizon of the rules. Over 126 bars, stocks trailed the universe by 1.3% after routine purchases (t = −0.3) and by 1.5% after opportunistic ones (t = −0.4). In the 11 months that hold both, the opportunistic ones trail by 3.4 points (t = −0.7). Only 84 routine and 201 opportunistic purchases have an outcome, so the comparison is weak. One shorter horizon agrees with Cohen et al. (2012): after 21 bars, opportunistic purchases lead routine ones by 4.1 points (t = 2.7) in those 11 months. One significant result among four holdings on 11 months is thin evidence.

The sales give a larger sample, 7,034 routine and 16,911 opportunistic, and their sign is the one that Cohen et al. (2012) would expect. Stocks did worse after opportunistic sales than after routine ones, by 0.7 points over 21 bars (t = −2.3) and 1.3 points over 126 bars (t = −1.2). Yet stocks did not fall behind the universe after either class. Over 126 bars they led it by 1.9% after opportunistic sales (t = 1.6) and by 3.2% after routine ones (t = 1.9), so neither sale was a signal to avoid the stock.

## Does a record of purchases predict the next one?

The second question is whether an insider's skill at a purchase predicts that purchase's outcome. In each month, the purchases of eligible insiders are split into fifths by skill, and the top fifth's mean excess return is set against the bottom fifth's. A month with fewer than five is left out.

**Table 1.** The spread of the top fifth of buyers by skill over the bottom fifth, in points of excess return over 126 bars.

| Universe and record | Months | Spread | Standard error | t |
| --- | --- | --- | --- | --- |
| S&P 100, purchases | 67 | −5.5 | 2.1 | −2.6 |
| S&P 100, opportunistic purchases | 59 | −5.7 | 2.4 | −2.4 |
| Spin-offs, purchases | 25 | −24.8 | 22.4 | −1.1 |

A good record of purchases does not lead to a good next purchase (Table 1). In the S&P 100 the sign is reversed: the buyers with the best records did worse next than those with the worst, by 5.5 points. The earlier study ranked buyers with sales in their records, and found a spread of +2.4 points among purchases (t = 1.1), with 5 outcomes needed in place of 3. So we find no sign that the sales were hiding a skill in purchases. One reading of the reversal is that a record of few purchases mostly measures whether the stock rose, and that an insider who bought before a rise next buys at a higher price. This paper does not test that reading. The reversal also weakens to −2.6 points (t = −1.1) when an insider needs 5 outcomes, so we do not treat it as a signal to trade against.

Leaving out routine purchases changes almost nothing. They are 103 of the 3,726 purchases in the S&P 100, and without them the purchases by eligible insiders fall from 902 to 803.

## What does a follower earn?

The third question is what a follower earns by buying when a purchase becomes public. Figure 2 gives the excess return by holding for the skilled insiders, for those chosen by the hash, and for every purchase.

![Figure 2. Two panels of three lines over holdings of 5, 21, 63 and 126 bars, for the S&P 100 and the spin-offs. No skilled line rises clear of zero. The lines build up one holding at a time.](media/follow.svg)

**Figure 2.** The mean excess return after a purchase became public, by holding and by how the insider was chosen. Each line spans two Newey-West standard errors on each side of the mean. The figure builds up one holding at a time.

In the S&P 100, the skilled insiders' purchases trail the universe at every holding, and by 2.4% after 126 bars (t = −1.3, over 452 purchases). The 95% interval runs from −6.1% to +1.3%, so the data exclude a large gain. The purchases of insiders chosen by the hash end at zero, and the skilled trail them by 2.5 points in the months that hold both (t = −1.2). The opportunistic record gives the same picture: −2.4% for the skilled (t = −1.3) and −0.2% for the hash (t = −0.1).

Only in the spin-offs does skill beat the hash after 126 bars. The skilled insiders' purchases end 12.1 points ahead of the hash's, just short of significance at 5% (t = 1.9). But the gap comes from the control, whose 92 purchases trail the universe by 15.1% (t = −2.2), and not from the skilled, whose 147 purchases trail it by 0.8% (t = −0.1). The skilled also do no better than every purchase (+0.8 points, t = 0.1). A follower earns from the first number, not from the gap. The error is wide: the 95% interval for the skilled runs from −14.2% to +12.5%. These data cannot rule out an edge in small companies, and they show none.

## How do the rules do?

The rules turn these choices into weekly books. Table 2 gives the record of all eight, and Figure 3 sets each Sharpe ratio beside its benchmark's.

**Table 2.** Each rule's record, net of costs and before tax. The S&P 100 rules run over 4,535 days from 9 December 2008, and the spin-off rules over 6,286 days from 26 December 2001, all to 18 December 2026. The Sharpe ratio is over bills, and each DSR counts the family's eight trials. The first two rules are those of the earlier study, run again to the same end date.

| Book | Grew 1 to | Return a year | Volatility | Sharpe ratio | Max drawdown | DSR | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| S&P 100, all trades, skilled | 4.22 | 8.3% | 25.0% | 0.39 | 51.7% | 0.504 | rejected |
| S&P 100, all trades, hash | 17.24 | 17.1% | 25.2% | 0.80 | 53.8% | 0.944 | rejected |
| S&P 100, purchases, skilled | 5.02 | 9.4% | 24.6% | 0.44 | 57.2% | 0.575 | rejected |
| S&P 100, purchases, hash | 7.27 | 11.6% | 23.8% | 0.55 | 64.9% | 0.730 | rejected |
| S&P 100, opportunistic, skilled | 4.57 | 8.8% | 24.8% | 0.41 | 57.2% | 0.537 | rejected |
| S&P 100, opportunistic, hash | 6.04 | 10.5% | 25.6% | 0.47 | 64.9% | 0.632 | rejected |
| Buy-and-hold of the S&P 100 universe | 22.60 | 18.9% | 19.4% | 1.00 | 36.3% | | |
| Spin-offs, purchases, skilled | 6.18 | 7.6% | 34.1% | 0.33 | 77.0% | 0.423 | rejected |
| Spin-offs, purchases, hash | 0.11 | −8.6% | 31.2% | −0.19 | 96.4% | 0.003 | rejected |
| Buy-and-hold of the spin-offs | 28.52 | 14.4% | 27.5% | 0.57 | 57.4% | | |

![Figure 3. A dot for each rule's Sharpe ratio, in four pairs of skilled insiders and insiders chosen by a hash, with a short line for buy-and-hold. Every dot is below its line. The skilled dot is above the hash's only in the spin-offs.](media/rules.svg)

**Figure 3.** Each rule's Sharpe ratio, by the trades that count in an insider's record. The short line is buy-and-hold of the rule's universe.

In the S&P 100, purchases alone lift the skilled rule's Sharpe ratio from 0.39 to 0.44, far below the 1.00 of buy-and-hold. Dropping routine purchases takes it back to 0.41. In each pair the control does better than the skilled rule. No rule's DSR reaches 0.95, StepM rejects a zero alpha for none, and no Sharpe ratio beats the benchmark's.

The spin-off rule needs a closer look, because the whole run treats it unfairly. Its prices start in 2001, but the Form 4 data start in 2006, and an insider needs 3 purchases with a known outcome. So the rule first held a stock on 15 March 2011, and it held bills while the benchmark held stocks. From that day, it grew 1 to 5.15, against 4.80 for buy-and-hold of the spin-offs. On the days when it held stocks, its Sharpe ratio was 0.43 against the benchmark's 0.46. So over the years in which it could trade, the rule about matched its universe, with a drawdown of 77%. That is no evidence of skill, but it is a milder failure than Table 2 alone suggests. Its control lost 91% from its first holding in September 2013. This agrees with Figure 2, in which the stocks that the hash chose fell behind.

## Discussion

The earlier study closed with three reasons why its ranking might have failed for want of a better test. None of them rescues it. We find no sign that sales were hiding a skill in purchases: purchases alone rank no better, and in the S&P 100 they rank the wrong way round. Nor do routine purchases explain the failure, because the results barely change without them. Smaller companies show no gain for the skilled insiders either, although the sample there is too small to exclude one.

This does not contradict Cohen et al. (2012) or Lakonishok and Lee (2001). Both study insiders as groups, over thousands of companies and in earlier decades. In our data the sales do show the difference between routine and opportunistic trades at 21 bars, with the sign that Cohen et al. (2012) report. What fails is the further step that copy trading needs: that an insider's own record tells a follower whom to copy. An insider buys too rarely for a record to say much. In the S&P 100, only 185 of 1,384 buyers bought again after 3 of their purchases had a known outcome, and a t-statistic over 3 outcomes is mostly noise.

The classes also differ from the source's. Cohen et al. (2012) class about 64% of purchases as routine when they sort insiders. Among the 306 purchases here whose insider has three years of history, 103 are routine, or 34%. Their rule for insiders marks every later trade of a routine insider. Ours marks only the trades in the routine month, stops when the insider misses a year, and reads filing months.

The larger family also changes the reading of the earlier study's control. That rule, which copies insiders chosen by a hash from the record of all trades, passed the DSR and StepM when the family had two trials. With eight trials its DSR is 0.944 and StepM no longer rejects a zero alpha, so the harness now rejects it. The earlier paper read that pass as chance in a concentrated book. The other three controls support that reading: they trail buy-and-hold by more, and one loses almost everything.

## Limitations

- **Spin-offs are not small stocks in general.** They are companies that a parent chose to separate. A broad universe of small stocks needs a list of the companies traded at each date, which issue #1688 holds.
- **Survivorship.** The S&P 100 universe lacks at least 21 former members with no prices here. The spin-offs include 22 delisted companies, but some others have no prices in either source.
- **Purchases without an outcome.** In the spin-offs, 109 of the 1,885 purchases have a 5-bar outcome but no 126-bar one, because the company's prices ended first. They count in no insider's record, and only in the diagnostics of shorter holdings. A takeover would have raised their mean, and a failure lowered it. Cusatis et al. (1993) trace the excess return of spin-offs mostly to those that were taken over, so the loss can matter.
- **The equal-weighted book.** It is reset each day, which favours volatile stocks whose prices bounce. So the excess returns in the spin-offs may be too low for every group alike. The gaps between two groups do not have this fault.
- **Filing months.** A trade late in one month and filed early in the next is dated by its filing, so some routine trades are missed.
- **Skill per company, and joint filings.** A director on two boards has two records, and a fund and its partner who file together count as two insiders with one record.
- **Several comparisons.** The diagnostics report many t-statistics. A few near 2 are expected by chance. The errors with six lags are also unreliable on few months, such as the 11 to 25 months of some comparisons, and the lags count the months that have data.

## Conclusion

Ranking insiders on their purchases alone does not find better ones to copy. In S&P 100 stocks, the best buyers so far did worse on their next purchase than the worst ones, and leaving out routine purchases changes little. In smaller, spun-off companies, the purchases of the best buyers earn nothing over the universe that the data can tell from zero. The harness rejects all six new rules. For a follower of insiders, the choice of the insider by their own record adds nothing that this study can measure.

## References

- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Cohen, L., Malloy, C., & Pomorski, L. (2012). *Decoding inside information*. Journal of Finance, 67(3), 1009–1043. [doi.org/10.1111/j.1540-6261.2012.01740.x](https://doi.org/10.1111/j.1540-6261.2012.01740.x).
- Cusatis, P. J., Miles, J. A., & Woolridge, J. R. (1993). *Restructuring through spinoffs: The stock market evidence*. Journal of Financial Economics, 33(3), 293–311. [doi.org/10.1016/0304-405X(93)90009-Z](https://doi.org/10.1016/0304-405X(93)90009-Z).
- Lakonishok, J., & Lee, I. (2001). *Are insider trades informative?* Review of Financial Studies, 14(1), 79–111. [doi.org/10.1093/rfs/14.1.79](https://doi.org/10.1093/rfs/14.1.79).
- Newey, W. K., & West, K. D. (1987). *A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix*. Econometrica, 55(3), 703–708. [doi.org/10.2307/1913610](https://doi.org/10.2307/1913610).
- Reichenbach, F., & Walther, M. (2026). *Testing market efficiency and market selection: Evidence from prediction markets*. SSRN working paper. [papers.ssrn.com/sol3/papers.cfm?abstract_id=7745681](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7745681).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).

## Appendices

### An insider with at least 5 outcomes

**Table A1.** The main results when an insider needs 5 outcomes, as in the earlier study. The follower's return is over the universe, after 126 bars.

| Universe and record | Skilled purchases | Follower's return | t | Top fifth less bottom | t |
| --- | --- | --- | --- | --- | --- |
| S&P 100, purchases | 310 | −3.2% | −1.3 | −2.6 points | −1.1 |
| S&P 100, opportunistic purchases | 281 | −3.4% | −1.3 | −4.6 points | −1.8 |
| Spin-offs, purchases | 110 | −6.9% | −0.9 | −55.2 points | −1.6 |

No sign changes and no result becomes a gain. The spin-offs' spread rests on 13 months.

### Reproduce

The series are on the project's Modal Volume, under `observations/sec-insider-owners/`. The backtests pull them into their shared local store, with the closes. Then run the backtests, the study and the figures:

```bash
uv run python scripts/backtest.py insider-copy-skilled --family   # the eight trials
uv run python scripts/insider_purchases_study.py                  # results.jsonl
uv run python scripts/paper_figures.py                            # the figures
```

No step draws at random. The control's insiders come from a hash that never changes.

### The units

The six rules are [`insider-copy-purchases-skilled`](https://open-familyoffice.com/strategies/insider-copy-purchases-skilled.html), [`insider-copy-purchases-hashed`](https://open-familyoffice.com/strategies/insider-copy-purchases-hashed.html), [`insider-copy-opportunistic-skilled`](https://open-familyoffice.com/strategies/insider-copy-opportunistic-skilled.html), [`insider-copy-opportunistic-hashed`](https://open-familyoffice.com/strategies/insider-copy-opportunistic-hashed.html), [`insider-copy-spin-offs-skilled`](https://open-familyoffice.com/strategies/insider-copy-spin-offs-skilled.html) and [`insider-copy-spin-offs-hashed`](https://open-familyoffice.com/strategies/insider-copy-spin-offs-hashed.html). The two of the earlier study are [`insider-copy-skilled`](https://open-familyoffice.com/strategies/insider-copy-skilled.html) and [`insider-copy-hashed`](https://open-familyoffice.com/strategies/insider-copy-hashed.html). The choice of purchases is the field `trades` of the rule input `copied`, in `open_familyoffice/grammar/copy_reads.py`.

### The models

Claude Opus 5.5, an Anthropic model, wrote the plan, the code, the study and this paper, as an agent of the repository. No person read the paper before it was published.

## Addenda

### 2026-12-25

**Two faults in the Form 4 data are corrected, and the conclusion holds (#3920, #4145).** The dataset counted an insider's trade again when an amended filing restated it, and it took a few prices in the wrong unit as filed. The correction lowers the purchases from 3,727 to 3,700 in the S&P 100 and from 1,885 to 1,869 in the spin-offs, with data to 23 December 2026. All eight rules ran again to 18 December 2026, and all stay *rejected*. In the table, *before* is each rule's last record before the correction. It can differ from Table 2, because the cost model's price impact changed after this paper (#3492).

| Rule | Sharpe ratio before | After | Max drawdown before | After |
| --- | --- | --- | --- | --- |
| S&P 100, all trades, skilled | 0.39 | 0.39 | 51.7% | 51.7% |
| S&P 100, all trades, hash | 0.80 | 0.80 | 53.9% | 53.9% |
| S&P 100, purchases, skilled | 0.44 | 0.45 | 57.2% | 57.2% |
| S&P 100, purchases, hash | 0.55 | 0.55 | 65.0% | 65.0% |
| S&P 100, opportunistic, skilled | 0.41 | 0.43 | 57.2% | 57.2% |
| S&P 100, opportunistic, hash | 0.47 | 0.47 | 65.0% | 65.0% |
| Spin-offs, purchases, skilled | 0.31 | 0.29 | 77.6% | 76.7% |
| Spin-offs, purchases, hash | −0.19 | −0.17 | 96.6% | 96.5% |

In the S&P 100, the buyers with the best records still did worse next than those with the worst, by 6.2 points in place of 5.5 (t = −2.8). When an insider needs 5 outcomes, this reversal nearly goes away: −0.9 points (t = −0.6) in place of −2.6 (t = −1.1). In the spin-offs, the skilled insiders' purchases end 10.1 points ahead of the hash's in place of 12.1, and the t-statistic falls from 1.9 to 1.4. So the one comparison in which skill beat the hash is weaker than the paper reports.

**Purchases now wait for a sale that the volume cap cuts, and the conclusion holds (#4243).** The harness filled a purchase in full beside a cut sale, so the two spin-off rules held up to 1.49 and 1.78 times their capital. Now neither holds more than its capital. On the same data, the correction moves the hash rule's Sharpe ratio from −0.20 to −0.19, and the skilled rule's from 0.31 to 0.33. The committed records were −0.17 and 0.29 before, because these reruns read the data on the project's shared storage and not the local copy of the entry above. Both rules stay *rejected*. The six S&P 100 rules do not change.
