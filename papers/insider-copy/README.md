# Does Copying Skilled Insiders Pay in S&P 100 Stocks?

Company insiders must report each trade in their own company's shares on Form 4 within two business days, so a follower can copy them soon after they trade. We test whether a follower earns more by copying the insiders with the best record, in 140 stocks that are or were S&P 100 members, from 2006 to 2026. An insider's skill at each time is the t-statistic of the stock's signed return over the 126 trading days after each past trade, from trades whose 126 days had ended by then, so no ranking reads a later price. Skill does not persist. Across 240 months, the top fifth of eligible insiders by skill beat the bottom fifth by 1.5 points over the next 126 days (t = 0.8). Purchases by the insiders that the rule chose trailed an equal-weighted book of the universe by 2.8% after 126 days (t = −1.3). A pre-registered weekly rule that holds the members that these insiders bought grew 1 to 4.0 from December 2008, with a Sharpe ratio of 0.38, against 21.8 and 0.99 for buy-and-hold of the universe. The harness rejects it. A control that copies insiders chosen by a hash grew 1 to 17.2, but it held about one or two stocks at a time, and it also trailed buy-and-hold.

**Status:** Published 2026-12-17. Changes since are in the addenda at the end.

## Introduction

Copy trading rests on two claims. First, some traders have skill that lasts, so their past record picks them out. Second, a follower can act on their trades after they become public, and still earn after costs. Company insiders are a natural test of both claims. They know their own firm better than outside investors do, and United States law makes them report each trade quickly. An officer, a director or a holder of more than 10% of a company's shares must file Form 4 within two business days of a trade. Section 16(a) of the Securities Exchange Act sets this rule, as amended in 2002. The SEC's EDGAR system shows each filing when it accepts it.

Earlier work finds that insiders as a group carry information, mostly in their purchases (Lakonishok & Lee, 2001). It leaves open whether some insiders are better than others in a way that a follower can see in advance. A follower cannot copy every insider in every company, and most insider trades in our sample are sales, which Lakonishok and Lee (2001) find carry no predictive power. A record of each insider's past trades could pick out the ones worth copying. The question is whether that record, read only as it stood at the time, predicts the next trade.

