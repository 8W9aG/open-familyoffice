# Does Copying Skilled Fund Managers' 13F Positions Pay in S&P 100 Stocks?

Fund managers with 100 million US dollars or more in listed US stocks and similar securities must report their long holdings on Form 13F within 45 days of each quarter's end. So a follower can copy the positions that they open. We test whether a follower earns more by copying the managers with the best record of such positions, in 140 stocks that are or were S&P 100 members. The data are 1,455,516 opened and closed positions by 11,002 filers, from May 2013 to December 2026. A filer's skill at each time is the t-statistic of the stock's signed return over the 63 trading days after each past position, pooled over the 140 stocks, from positions whose 63 days had ended by then. Skill does not persist. Across 155 months, the top fifth of eligible filers by skill trailed the bottom fifth by 0.32 points over the next 63 days (t = −1.5). Positions opened by the filers that the ranking chose beat an equal-weighted book of the universe by 0.32% after 63 days (t = 1.2), against 0.65% for filers chosen by a hash. A pre-registered weekly rule that holds the members that the chosen filers opened on net grew 1 to 4.00 from October 2013, against 7.84 for buy-and-hold of the universe, and its hash-chosen control grew 1 to 4.03. The harness gives both the verdict "candidate", not "paper trade". Three more pairs of rules test what the first leaves out: increases and cuts of a position, the size of each position in the filer's portfolio, and positions that amendments disclose late. None of them changes the answer. An increase earned 0.03 points a month more than an opened position over the next 63 days (t = 0.1), and the opened positions that weighed most in a filer's portfolio trailed those that weighed least (t = −1.3). The six rules grew 1 to between 3.60 and 4.55 from October 2013, and each skilled rule was within 0.6 of its control. A last test, set before its run, takes away the Fama-French five factors and momentum at each stock's past loadings. The stocks in which funds open positions load on momentum and on firms that invest more. The factors take the gain of every opened position after 126 days from +0.51% to +0.29% (t = 1.1), and its gain after 63 days to zero.

**Status:** Published 2026-12-18. Changes since are in the addenda at the end.

## Introduction

Copy trading rests on two claims. First, some investors have skill that lasts, so their past record picks them out. Second, a follower can act on their positions after these become public, and still earn after costs. Institutional fund managers are a natural test of both claims at the scale of whole portfolios. Section 13(f) of the Securities Exchange Act requires each institutional manager with discretion over 100 million dollars or more in Section 13(f) securities to report its long holdings on Form 13F. The report is due up to 45 days after each quarter ends ([SEC, Form 13F FAQ](https://www.sec.gov/divisions/investment/13ffaq), questions 2, 25 and 41). These securities are mostly listed US stocks, but they also include exchange-traded funds, some options and some convertible debt (question 7). Managers must file in a structured format from 20 May 2013 (question 1). The SEC publishes these reports as [quarterly data sets](https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets) whose first file is the second quarter of 2013.

A follower who reads these reports cannot copy a fund's trades as they happen. The holdings are as of the quarter's end, and they become public weeks later. So the question is not whether managers have skill when they trade, but whether a record of their disclosed positions, read only as it stood at the time, picks out the managers whose next disclosed positions are worth copying. Earlier work on Berkshire Hathaway, the best known manager to copy, finds that its 13F positions earn almost no alpha after the market, size, value, momentum, betting-against-beta and quality factors (Frazzini et al., 2018). That leaves open whether a ranking of all filers finds managers whose disclosed choices beat the market.

This paper tests that question on the hundred largest US stocks. It is the third study of copy trading in the repository, after Polymarket wallets ([Does Copying Skilled Wallets Pay in Polymarket's Daily Bitcoin Markets?](../polymarket-wallet-copy/README.md)) and company insiders on Form 4 ([Does Copying Skilled Insiders Pay in S&P 100 Stocks?](../insider-copy/README.md)). The design follows the insider study as closely as the data allow, so that the three results can be compared. The contributions are these:

- A dataset of each 13F filer's opened and closed positions in 140 large US stocks from 2013, built from the SEC's Form 13F data sets, with each position dated when it became public.
- A point-in-time skill ranking of filers that pools each filer's record over every stock, reads only the outcomes that had ended by each decision, and a test of whether it predicts the next position's outcome.
- The return of a follower after each opened position, at holdings from one week to six months, by how the filer was chosen.
- A family of two pre-registered weekly rules, replayed by the repository's harness with costs and tax: one that copies the most skilled filers, and a control that copies filers chosen by a hash.
- A second dataset that adds each filer's increases and cuts, each position's share of its portfolio, and the positions that amendments disclose, with three more pairs of pre-registered rules on it.

The paper bears on research question 18 in [`docs/research-questions.md`](../../docs/research-questions.md), which asks whether a follower can earn by copying other investors' public positions.

## Related work

Frazzini et al. (2018, [review](../../docs/literature/buffetts-alpha.md)) build a portfolio that copies Berkshire Hathaway's public stocks from its 13F filings, refreshed each quarter, from 1980 to 2017. Its Sharpe ratio is 0.74, but its annual alpha after the market, size, value, momentum, betting-against-beta and quality factors is only 0.3% (t = 0.16). So even the best known manager's disclosed positions earn little that the factors do not explain. Our test differs in three ways. It ranks thousands of filers, not one. It copies only the positions that a filer opens, not its whole book. And it judges a rule against buy-and-hold of the same stocks, after costs, rather than against factors.

The repository's companion study of insiders ranks each insider on their own Form 4 trades in one company, with the same skill measure and the same control ([Does Copying Skilled Insiders Pay in S&P 100 Stocks?](../insider-copy/README.md)). It finds that skill does not persist, and that the purchases of skilled insiders trail the universe. That study cites Lakonishok and Lee (2001), who find that insiders as a group carry information mostly in their purchases and in smaller firms. For mutual funds, Daniel et al. (1997, [review](../../docs/literature/dgtw-characteristic-benchmarks.md)) match each stock that a fund holds with a benchmark of the same size, book-to-market and momentum. They find that funds beat these benchmarks by less than one point a year before fees, and that the persistence of the best funds is the momentum of their stocks. The wallet study on Polymarket follows Reichenbach and Walther (2026, [review](../../docs/literature/polymarket-market-selection.md)), who rank wallets by the t-statistic of their gains and find that skill persists. Our skill measure has their form, but it differs in three ways. It uses a plain standard error, not one clustered by market. It needs at least 5 outcomes, not 25 markets. And it chooses the top fifth by t-statistic, with a t-statistic above 0, not above 3.

The repository's evaluation uses the deflated Sharpe ratio of Bailey and López de Prado (2014, [review](../../docs/literature/deflated-sharpe-ratio.md)) and the StepM test of Romano and Wolf (2005, [review](../../docs/literature/stepwise-multiple-testing.md)), each over the trials of a family. The persistence test uses the standard errors of Newey and West (1987, [review](../../docs/literature/newey-west-hac.md)), because the outcomes of months that are close together overlap.

## Method

**Terms.** A *filer* is an institutional investment manager that files Form 13F. A *report* is its original 13F-HR holdings report for one quarter. A filer *opens* a position in a stock when it held no shares of the stock in its report for the quarter before, and holds shares in this report. It *closes* a position in the reverse case. An *event* is one filer's opened or closed position in one stock in one report, signed $+1$ when opened and $-1$ when closed. It is *public* at the first daily bar at or after the start of the day after the report's filing date. A *bar* is one trading day. The *outcome* of an event is its sign times the stock's return from the close of the bar at which it was public to the close $h = 63$ bars later:

$$
o_e = s_e \left( \frac{P_{j_e + h}}{P_{j_e}} - 1 \right)
$$

Here $s_e$ is the event's sign, $P_j$ is the stock's close at bar $j$, and $j_e$ is the bar at which the event was public. A holding of 63 bars is one quarter, the period between two reports. A filer's *skill* at time $\tau$ is the t-statistic of the mean of its outcomes in every stock that ended by $\tau$:

$$
t_{i,\tau} = \frac{\bar{o}}{s_o / \sqrt{n}}
$$

Here $\bar{o}$, $s_o$ and $n$ are the mean, the standard deviation and the count of those outcomes. A filer is *eligible* at time $\tau$ with at least 5 outcomes. The rule's *choice* at $\tau$ is the top fifth of all eligible filers by skill, at least one, with a skill above 0. The *hash* chooses an eligible filer when the fractional part of the filer's central index key (CIK) times the golden ratio is below 0.2. So the hash chooses about a fifth of the same filers, with no skill in the choice.

A *Sharpe ratio* here is over three-month Treasury bills, from FRED's `DTB3` series: the mean daily return less the bill rate, over its standard deviation, times $\sqrt{252}$. The *maximum drawdown* is the largest fall of wealth from a past peak. The *deflated Sharpe ratio* (DSR) is the probability that the true Sharpe ratio is above the best that the number of trials would give by chance. A *trial* is one rule that the family tested. *Look-ahead bias* is the use of data that was not public at the time of a trade. *Survivorship bias* comes from a universe that leaves out the firms that failed. A *paper trade* runs a strategy forward on new data with no money at risk.

**The data.** The repository's dataset `sec-13f-filers` reads the SEC's 55 Form 13F data sets, from the second quarter of 2013 to November 2026. For each filer and each report, it keeps the long shares and dollars of each of the 140 stocks, and compares them with the filer's report for the quarter before. An amendment, a notice, a combination report and a second report for the same quarter are left out. A filer's first report, and a report whose quarter does not follow the filer's last reported quarter, give no events. A stock whose identifier changed, after a merger into a new holding company or a reverse split, is read under each of its identifiers. So a filer that held the stock across the change has a closed and an opened position in the same report, and the two cancel. The universe is the 140 tickers of the insider study: the S&P 100's members today and the former members that still trade. Their closes come from Yahoo Finance, adjusted for splits but not for dividends. The sample holds 1,455,516 events by 11,002 filers, from 30 May 2013 to 1 December 2026. Of these, 766,049 are opened positions and 689,467 are closed ones.

**The rules.** Each week, a rule holds in equal shares the members of the S&P 100 at that time where, over the last 63 bars, more of its chosen filers opened a position than closed one. It holds bills when none qualify. The two trials differ only in the choice: `fund-copy-skilled` reads the skill ranking, and `fund-copy-hashed` reads the hash. Every number was set before any run: at least 5 outcomes, a holding of 63 bars for an outcome, a share of 0.2 and a window of 63 bars. No other parameter set was tried, so the family has two trials. The backtests start on 9 December 2008, with the insider study's, so the rules hold bills until the first 13F events.

**Costs and tax.** Each fill pays the cost model's commission for Interactive Brokers' US stocks, and half of the stock's spread. From 2013, the spread is a quote from the SEC's file of spreads for that year, about 2.5 basis points for these stocks. The returns in this paper are net of costs and before tax. The harness applies the United Kingdom's tax regime in its check of the excess over the benchmark, with open positions not sold at the end.

**The verdict.** The repository's harness gives each strategy one of three verdicts: *rejected*, *candidate* or *paper trade*. The verdict "paper trade" needs four things. The DSR must be at least 0.95, and StepM must reject a zero alpha at a 10% family-wise error. The Sharpe ratio after costs and tax must beat the benchmark's, and the maximum drawdown must be at most 50%. The benchmark is the harness's buy-and-hold of the universe. The harness also reports 1/N, which resets equal weights in each listed ticker each day. The harness plants an oracle that reads the future, and it fails the run if it does not catch it.

**The study.** The script `scripts/fund_copy_study.py` reads the same closes and events as the backtests. It works out each filer's record and choice at each time in the order that the rule does. The bars of all 140 stocks are read in time order, and at each time the outcomes that end then, in every stock, are added before the events of that time are read. A test checks that the study's choices give the rule's own values. Each diagnostic below measures a stock's return less the return of an equal-weighted book of the 140 stocks, reset each day, over the same bars. We call this the *excess* return. No diagnostic is a trial, because none is a rule that could be held.

## Does skill persist?

The first question is whether a filer's skill at an event predicts the event's own outcome. In each month, we rank the events of eligible filers by their skill at the event, and split them into fifths. The outcome is the event's signed excess return over the next 63 bars, so a closed position counts as correct when the stock then trails the universe. The spread of the top fifth over the bottom fifth is averaged over the months, with Newey-West errors of six lags. A 63-day outcome spans about three months, so the months' spreads overlap, and six lags cover twice that span.

Skill does not predict the outcome. Figure 1 gives the mean outcome of each fifth over 1,248,413 events of eligible filers. Every fifth is just above zero, from +0.20% in the top fifth to +0.23% in the bottom fifth. So on average the filers' positions went the right way relative to the universe, by about a fifth of a point a quarter, whatever their skill. The top fifth's spread over the bottom fifth is −0.32 points a month, with a standard error of 0.21 points and a t-statistic of −1.5 over 155 months.

![Figure 1. Five bars, one per quintile of skill. The bottom quintile is at +0.23% and the top at +0.20%. The monthly spread of the top over the bottom is -0.32%, with a t-statistic of -1.5.](media/persistence.svg)

**Figure 1.** The mean signed outcome over the equal-weighted universe in the 63 bars after each eligible filer's event, by fifth of skill in that month. Each bar spans two standard errors of the pooled mean.

Opened positions alone point the same way, more strongly. Over 653,634 opened positions of eligible filers, the pooled means of the fifths run from +0.27% in the bottom fifth to +0.41% in the fourth and +0.33% in the top. But month by month the top fifth trailed the bottom by 0.66 points (t = −2.4). The pooled means and the monthly spread differ because busy months weigh more in the pooled means. Neither shows a skill that persists from one quarter's positions to the next.

## What does a follower earn after an opened position?

The second question is what a follower earns by buying after a filer opens a position, by how the filer was chosen. The follower buys at the close of the bar at which the report was public, and holds for 5, 21, 63 or 126 bars. Each month's positions are averaged first, so that a busy month counts once. The months' means then have Newey-West errors. The groups are every opened position, those of eligible filers, those of the filers that the skill ranking chose, and those of the filers that the hash chose.

The opened positions earn a small gain over the universe that grows with the holding, but the skill ranking adds nothing to it. Figure 2 builds up the four holdings one at a time. Every opened position earns −0.03% over the universe after 5 bars, +0.19% after 63 bars (t = 0.9) and +0.75% after 126 bars (t = 1.8), over 766,048 positions. The 144,178 positions opened by skilled filers earn +0.32% after 63 bars (t = 1.2) and +1.26% after 126 bars (t = 1.8). The 151,467 opened by filers chosen by a hash earn +0.65% after 63 bars (t = 1.8) and +1.13% after 126 bars (t = 1.8). No group's gain is significant at the 5% level, and the skilled group does not beat the hashed one.

![Figure 2. Three lines over 4 holdings, from 5 to 126 bars. Positions opened by skilled filers reach +1.26%, by filers chosen by a hash +1.13%, and every opened position +0.75%. The lines build up one holding at a time.](media/follow.svg)

**Figure 2.** The mean return over the equal-weighted universe from the close of the first bar at which a report was public, by holding. Each month's positions are averaged first. Each bar spans two Newey-West standard errors. The figure builds up one holding at a time.

A gain of about one point over six months is small beside the noise of single stocks, and the data do not separate it from zero. It is also the kind of gain that a factor could explain. Funds that open a position in a large stock may favour stocks with recent gains, which earn momentum, or cheap ones, which earn value. Daniel et al. (1997) find that the persistence of the best mutual funds is the momentum of their stocks. The section *Do the factors explain the gain?* tests this.

## How do the rules do?

The two pre-registered rules turn these choices into weekly books. Table 1 gives each rule's record from 9 December 2008 to 16 December 2026, beside the two benchmarks. Table 2 gives the same comparison from 23 October 2013, the first day on which a rule held stocks. Figure 3 gives the wealth.

**Table 1.** Each rule's record over 4,533 days from 9 December 2008, net of costs and before tax. The rules held bills until October 2013. The Sharpe ratio is over bills. Each rule's DSR counts the two trials of its family.

| Book | Grew 1 to | Return a year | Volatility | Sharpe ratio | Max drawdown | DSR | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Skilled filers | 4.02 | 8.0% | 14.5% | 0.58 | 32.8% | 0.989 | candidate |
| Filers by hash (control) | 4.05 | 8.1% | 14.2% | 0.59 | 33.7% | 0.989 | candidate |
| Buy-and-hold of the universe | 21.83 | 18.7% | 19.4% | 0.99 | 36.3% | | |
| 1/N of the universe | | 14.5% | | 0.81 | 37.9% | | |

**Table 2.** Growth and return a year over the 3,307 days from 23 October 2013, net of costs.

| Book | Grew 1 to | Return a year |
| --- | --- | --- |
| Skilled filers | 4.00 | 11.1% |
| Filers by hash (control) | 4.03 | 11.2% |
| Buy-and-hold of the universe | 7.84 | 17.0% |

The two rules are almost the same book. On an average day from its first holding, the skilled rule held 66 stocks, and the control held 73. So each rule holds about half of the universe, and the two overlap in most of their stocks. The skilled rule grew 1 to 4.00 from October 2013, and the control grew 1 to 4.03. Both trailed buy-and-hold, which grew 1 to 7.84, by about six points a year.

![Figure 3. Three lines of wealth from 2008 to 2026. Copying the skilled filers ends at 4.02, filers chosen by a hash at 4.05, and buy-and-hold of the universe at 21.83. A vertical line marks 2013-10-23, the first day that a rule held stocks.](media/wealth.svg)

**Figure 3.** The wealth of each rule and of buy-and-hold of the universe, from 1 on 9 December 2008, net of costs, at every fifth bar. The vertical line marks the first day that a rule held stocks.

Both rules have a DSR of 0.989 over the eight trials of their family (Table 3 gives the other six), but StepM does not reject a zero alpha, and their Sharpe ratios trail the benchmark's. So the harness gives both the verdict "candidate". A high DSR here says only that each rule earned more than bills, because the DSR measures the Sharpe ratio over bills. It does not say that copying the filers added anything to holding the stocks. Costs took 32% of the starting capital over the run for the skilled rule and 33% for the control, as each rule reset equal weights in about 70 stocks each week.

The gap to buy-and-hold has a plain cause. Buy-and-hold lets its weights drift, so it came to hold much of its value in the few stocks that rose most from 2013 to 2026. A rule that resets equal weights each week in half of the universe holds those stocks at a small weight. The 1/N book, which resets equal weights in every stock each day, also trails buy-and-hold over the whole run, with a Sharpe ratio of 0.81 against 0.99.

## Does the size of a position matter?

The rules above count each opened or closed position once, whatever its size, and they leave out a position that a filer keeps but changes. So we built a second dataset from the same reports, `sec-13f-filer-sizes`, and asked three questions of it. Its events are the same opened and closed positions, plus three things. An *increase* is a position held in both reports whose share of the filer's reported portfolio at least doubled, and a *cut* is one whose share at most halved. The share is the position's dollars over the dollars of every row of the report. We use the share and not the number of shares, because a stock split multiplies every holder's shares but leaves the share of the portfolio as it was. An *amended* position is one that a NEW HOLDINGS amendment discloses, and that the filer's original report for the quarter did not hold. It is public from the day after the amendment's filing date. Each event also has a *weight*: the position's share of the portfolio after an opened position or an increase, and before a closed position or a cut. Over the same 140 stocks, the dataset holds 2,234,714 events by 11,043 filers: 762,800 opened and 691,213 closed positions, 392,546 increases, 377,447 cuts and 10,708 amended positions.

Increases and cuts carry no more information than opened and closed positions. Figure 4 gives the mean return over the equal-weighted universe in the 63 bars after each kind of event, times its sign, so that a closed position or a cut counts as right when the stock then trails. An opened position earned +0.20% (t = 0.9) and an increase +0.23% (t = 0.8). Month by month, an increase earned 0.03 points more than an opened position (t = 0.1, 160 months), and a cut was right by 0.10 points more than a closed position (t = 0.4). No kind of event earns a return that the data separate from zero at 63 bars.

![Figure 4. Five bars, one per kind of event: opened +0.20%, increased +0.23%, opened by an amendment +0.19%, closed +0.08%, cut +0.22%.](media/sizes.svg)

**Figure 4.** The mean return over the equal-weighted universe in the 63 bars after each kind of 13F event, times its sign. Each month's events are averaged first. Each bar spans two Newey-West standard errors.

The size of the bet does not help either. In each month, we split the opened positions into fifths by their weight in the filer's portfolio. The pooled mean return over the universe after 63 bars was +0.72% in the lightest fifth and +0.37% in the heaviest. Month by month, the heaviest fifth trailed the lightest by 0.61 points (t = −1.3, 160 months). A large bet by a fund in a large stock is no better a signal than a small one. The 10,708 positions that amendments disclosed earned +0.19% after 63 bars (t = 0.4), and −0.21% after 126 bars. They are too few to say more, and they did no better than the opened positions of the same months (t = −0.2).

Three more pairs of rules, set before any run, turn these events into weekly books, each beside its control. Each rule is the rule of Table 1 with one change. *Resized* counts increases as opened positions and cuts as closed ones, in the record of each filer as well as in the count. *Weighted* adds each chosen filer's opened and closed positions by their weights, in place of a count of filers. *Amended* adds the amended positions to the opened ones. Table 3 gives their records.

**Table 3.** The six rules on `sec-13f-filer-sizes`, from 9 December 2008 to 16 December 2026, net of costs and before tax, and their growth from 23 October 2013. Each rule's DSR counts the eight trials of the family. Every rule has the verdict "candidate".

| Book | Grew 1 to | From October 2013 | Sharpe ratio | Max drawdown | DSR |
| --- | --- | --- | --- | --- | --- |
| Resized, skilled filers | 3.84 | 3.82 | 0.56 | 32.7% | 0.985 |
| Resized, filers by hash | 3.62 | 3.60 | 0.53 | 33.5% | 0.981 |
| Weighted, skilled filers | 4.01 | 3.99 | 0.57 | 36.3% | 0.987 |
| Weighted, filers by hash | 4.57 | 4.55 | 0.63 | 35.6% | 0.994 |
| Amended, skilled filers | 4.07 | 4.05 | 0.59 | 32.9% | 0.990 |
| Amended, filers by hash | 4.14 | 4.12 | 0.60 | 33.5% | 0.990 |

The rules agree with the diagnostics. In no pair does the skilled rule beat its control by much: the resized skilled rule grew to 3.82 from October 2013 against 3.60 for its control, and the weighted skilled rule grew to 3.99 against 4.55. The best of the six, the weighted control, grew 1 to 4.55 from October 2013, against 7.84 for buy-and-hold of the universe. StepM does not reject a zero alpha for any of them, and each Sharpe ratio trails buy-and-hold's 0.99, so each gets the verdict "candidate".

## Do the factors explain the gain?

The gain after an opened position could be the style of the stocks that funds buy, and not information. So we take the factors out of each outcome, with a benchmark that we set on issue #3458 before any run. Daniel et al. (1997) match each stock with a portfolio of the same size, book-to-market and momentum. Their 125 benchmark portfolios need NYSE breakpoints and industry-adjusted book-to-market over all US stocks, which the repository does not have, so we use the five factors of Fama and French (2015) and momentum (Carhart, 1997), from [Kenneth French's data library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html). A stock's daily *excess* is its return less the universe's return over the same day. For each stock and each month, an OLS of the excess on an intercept and the six daily factors (market, size, value, profitability, investment and momentum) over the 252 bars before the month gives the stock's *loadings*. A fit needs at least 126 bars, so a loading uses no price after the event. An event's *adjusted* outcome is its excess outcome less each loading times the factor's return over the holding. The intercept is not taken away. The factors end on 30 October 2026, so an outcome whose holding ends later is left out. Each number below that is not adjusted is on the same events, so that the two differ only in the factors.

The stocks in which funds open positions have a style. Averaged over the months, their loading on momentum is +0.036 (t = 5.7), and on investment, which is long the firms that invest least, −0.079 (t = −6.4). So funds open positions in stocks with recent gains, and in firms that grow their assets fast. In the library's data, both styles paid from 2013 to 2026. Of the excess of +0.51% after 126 bars, momentum takes 0.11 points (t = 1.8) and investment 0.12 points (t = 1.8). Value takes back 0.08 points, and the other three factors 0.08 points together.

The factors take about two fifths of the gain. Figure 5 gives each group's excess after 126 bars, before and after the factors. Every opened position's excess falls from +0.51% (t = 1.4) to +0.29% (t = 1.1), over 693,495 positions. After 63 bars it falls from +0.12% to −0.00%. The positions opened by skilled filers fall from +0.81% to +0.55% (t = 1.0), and those opened by filers chosen by a hash from +0.64% to +0.61% (t = 1.3). So the skilled group's lead over the hashed group, which was small, is gone after the factors. Skill still does not persist: after the factors, the top fifth of skill trailed the bottom fifth by 0.30 points over 63 bars (t = −1.5, 154 months).

![Figure 5. Three pairs of bars, one pair per group. Skilled filers: +0.81% before the factors and +0.55% after. Filers by hash: +0.64% before and +0.61% after. Every opened position: +0.51% before and +0.29% after.](media/factors.svg)

**Figure 5.** The mean return over the equal-weighted universe in the 126 bars after an opened position, and the same less the Fama-French five factors and momentum at the stock's loadings over the 252 bars before the month. Each month's positions are averaged first. Each bar spans two Newey-West standard errors.

The rules tell the same story. With each backtest, the harness fits the same six factors to the rule's daily return over bills. Table 4 gives the fits. Each rule loads on profitability, and most of them on momentum. None has an alpha far from zero. The skilled rule's alpha is −1.7% a year, and its control's −1.7%. These fits count the years before 2013, when the rules held bills, and their loadings are over bills, not over the universe. So they say only that no rule earns more than its factors.

**Table 4.** Each rule's fit of its daily return over bills on the Fama-French five factors and momentum, from 9 December 2008, as the harness recorded it. The alpha is a year, with its Newey-West standard error. Each loading's standard error is between 0.02 and 0.05.

| Book | Alpha a year | Market | Size | Value | Profitability | Investment | Momentum | $R^2$ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Skilled filers | −1.7% (2.1%) | 0.66 | −0.08 | −0.04 | 0.17 | 0.00 | 0.10 | 0.62 |
| Filers by hash (control) | −1.7% (2.1%) | 0.65 | −0.08 | −0.05 | 0.18 | 0.02 | 0.08 | 0.63 |
| Resized, skilled filers | −1.9% (2.1%) | 0.66 | −0.08 | −0.04 | 0.17 | −0.00 | 0.10 | 0.64 |
| Resized, filers by hash | −2.4% (2.1%) | 0.66 | −0.07 | −0.04 | 0.19 | 0.00 | 0.09 | 0.63 |
| Weighted, skilled filers | −1.6% (2.2%) | 0.65 | −0.04 | −0.02 | 0.19 | 0.01 | 0.04 | 0.62 |
| Weighted, filers by hash | −1.0% (2.1%) | 0.65 | −0.05 | −0.03 | 0.20 | 0.01 | 0.03 | 0.63 |
| Amended, skilled filers | −1.7% (2.1%) | 0.66 | −0.08 | −0.05 | 0.17 | 0.01 | 0.09 | 0.63 |
| Amended, filers by hash | −1.5% (2.1%) | 0.65 | −0.08 | −0.05 | 0.18 | 0.03 | 0.08 | 0.62 |

## Discussion

The results reject both claims of copy trading for 13F filers in the largest US stocks, and the size, the increases and cuts, and the amendments of a position do not change this. A ranking of filers on their own past disclosed positions does not predict the outcome of their next ones: if anything, the filers with the best records did slightly worse. The positions opened by the filers that the ranking chose earn no more over the universe than those opened by filers chosen at random, at any holding from a week to six months. The rule built on the ranking is the same book as its control, and both trail buy-and-hold.

The three copy-trading studies of the repository now agree. Polymarket wallets showed skill that persisted, but a follower could not reach it in time. Insiders on Form 4 showed no skill that persisted. Filers on Form 13F show none either, over far more events: 1.3 million events of eligible filers, against 40,800 for insiders. Frazzini et al. (2018) find that six factors explain the return of Berkshire Hathaway's 13F stocks, with an alpha of only 0.3% a year. Their copy still had a higher Sharpe ratio than the market, so their result is about factors, not about the lag. Our own explanation, which this paper does not test, is the lag: a follower who reads 13F reports weeks after each quarter sees positions that the market has had time to price.

The small gain after all opened positions is the one result that the data almost support. It grows from zero after a week to about three quarters of a point after six months, with a t-statistic of 1.8. A fund opens a position after its own research, so the gain could reflect information. But part of it is the style of the stocks that funds buy. Those stocks load on momentum and on firms that invest more, and the factors take about two fifths of the gain after six months and all of it after three. What is left is not far from zero. Even taken at face value, the gain is not enough to beat buy-and-hold in these stocks once a rule must reset its weights.

## Limitations

- **The largest stocks only.** The universe is the S&P 100's members today and the former members that still trade. Funds may have more of an edge in smaller stocks, which this test leaves out. Lakonishok and Lee (2001) find that insiders' trades carry information mostly in smaller firms.
- **Survivorship.** At least 21 members of the index in December 2008 have no prices here, because they were delisted. The rules could not hold them, so the universe leans toward the firms that survived.
- **Increases and cuts by the share of the portfolio.** An increase or a cut is a change in the position's share of the filer's portfolio, which also moves with the prices of the filer's other holdings. A filer whose other positions fell can show an increase that it did not trade.
- **Amendments of the NEW HOLDINGS type only.** The second dataset reads the amendments that add positions, but not those that restate a report. A filer that skipped a quarter still gives no events for the next one.
- **Factors, not characteristics.** The repository cannot build the matched portfolios of Daniel et al. (1997), so the factor test uses each stock's loadings on six factors, fitted on its past year. A loading fitted on a year of daily returns has error, and a stock's style can change within the holding. The factors end on 30 October 2026, so the test leaves out the last six months of 126-bar outcomes.
- **No dividends.** The closes are not adjusted for dividends, for each stock and for the universe alike.
- **Late start.** The SEC's tables start in 2013, so a filer becomes eligible only after five outcomes, and the record covers 13 years.

## Conclusion

In the S&P 100's stocks from 2013 to 2026, a 13F filer's past record of disclosed positions does not predict the outcome of its next ones. The positions opened by the filers that look most skilled earn no more than those of filers chosen by a hash. The pre-registered rule that copies them grew 1 to 4.00 from October 2013, against 7.84 for buy-and-hold, and its control grew 1 to 4.03. For these stocks, copying skilled fund managers from their 13F reports does not pay.

## References

- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Carhart, M. M. (1997). *On persistence in mutual fund performance*. The Journal of Finance, 52(1), 57–82. [doi.org/10.1111/j.1540-6261.1997.tb03808.x](https://doi.org/10.1111/j.1540-6261.1997.tb03808.x).
- Daniel, K., Grinblatt, M., Titman, S., & Wermers, R. (1997). *Measuring mutual fund performance with characteristic-based benchmarks*. The Journal of Finance, 52(3), 1035–1058. [doi.org/10.1111/j.1540-6261.1997.tb02724.x](https://doi.org/10.1111/j.1540-6261.1997.tb02724.x).
- Fama, E. F., & French, K. R. (2015). *A five-factor asset pricing model*. Journal of Financial Economics, 116(1), 1–22. [doi.org/10.1016/j.jfineco.2014.10.010](https://doi.org/10.1016/j.jfineco.2014.10.010).
- Frazzini, A., Kabiller, D., & Pedersen, L. H. (2018). *Buffett's alpha*. Financial Analysts Journal, 74(4), 35–55. [doi.org/10.2469/faj.v74.n4.3](https://doi.org/10.2469/faj.v74.n4.3).
- Lakonishok, J., & Lee, I. (2001). *Are insider trades informative?* Review of Financial Studies, 14(1), 79–111. [doi.org/10.1093/rfs/14.1.79](https://doi.org/10.1093/rfs/14.1.79).
- Newey, W. K., & West, K. D. (1987). *A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix*. Econometrica, 55(3), 703–708. [doi.org/10.2307/1913610](https://doi.org/10.2307/1913610).
- Reichenbach, F., & Walther, M. (2026). *Testing market efficiency and market selection: Evidence from prediction markets*. SSRN working paper. [papers.ssrn.com/sol3/papers.cfm?abstract_id=7745681](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7745681).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).

## Appendices

### Reproduce

The series are on the project's Modal Volume, under `observations/sec-13f-filers/`, `observations/sec-13f-filer-sizes/` and `observations/french-library/`. The backtests pull it into their shared local store, with the closes. Then run the backtests, the study and the figures:

```bash
uv run python scripts/backtest.py fund-copy-skilled --family   # the eight trials
uv run python scripts/fund_copy_study.py                       # results.jsonl
uv run python scripts/fund_copy_size_study.py                  # adds the sizes' rows
uv run python scripts/fund_copy_factor_study.py                # adds the factors' rows
uv run python scripts/paper_figures.py                         # the figures
```

No step draws at random. The control's filers come from a hash that never changes: the fractional part of the CIK times the golden ratio.

### The units

The two rules are [`fund-copy-skilled`](https://open-familyoffice.com/strategies/fund-copy-skilled.html) and [`fund-copy-hashed`](https://open-familyoffice.com/strategies/fund-copy-hashed.html). The rule input `followed` is in `open_familyoffice/grammar/filer_reads.py`, and the fetchers in `open_familyoffice/data/markets/filers/holdings.py` and `open_familyoffice/data/markets/filers/sizes.py`. The size study is `scripts/fund_copy_size_study.py`, and the factor study `scripts/fund_copy_factor_study.py`. The measures are in `scripts/fund_copy_measures.py`, and the 162 identifiers of the 140 stocks are in their files in `registry/tickers/`.

### The models

Claude Opus 5.5, an Anthropic model, wrote the plan, the code, the study and this paper, as an agent of the repository. No person read the paper before it was published.

## Addenda

### 2026-12-26

**Two of the eight rules are now rejected, because the family has eleven trials (#4400).** Three later units joined the family. [`fund-breadth-top-fifth`](https://open-familyoffice.com/strategies/fund-breadth-top-fifth.html) ranks the stocks by the net count of all filers. [`fund-net-sellers-skipped`](https://open-familyoffice.com/strategies/fund-net-sellers-skipped.html) weights the stocks by traded value and leaves out those that filers leave, and [`fund-net-sellers-kept`](https://open-familyoffice.com/strategies/fund-net-sellers-kept.html) is its control. Over eleven trials, the DSR of the resized control falls from 0.981 to 0.937, and that of the resized skilled rule from 0.985 to 0.948. Both are below 0.95, so their verdicts go from *candidate* to *rejected*. The other six rules stay *candidate*. The returns of the eight rules don't change, and neither does a conclusion. The new pair agrees with the paper: the rule that reads the reports earned 1.7 points a year more than its control from October 2013, which is within chance (t = 0.85).