This paper tests that question on the hundred largest US stocks. The repository's companion study on Polymarket found that a wallet's past record ranked its future record, but that a follower could not reach the top wallets in time ([Does Copying Skilled Wallets Pay in Polymarket's Daily Bitcoin Markets?](../polymarket-wallet-copy/README.md)). Form 4 has a lag of days, not seconds, so it asks the same question at a slower pace. The contributions are these:

- A dataset of each insider's own open-market trades from 2006, built from the SEC's quarterly Form 4 data sets, with each trade dated when it became public.
- A point-in-time skill ranking of insiders, which reads only the outcomes that had ended by each decision, and a test of whether it predicts the next trade's outcome.
- The return of a follower after each purchase, at holdings from one week to six months, by how the insider was chosen.
- A family of two pre-registered weekly rules, replayed by the repository's harness with costs and tax: one that copies the most skilled insiders, and a control that copies insiders chosen by a hash.

The paper bears on research question 18 in [`docs/research-questions.md`](../../docs/research-questions.md), which asks whether a follower can earn by copying other investors' public positions.

## Related work

Lakonishok and Lee (2001) study the insider trades of all companies on the NYSE, AMEX and Nasdaq from 1975 to 1995. In their summary, the market moves very little when insiders trade or report. Insiders as a group act as contrarians, and they predict the cross-section of returns, but mostly in smaller firms. The information comes from purchases, and insider selling "appears to have no predictive ability". Our test differs in three ways. Its stocks are the largest in the market, where their result is weakest. It starts in 2006, eleven years after their sample ends. And it ranks insiders one by one, whereas they study insiders as a group. The repository's earlier rule `insider-open-market-buyers` holds every S&P 100 member with any insider purchase in the last 126 trading days. It is this paper's reference: copying every purchase, with no choice of insider.

Reichenbach and Walther (2026, [review](../../docs/literature/polymarket-market-selection.md)) rank Polymarket wallets by the t-statistic of their gains, and find that skilled wallets persist out of sample. Our skill measure follows theirs in form, but it reads the stock's return after an insider's trade, not the profit of a bet. It also differs in detail. Their errors are clustered by market, and they require at least 25 markets and a t-statistic above 3. Ours is a plain standard error, with at least 5 outcomes, the top fifth and a t-statistic above 0. The repository's study of trades by members of Congress tests another group whose trades become public by law ([Does Buying What Members of Congress Bought Beat the Market After the Filing?](../congress-trades/README.md)). It found no gain after the filing. Its members have up to 45 days to report ([review](../../docs/literature/stock-act-trades.md)), whereas insiders have two business days. Frazzini et al. (2018, [review](../../docs/literature/buffetts-alpha.md)) find that a portfolio that copies Berkshire Hathaway's public stocks from its 13F filings earns an annual alpha of only 0.3% (t = 0.16) after factors. Copying a skilled holder's filed positions thus already looks weak at the level of funds.

The repository's evaluation uses the deflated Sharpe ratio of Bailey and López de Prado (2014, [review](../../docs/literature/deflated-sharpe-ratio.md)) and the StepM test of Romano and Wolf (2005, [review](../../docs/literature/stepwise-multiple-testing.md)), each over the trials of a family. The persistence test uses the standard errors of Newey and West (1987, [review](../../docs/literature/newey-west-hac.md)), because the outcomes of months that are close together overlap.

## Method

**Terms.** An *insider* is a reporting owner on Form 4: an officer, a director or a holder of more than 10% of the company's shares. An *open-market* trade is a purchase (code P) or a sale (code S) on the exchange. Grants, option exercises and gifts are not counted. An *event* is one insider's net open-market trade in one company on one filing day, signed $+1$ for a net purchase and $-1$ for a net sale. It is *public* at the first daily bar at or after the start of the day after its filing date, or after its acceptance time when it is read from its own filing. A *bar* is one trading day. The *outcome* of an event is its sign times the stock's return from the close of the bar at which it was public to the close $h = 126$ bars later:

$$
o_e = s_e \left( \frac{P_{j_e + h}}{P_{j_e}} - 1 \right)
$$

Here $s_e$ is the event's sign, $P_j$ is the stock's close at bar $j$, and $j_e$ is the bar at which the event was public. An insider's *skill* at bar $j$ is the t-statistic of the mean of their outcomes that ended by bar $j$, that is, with $j_e + h \le j$:

$$
t_{i,j} = \frac{\bar{o}}{s_o / \sqrt{n}}
$$

Here $\bar{o}$, $s_o$ and $n$ are the mean, the standard deviation and the count of those outcomes. An insider is *eligible* at bar $j$ with at least 5 outcomes. The rule's *choice* at bar $j$, within each company, is the top fifth of its eligible insiders by skill, at least one, with a skill above 0. The *hash* chooses an eligible insider when the fractional part of the insider's central index key (CIK) times the golden ratio is below 0.2. So the hash chooses about a fifth of the same insiders, with no skill in the choice.

A *Sharpe ratio* here is over three-month Treasury bills, from FRED's `DTB3` series: the mean daily return less the bill rate, over its standard deviation, times $\sqrt{252}$. The *maximum drawdown* is the largest fall of wealth from a past peak. *Turnover* is the mean of the summed absolute changes in the weights, each day. The *deflated Sharpe ratio* (DSR) is the probability that the true Sharpe ratio is above the best that the number of trials would give by chance. A *trial* is one rule that the family tested. *Look-ahead bias* is the use of data that was not public at the time of a trade. *Survivorship bias* comes from a universe that leaves out the firms that failed. *Data snooping* is the choice of a rule after tests of many rules on the same data. *In-sample* data is data that a rule's source could have seen, and *out-of-sample* data came later. A *paper trade* runs a strategy forward on new data with no money at risk.

**The data.** The repository's dataset `sec-insider-owners` reads the SEC's quarterly Form 3, 4 and 5 data sets from the first quarter of 2006. For each company and each filing day, it keeps each reporting owner's open-market shares and dollars bought and sold, and the owner's roles. A filing with two reporting owners, such as a fund and its general partner, gives its trades to each. A quarter that has no data set yet is read from the company's own Form 4 filings, each dated at its acceptance. The universe is the 140 tickers of `insider-open-market-buyers` that have prices here: the S&P 100's members today and the former members that still trade. Their closes come from Yahoo Finance, adjusted for splits but not for dividends. The sample holds 68,660 events by 5,723 insiders from 4 January 2006 to 16 December 2026. Of these, 3,724 are net purchases and 64,662 are net sales.

**The rules.** Each week, a rule holds in equal shares the members of the S&P 100 at that time where its chosen insiders bought on net in the last 126 bars, and holds bills when none qualify. The two trials differ only in the choice: `insider-copy-skilled` reads the skill ranking, and `insider-copy-hashed` reads the hash. Every number was set before any run: at least 5 outcomes, a holding of 126 bars for an outcome, a share of 0.2 and a window of 126 bars. No other parameter set was tried, so the family has two trials. Skill counts sales as well as purchases, because few insiders of these firms buy five times. The rules copy only purchases, because Lakonishok and Lee (2001) found that sales carry little information.

**Costs and tax.** Each fill pays the cost model's commission for Interactive Brokers' US stocks, and half of the stock's spread. From 2013, the spread is a quote from the SEC's file of spreads for that year, about 2.5 basis points for these stocks. Before 2013 the harness estimates it from daily highs and lows. The returns in this paper are net of costs and before tax. The harness applies the United Kingdom's tax regime in its check of the excess over the benchmark, with open positions not sold at the end.

**The verdict.** The repository's harness gives each strategy one of three verdicts: *rejected*, *candidate* or *paper trade*. The verdict "paper trade" needs four things. The DSR must be at least 0.95, and StepM must reject a zero alpha at a 10% family-wise error. The Sharpe ratio after costs and tax must beat the benchmark's, and the maximum drawdown must be at most 50%. The benchmark is the harness's buy-and-hold of the universe. The harness also reports 1/N, which resets equal weights in each listed ticker each day. The harness plants an oracle that reads the future, and it fails the run if it does not catch it.

**The study.** The script `scripts/insider_copy_study.py` reads the same closes and events as the backtests. It works out each insider's record and choice at each bar in the order the rule does: the outcomes that end at a bar are added first, and then the bar's events are read. Each diagnostic below measures a stock's return less the return of an equal-weighted book of the 140 stocks, reset each day, over the same bars. We call this the *excess* return. No diagnostic is a trial, because none is a rule that could be held.

## Does skill persist?

The first question is whether an insider's skill at an event predicts the event's own outcome. In each month, we rank the events of eligible insiders by their skill at the event, and split them into fifths. The outcome is the event's signed excess return over the next 126 bars, so a sale counts as correct when the stock then trails the universe. A month with fewer than five events is left out. The spread of the top fifth over the bottom fifth is averaged over the months, with Newey-West errors of six lags, because a 126-bar outcome spans about six months.

Skill does not predict the outcome. Figure 1 gives the mean outcome of each fifth over 40,800 events of eligible insiders. Every fifth is below zero, from −3.7% in the middle fifth to −1.6% in the top fifth. So on average the insiders' trades went the wrong way relative to the universe. This is mostly a statement about sales, which are 98% of these events: stocks that insiders sold went on to beat the equal-weighted book. The top fifth's spread over the bottom fifth is +1.5 points a month, with a standard error of 1.8 points and a t-statistic of 0.8 over 240 months. The fifths do not even rise in order: the middle fifth is the worst.

![Figure 1. Five bars, one per quintile of skill. The bottom quintile is at −2.2% and the top at −1.6%. The monthly spread of the top over the bottom is +1.5%, with a t-statistic of 0.8.](media/persistence.svg)

**Figure 1.** The mean signed outcome over the equal-weighted universe in the 126 bars after each eligible insider's event, by fifth of skill in that month. Each bar spans two standard errors of the pooled mean.

Purchases alone tell the same story with less data. Only 783 events of eligible insiders are purchases, in 53 months with at least five of them. Their top fifth beat their bottom fifth by 2.4 points (t = 1.1), and the five means run from −1.8% to +4.0% in no order. So neither the full record nor the purchases show a skill that persists from one trade to the next.

## What does a follower earn after a purchase?

The second question is what a follower earns by buying after a purchase, by how the insider was chosen. The follower buys at the close of the bar at which the purchase was public, and holds for 5, 21, 63 or 126 bars. Each month's purchases are averaged first, so that a busy month counts once. The months' means then have Newey-West errors. The groups are every purchase, the purchases of eligible insiders, those of the insiders that the skill ranking chose, and those of the insiders that the hash chose.

No group earns a gain that the data can tell from zero. Figure 2 builds up the four holdings one at a time. Every purchase earns about zero over the universe at each holding: +0.04% after 5 bars and −0.5% after 126 bars (t = −0.6), over 3,661 purchases. The 432 purchases by skilled insiders trail the universe at every holding, by 0.3% after 5 bars and 2.8% after 126 bars (t = −1.3). The 89 purchases by hashed insiders lead it, by 0.5% after 5 bars and 4.4% after 126 bars (t = 1.2). Neither gap is significant, and the hashed group's mean rests on only 59 months.

![Figure 2. Three lines over 4 holdings, from 5 to 126 bars. Purchases by skilled insiders reach −2.8%, by insiders chosen by a hash +4.4%, and every purchase −0.5%. The lines build up one holding at a time.](media/follow.svg)

**Figure 2.** The mean return over the equal-weighted universe from the close of the first bar at which a purchase was public, by holding. Each month's purchases are averaged first. Each bar spans two Newey-West standard errors. The figure builds up one holding at a time.

The ranking's choice is close to the reverse of what a follower wants. The skilled insiders' purchases do worse than the purchases of eligible insiders in general, which trail the universe by 1.1% after 126 bars. One reading is that the skill measure mostly rewards well-timed sales. An insider who sold before a fall gets a high skill, but that skill says little about the same insider's rare purchases.

## How do the rules do?

The two pre-registered rules turn these choices into weekly books. Table 1 gives each rule's record from 9 December 2008 to 16 December 2026, beside the reference rule that copies every purchase, and the two benchmarks. Figure 3 gives their wealth.

**Table 1.** Each rule's record over 4,533 days, net of costs and before tax. The Sharpe ratio is over bills. Each rule's DSR counts the two trials of its family.

| Book | Grew 1 to | Return a year | Volatility | Sharpe ratio | Max drawdown | DSR | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Skilled insiders | 4.03 | 8.0% | 25.0% | 0.38 | 51.7% | 0.868 | rejected |
| Insiders by hash (control) | 17.24 | 17.1% | 25.2% | 0.80 | 53.8% | 0.998 | candidate |
| Every insider purchase | 8.68 | 12.7% | 19.8% | 0.68 | 39.9% | 0.994 | candidate |
| Buy-and-hold of the universe | 21.83 | 18.7% | 19.4% | 0.99 | 36.3% | | |
| 1/N of the universe | | 14.5% | | 0.81 | 37.9% | | |

The rule that copies skilled insiders is the worst of the three. It grew 1 to 4.0, with a Sharpe ratio of 0.38, against 0.99 for buy-and-hold and 0.81 for 1/N. It was in the market on almost every day, and on an average day its signal covered about five stocks, so its loss is not a matter of time in bills. Its DSR is 0.87 over two trials, StepM does not reject a zero alpha, and its Sharpe ratio trails the benchmark's. The harness rejects it. Its costs take 6% of its Sharpe ratio before costs, so costs do not explain the gap.

![Figure 3. Four lines of wealth from 2008 to 2026. Copying the skilled insiders ends at 4.03, insiders chosen by a hash at 17.24, any insider purchase at 8.68, and buy-and-hold of the universe at 21.83.](media/wealth.svg)

**Figure 3.** The wealth of each rule and of buy-and-hold of the universe, from 1 on 9 December 2008, net of costs, at every fifth bar.

The control did far better, but for a reason that has little to do with insiders. The hash chooses few insiders, so on an average day its signal covered 1.5 stocks, and on 29% of days it covered none. The rule held stocks in 61% of its days. It grew 1 to 17.2, with a Sharpe ratio of 0.80 and a drawdown of 53.8%. A book of one or two large stocks for most of a bull market can grow fast by chance, and its volatility of 25.2% is far above buy-and-hold's 19.4%. Its DSR is 0.998, and StepM rejects a zero alpha. But its Sharpe ratio still trails buy-and-hold's, so the harness gives it the verdict "candidate", not "paper trade".

## Discussion

The results reject both claims of copy trading for insiders of the largest US stocks. A ranking of insiders on their own past trades does not predict their next trade's outcome. And the purchases of the insiders that the ranking picks earn nothing over the universe, at any holding from a week to six months. The rule built on that ranking trails every benchmark. In this universe, a follower does better by holding every stock than by copying the insiders who look skilled.

This agrees with Lakonishok and Lee (2001), who find that insiders predict returns mostly in smaller firms. The S&P 100's stocks are among the most watched, and an insider's purchase of a few hundred thousand dollars is small beside their market values. Lakonishok and Lee (2001) see very little market movement when insiders report, so the Form 4 lag alone is unlikely to explain the gap. The record of all purchases earns about zero over the universe at every holding. So in these stocks, a purchase seems to carry little that the market has not already priced.

The skill measure itself may be the weak link. Sales are 94% of all events and 98% of eligible insiders' events, and Lakonishok and Lee (2001) find no predictive ability in sales. So an insider's skill is mostly a record of trades whose timing may owe little to inside knowledge. A measure built on purchases only would need many more purchases than these insiders make. A ranking that first drops routine trades, as issue #911 proposes, is the natural next test.

The control's result is a warning about the gates, not a finding about insiders. A rule that holds one or two stocks at a time can pass a DSR over two trials by chance. Here the check of the Sharpe ratio against the benchmark caught it. In the wallet-copy study, the control also did better than the rule that followed the top wallets. In both studies, this supports the reading that the skill ranking picks no winners.

## Limitations

- **The largest stocks only.** The universe is the S&P 100's members today and the former members that still trade. Insider trades predict most in small firms, which this test leaves out.
- **Survivorship.** At least 21 members of the index in December 2008 have no prices here, because they were delisted. The rules could not hold them, so the universe leans toward the firms that survived.
- **Skill per company.** An insider's record holds only their trades in the company being read. A director who sits on two boards has two records.
- **Sales in the record.** Skill counts sales, which are mostly routine, so it is a noisy measure of the information in purchases.
- **Joint filings.** A filing with two reporting owners gives its trades to each. A fund and its partner then count as two insiders with the same record.
- **No dividends.** The closes are not adjusted for dividends, for each stock and for the universe alike. So an outcome leaves out the gap between a stock's dividend yield and the universe's.
- **One equity copy test.** The companion paper [Does Copying Skilled Fund Managers' 13F Positions Pay in S&P 100 Stocks?](../fund-copy/README.md) runs the same test on fund holdings from Form 13F. The fund-implied alpha that #3032 reviews is not tested.

## Conclusion

In the S&P 100's stocks from 2008 to 2026, an insider's past record does not predict the outcome of their next trade, and the purchases of the insiders who look most skilled earn nothing over the universe. The pre-registered rule that copies them grew 1 to 4.0, against 21.8 for buy-and-hold, and the harness rejects it. A control that copied insiders chosen by a hash did better, but only as a concentrated book that still trailed buy-and-hold. For these stocks, copying skilled insiders does not pay.

## References

- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Frazzini, A., Kabiller, D., & Pedersen, L. H. (2018). *Buffett's alpha*. Financial Analysts Journal, 74(4), 35–55. [doi.org/10.2469/faj.v74.n4.3](https://doi.org/10.2469/faj.v74.n4.3).
- Lakonishok, J., & Lee, I. (2001). *Are insider trades informative?* Review of Financial Studies, 14(1), 79–111. [doi.org/10.1093/rfs/14.1.79](https://doi.org/10.1093/rfs/14.1.79).
- Newey, W. K., & West, K. D. (1987). *A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix*. Econometrica, 55(3), 703–708. [doi.org/10.2307/1913610](https://doi.org/10.2307/1913610).
- Reichenbach, F., & Walther, M. (2026). *Testing market efficiency and market selection: Evidence from prediction markets*. SSRN working paper. [papers.ssrn.com/sol3/papers.cfm?abstract_id=7745681](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7745681).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).

## Appendices

### Reproduce

The series is on the project's Modal Volume, under `observations/sec-insider-owners/`. The backtests pull it into their shared local store, with the closes. Then run the backtests, the study and the figures:

```bash
uv run python scripts/backtest.py insider-copy-skilled --family   # the two trials
uv run python scripts/insider_copy_study.py                       # results.jsonl
uv run python scripts/paper_figures.py                            # the figures
```

No step draws at random. The control's insiders come from a hash that never changes: the fractional part of the CIK times the golden ratio.

### The units

The two rules are [`insider-copy-skilled`](https://open-familyoffice.com/strategies/insider-copy-skilled.html) and [`insider-copy-hashed`](https://open-familyoffice.com/strategies/insider-copy-hashed.html), and the reference rule is [`insider-open-market-buyers`](https://open-familyoffice.com/strategies/insider-open-market-buyers.html). The rule input `copied` is in `open_familyoffice/grammar/copy_reads.py`, and the fetcher in `open_familyoffice/data/markets/insider_owners.py`. The measures are in `scripts/insider_copy_measures.py`.

### The models

Claude Opus 5.5, an Anthropic model, wrote the plan, the code, the study and this paper, as an agent of the repository. No person read the paper before it was published.

## Addenda

### 2026-12-19

**The control is now rejected, because the family has eight trials (#3538).** A follow-up paper, [Does Ranking Insiders on Their Purchases Alone Find Better Ones to Copy?](../insider-copy-purchases/README.md), tests three of the limitations above: sales in the record, routine trades and the largest stocks only. None of the changes makes the ranking work. Its six rules join this paper's two in one family. Over eight trials, the control's DSR falls from 0.998 to 0.944 and StepM no longer rejects a zero alpha, so its verdict goes from *candidate* to *rejected*. The skilled rule's DSR falls from 0.868 to 0.504, and it stays rejected. The new records run to 18 December 2026.

### 2026-12-25

**Two faults in the Form 4 data are corrected, and no conclusion changes (#3920, #4145).** The dataset counted an insider's trade again when an amended filing restated it, and it took a few prices in the wrong unit as filed. With data to 23 December 2026, the correction lowers the events from 68,710 to 68,451, and the net purchases from 3,726 to 3,699. The purchases of skilled insiders still trail the universe after 126 bars, by 2.7% in place of 2.8% (t = −1.3 both times). Skill still does not predict the next outcome: the top fifth's spread stays at +1.5 points (t = 0.8). Among purchases alone, the spread goes from +2.4 points (t = 1.1) to +2.7 points (t = 1.5). The backtests run to 18 December 2026. The skilled rule's Sharpe ratio stays at 0.39 and the control's at 0.80, and both rules stay *rejected*.
