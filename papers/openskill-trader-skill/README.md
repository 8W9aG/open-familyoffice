# Does an OpenSkill Rating Measure Trader Skill Better than a t-Statistic?

Our earlier papers measure a trader's skill as the t-statistic of its past returns. A Bayesian rating such as OpenSkill gives each trader an estimate and an uncertainty from its first result, so it may rank short records better. We rate Polymarket wallets, 13F filers and football teams with OpenSkill. In a prediction market, the price is the opponent: a wallet that buys at a fair price and has no skill gains no rating on average. In a simulation, this rating recovers planted skill a little better than the t-statistic. But its cautious score, the mean less three uncertainties, favours traders who buy at middle prices. On the real data it ranks worse. For the same Polymarket wallets, the top decile beats the bottom by 3.3 points a market in the next 30 days, against 20.0 points for the t-statistic. The paired difference is −16.6 points (t = −2.3). The rating's uncertainty is about five times too small. Among 13F filers, no score finds skill that persists. In football, OpenSkill forecasts worse than Elo, the pi-ratings and the closing odds, and it adds nothing to the odds. So OpenSkill, as pre-registered here, does not measure trader skill better than the t-statistic.

**Status:** Preprint. Work left: #3761 (a rank-neutral rating with grouped games).

## Introduction

To copy skilled traders, a follower needs a measure of skill that picks out the traders whose results will last. The project's studies of Polymarket wallets and of 13F filers use the t-statistic of each trader's past returns. Each market or position counts once, and a trader needs a minimum record, such as 25 settled markets or 5 ended positions. In Polymarket's daily Bitcoin markets, this measure finds skill that persists in rank, but no edge that a follower can take ([Does a Ranking Across Polymarket's Series Find Better Wallets to Copy in Its Daily Bitcoin Markets?](../polymarket-wallet-wide-ranking/README.md)). Among 13F filers, it finds no skill that persists ([Does Copying Skilled Fund Managers' 13F Positions Pay in S&P 100 Stocks?](../fund-copy/README.md)).

The t-statistic has three gaps that a rating system may fill. It gives an old result the same weight as a new one. It ignores the strength of the other side. And it needs a minimum record, whereas a rating gives each trader an estimate and an uncertainty from its first result. OpenSkill is a Bayesian rating system for games with many players and teams (Joshy, 2024). It keeps a mean $\mu$ and an uncertainty $\sigma$ for each player, and it updates both after each game, with the rules of Weng and Lin (2011). The question is whether such a rating, applied to traders, measures their skill better than the t-statistic.

The main problem is what a game is. A wallet that buys a contract at 0.95 wins about 95% of the time with no skill. So a plain win or loss would rate the buyers of favourites as skilled. We make the market's price the opponent, with a strength such that a trader with no skill wins with a chance equal to the price.

The contributions are these:

- A rating of traders in which the price is an opponent of known strength, so that a trader with no skill who buys at fair prices has an expected change of zero at any price.
- A simulation that tests five scores of skill for a bias towards a price, and for how well each recovers planted skill.
- Point-in-time tests of the rating against the t-statistic on the same Polymarket wallets and the same 13F filers as the earlier papers, with the paired difference of their spreads, and with a follower's return after costs.
- A test of the calibration of the rating's uncertainty on Polymarket.
- A comparison of OpenSkill with Elo, the pi-ratings and the closing odds in 28,895 football matches, and a test of whether any rating adds information to the odds.

The paper bears on research question 18 in [`docs/research-questions.md`](../../docs/research-questions.md), which asks whether a follower can earn by copying other investors' public positions.

## Related work

Weng and Lin (2011) give a Bayesian approximation for online ranking. After each game, it updates a Gaussian belief about each player's strength in closed form, so that a system can rate many players as their games come in. OpenSkill (Joshy, 2024) implements their models as an open Python package under the MIT licence. No study in this repository used the package, or TrueSkill, the system that it was built to rival, before this one. We use the package's full-pairing Bradley-Terry model (`BradleyTerryFull`) with its default settings. The package recommends its Plackett-Luce model for most uses. But a game here has only two sides, and the Bradley-Terry update has the closed form that the price-opponent design needs.

Reichenbach and Walther (2026, [review](../../docs/literature/polymarket-market-selection.md)) measure the skill of Polymarket wallets as the t-statistic of a wallet's gain per contract, clustered by market. They call a wallet skilled when that t-statistic, with the largest of three clusterings, is above 3.0 over at least 25 settled markets. The earlier papers of this project take both thresholds from them. The gain per contract already enters the price, because a contract bought at $p$ gains $1 - p$ when it wins and loses $p$ when it loses. Our rating keeps that property, and it adds a prior and an uncertainty.

In football, rating systems that read only results are common, and the project has tested two. The goal-based Elo rating of Hvattum and Arntzen (2010) and the pi-ratings of Constantinou and Fenton (2013) each underlie a rule in this repository, `football-elo-disagreement` and `football-pi-ratings`. Both rules were rejected after they lost money against the odds. Teams are the use that OpenSkill was built for, so football tests the package where it should do best.

The 13F test uses the errors of Newey and West (1987, [review](../../docs/literature/newey-west-hac.md)), because the 63-day outcomes of nearby months overlap, as in the fund-copy paper.

## Method

**Terms.** A *contract* of a side pays \$1 if that side wins and nothing if it loses, so its price reads as an implied probability. A *wallet* is the address that holds a Polymarket trader's contracts. Its *return per dollar* in one settled market is its profit over the dollars that it paid as a taker there. A *13F filer* is an institutional manager that reports its long holdings each quarter on Form 13F. Its *position outcome* is the return of a stock in the 63 trading days after the filer's opened or closed position became public, less the return of an equal-weighted universe of the same 140 stocks. The outcome is signed, so that a closed position gains when the stock falls. *Out-of-sample* means that a score at a date reads only results that were known by that date. The *log loss* of a forecast is minus the log of the chance that it gave to the result. It is a proper scoring rule: lower is better.

**Three scores.** At each date, each trader has three scores, each from its results that were known by then.

- The *t-statistic* of the trader's returns, as in the earlier papers.
- The *OpenSkill rating*. Each result is one game against an opponent, rated when the result became known. The score is the cautious rating $\mu - 3\sigma$, which ranks a trader high only when its rating is both high and certain.
- The *shrunk mean*, the baseline that the issue asked for. With results $r_i$ that became known at times $t_i$, its value at time $t$ is

$$
S(t) = \frac{\sum_i w_i \, r_i}{\sum_i w_i + k}, \qquad w_i = 2^{-(t - t_i)/h}
$$

with a half-life $h$ of 90 days and $k = 10$ results at zero. A short or old record is pulled towards zero, as a rating's prior would pull it.

**The price as an opponent.** The update of a two-player game in the Bradley-Terry model moves a player's mean by

$$
\Delta\mu = \frac{\sigma^2}{c}\,(s - q), \qquad q = \frac{1}{1 + e^{-(\mu - \mu_o)/c}}
$$

where $s$ is 1 for a win and 0 for a loss, $\mu_o$ is the opponent's mean, and $c$ is the scale of the game, from both players' variances and the model's $\beta$. We set the opponent's mean to

$$
\mu_o = \mu_0 - c \, \mathrm{logit}(p)
$$

where $\mu_0$ is the prior mean and $p$ is the price. Then a player at $\mu_0$ wins with the model's chance $q = p$. If its true chance of a win is also $p$, its expected change is $p(1 - q) - (1 - p)q = 0$, at any price. A player above $\mu_0$ has its log-odds of a win raised by $(\mu - \mu_0)/c$. The opponent's $\sigma$ is $10^{-3}$, so its strength is known, and the price is clipped to the range 0.01 to 0.99. The model's settings are the package's defaults: $\mu_0 = 25$, $\sigma_0 = 25/3$, $\beta = 25/6$, and a drift $\tau = 25/300$ that the package adds to each variance before each game. No setting was tuned on the data.

**The game in each market.** On Polymarket, each wallet plays one game in each settled market that it traded. Its side is the side on which it paid more dollars, and its price is its dollar-weighted mean price on that side. It wins when that side won. A market that paid half has no winner, so it is no game, but its returns still count in the other two scores. One game for each trade would treat the trades of one wallet in one market as independent, and they are not. Of the 3,172,956 pairs of a wallet and a market, 1,127,535 (36%) had dollars on both sides. Their minor side does not enter the game.

Among 13F filers, each position outcome is one game against the universe at a price of 0.5, rated on the day on which its 63 days end. The filer wins when its signed excess return is above zero. The shrunk mean reads the same signed excess returns. A per-outcome game reads each result when it ends, as the t-statistic does, so all three scores read the same information.

**Data.** The Polymarket data are those of the wide-ranking paper: the taker trades of six series (four daily crypto series, monthly Bitcoin price targets and the Federal Reserve's rate decisions), known up to 17 December 2026. They hold 4,012 settled markets and 894,172 wallets. The 13F data are those of the fund-copy paper: 1,455,516 opened and closed positions of 11,002 filers in 140 S&P 100 stocks, from May 2013 to December 2026. The football data are the match results and odds of football-data.co.uk for the five divisions of `football-pi-ratings`: England's Premier League, Championship and League Two, Germany's 2. Bundesliga and France's Ligue 2.

**Trials.** This study runs no new strategy, so the harness records no new trial. Each ranking is a diagnostic. On Polymarket there are four new rankings and one follower. Among 13F filers there are two new rankings of two outcomes and two followers. In football there are four forecasts and three blends with the odds. We fixed the game, the score, the settings and the tests on the issue before any run on real data. The only change after the first run was a bug that a unit test found before any football result: the home-advantage player started at $\mu = 25$, and OpenSkill adds a team's means, so it now starts at 0.

**Replication.** The t-statistic rankings on Polymarket are computed again from the stored trades, and the script stops unless each decile's mean matches the wide-ranking paper's within $10^{-6}$. They matched. Among 13F filers, the events match the fund-copy paper's exactly. But the closes in the shared store have been pulled again since that paper's run, so the t-statistic's spread of signed excess returns is now −0.25 points (t = −1.2), against the published −0.32 points (t = −1.5). All three scores are compared on today's closes.

**The figures.** Figure 1 moves: it builds up the deciles one score at a time, because its argument is the change from one score to the next. The other figures are still.

## Does the rating favour traders at some prices?

With no skill, a score should give each price its fair share of the top of a ranking, and none of the five scores does. We simulate 1,000 traders at each of three prices, 0.1, 0.5 and 0.9. Each plays 25 games at a fair price, so its true chance of a win is the price. We rank the 3,000 traders together by each score, and count the share of each price in the top decile. With no bias, each price has 33%. Figure 2 shows the shares.

![Figure 2: five groups of three bars. A plain win or loss puts 100% of the top decile on buyers at 0.9. The cautious rating puts 75% on buyers at 0.5. The t-statistic puts 74% on buyers at 0.9, and the shrunk mean 77% on buyers at 0.1.](media/no_skill.svg)

**Figure 2.** The share of each price in the top decile of 3,000 simulated traders with no skill, by score. The horizontal line is the fair share of 33%.

A plain win or loss, in which the opponent is a player at the prior mean, puts all of the top decile on buyers at 0.9. This is the bias that the issue expected, and it is why we did not run that game on real data. With the price as an opponent, the mean $\mu$ comes nearer: 33% at 0.1, 18% at 0.5 and 49% at 0.9. But the cautious score $\mu - 3\sigma$ has a bias of its own. It puts 75% of the top decile on buyers at 0.5, 25% on buyers at 0.1, and none on buyers at 0.9. A game at an extreme price tells the model less about a player, so its $\sigma$ falls more slowly, and its cautious score stays lower.

The two other scores are not neutral either. The t-statistic puts 74% of the top decile on buyers at 0.9. In 25 games at 0.9, a trader often has no loss, or one, and a record of many small gains has a high t-statistic. The shrunk mean puts 77% on buyers at 0.1, because a win at 0.1 returns nine times the stake. So each score sorts traders partly by the prices that they pay, and on real data each will mix that with skill.

## Does the rating recover planted skill?

With planted skill, the price-opponent rating recovers the order of the traders a little better than the t-statistic. We simulate 1,000 traders, each with a skill drawn from −0.5 to 0.5 in the log-odds of a win, and a price drawn from 0.05 to 0.95 in each game. Table 1 gives the Spearman correlation of each score with the planted skill.

**Table 1.** The Spearman correlation of each score with the planted skill of 1,000 simulated traders, by the length of their record.

| Score | 5 games | 25 games | 100 games |
| --- | --- | --- | --- |
| OpenSkill, price as opponent, $\mu - 3\sigma$ | 0.26 | 0.48 | 0.72 |
| OpenSkill, price as opponent, $\mu$ | 0.26 | 0.48 | 0.72 |
| OpenSkill, plain win or loss | 0.20 | 0.40 | 0.65 |
| t-statistic | 0.21 | 0.42 | 0.70 |
| Shrunk mean | 0.20 | 0.42 | 0.68 |

The gain is largest on short records: 0.26 against 0.21 for the t-statistic at 5 games. At 100 games the two are close, 0.72 against 0.70. Here every trader buys across the whole range of prices, so the bias of Figure 2 averages out. So the rating should help where records are short and the prices that traders pay are alike, and it may hurt where they are not.

## Does the rating predict a Polymarket wallet's next 30 days?

On Polymarket, the rating predicts the next 30 days much worse than the t-statistic. We follow the wide-ranking paper. At each of 21 cut-offs, 30 days apart, we rank the wallets by each score from the markets of the six series that had settled. Then we take each wallet's mean return per dollar in the daily Bitcoin markets that settled in the next 30 days. The *same wallets* are those with 25 settled Bitcoin markets, which the t-statistic ranked in that paper. *Every wallet* means each wallet with a rated market for OpenSkill and the shrunk mean, and each wallet with 25 settled markets in any series for the t-statistic. Table 2 gives the deciles of the same wallets, and Figure 1 draws them.

![Figure 1, animated: ten groups of three bars, one bar per score, built up one score at a time. The t-statistic's bottom decile is at −22.9% and its top at −3.0%. OpenSkill's bottom decile is at −3.0% and its top at +0.3%.](media/deciles.svg)

**Figure 1.** Each decile's mean return per dollar in the daily Bitcoin markets that settled in the 30 days after each cut-off, before fees, for the same wallets ranked by each score. The bars build up one score at a time, and the last frame shows all three.

**Table 2.** Each decile of each score for the same wallets. The value is the mean over cut-offs of the decile's mean return per dollar in the next 30 days, with its standard error in points. The t-statistic column repeats the wide-ranking paper.

| Decile | t-statistic | OpenSkill, $\mu - 3\sigma$ | Shrunk mean |
| --- | --- | --- | --- |
| 1 (lowest) | −22.9% (3.6) | −3.0% (6.1) | −22.3% (5.7) |
| 2 | −2.4% (11.8) | −9.8% (3.7) | −13.2% (4.1) |
| 3 | −11.5% (1.6) | −14.9% (2.1) | −8.1% (2.5) |
| 4 | −12.2% (2.9) | −19.3% (2.7) | −11.3% (2.5) |
| 5 | −10.5% (3.4) | −17.8% (2.1) | −6.5% (2.5) |
| 6 | −14.4% (2.3) | −10.7% (2.5) | −5.3% (2.9) |
| 7 | −5.0% (2.8) | −14.2% (2.6) | −4.0% (1.8) |
| 8 | −5.8% (3.0) | −8.0% (2.6) | −1.8% (2.6) |
| 9 | −7.1% (2.1) | −6.5% (3.2) | −3.6% (1.9) |
| 10 (highest) | −3.0% (1.7) | +0.3% (1.7) | −10.8% (1.8) |
| Top less bottom | +20.0 points (t 5.2) | +3.3 points (t 0.5) | +11.5 points (t 2.2) |

For the same wallets, OpenSkill's top decile less its bottom decile is 3.3 points a market (t = 0.5), against 20.0 points (t = 5.2) for the t-statistic. The paired difference over the 20 cut-offs is −16.6 points, with a standard error of 7.2 points (t = −2.3). The fault is at the bottom. OpenSkill's lowest decile lost only 3.0% a market, while its deciles 3 to 5 lost 15% to 19%. The cautious score puts at the bottom the wallets with the largest $\sigma$. These are the wallets with fewer games, or with games at extreme prices, as Figure 2 suggests, and not the wallets that lose most. The top decile is at +0.3%, against −3.0% for the t-statistic, but the difference is within the noise.

The shrunk mean is between the two: 11.5 points (t = 2.2), and −8.5 points against the t-statistic (standard error 5.0 points, t = −1.7). Its top decile lost 10.8% a market, which suggests that it puts at the top wallets that won once on a cheap contract.

For every wallet, the rating does better than for the same wallets, but still worse than the t-statistic. Its spread is 9.8 points (t = 2.0), against 21.4 points (t = 4.0), and the paired difference is −11.6 points (standard error 8.1 points, t = −1.4). One cut-off carries its decile 2, at +254% with a standard error of 284 points, so we do not read that value. The shrunk mean for every wallet gives a spread of −6.8 points (t = −0.4): with no minimum record, its bottom decile holds wallets with one cheap win and one loss.

## Is the rating's uncertainty calibrated?

The rating's uncertainty is far too small. If the ratings were calibrated, a wallet's excess wins over the price, $y - p$, would rise one for one with the rating's predicted edge, $q - p$, out of sample. We take each rated wallet's games in the Bitcoin markets of the 30 days after each cut-off, with the rating at the cut-off: 142,081 games. The least-squares slope of $y - p$ on $q - p$ is 0.19, with a standard error of 0.023, clustered by the 611 times at which the markets settled. Its distance from 1 has a t-statistic of −35.

So the rating's edges are about five times too large. The model treats each game as independent. But many markets settle at the same moment on related events, such as the four daily crypto markets of one day, and a wallet often trades several of them. Their results move together, so each one adds less information than the model counts, and $\sigma$ falls too fast. A smaller $\sigma$ makes the cautious score trust the mean too soon, which is a second reason why it ranks badly.

## Does a follower of the rating earn more?

A follower of the rating's top 20 wallets loses. At each Bitcoin trade, the follower takes the 20 wallets with the highest cautious rating from the markets that had settled. It follows a trade when the leader's side last traded from 5c to 95c, and it buys the same side at the leader's price or at a delay, after Polymarket's taker fee, as in the wide-ranking paper. Table 3 gives the gains.

**Table 3.** The mean return per dollar of a follower of the top 20 wallets, after the taker fee, by delay, averaged within each market first. The t-statistic is over markets. The wide-ranking paper's top 20 by the t-statistic, ranked on every series, are beside it.

| Leaders | Leader's price | Next trade | 1 minute | 1 hour |
| --- | --- | --- | --- | --- |
| Top 20 by OpenSkill | −3.9% (t −1.7) | −3.9% (t −1.7) | −2.5% (t −0.8) | +2.1% (t 0.2) |
| Top 20 by t-statistic | +1.4% (t 0.5) | +1.6% (t 0.6) | +1.1% (t 0.4) | −2.3% (t −0.8) |

The rating's top 20 traded often: 178,780 followed trades in 562 markets. The follower lost 3.9% a dollar at the next trade (t = −1.7), against a gain of 1.6% (t = 0.6) behind the t-statistic's top 20. Neither is far from zero, and neither group gives the follower an edge.

## Does the rating find skill among 13F filers?

Among 13F filers, no score finds skill that persists, and the rating does no better than the t-statistic. We follow the fund-copy paper. In each month, each score ranks the events of filers with at least 5 ended outcomes into fifths. The spread of the top fifth over the bottom fifth is averaged over 155 months, with Newey-West errors of 6 lags. Table 4 gives the spreads, and Figure 4 draws the fifths.

**Table 4.** The top fifth less the bottom fifth, in points over 63 trading days, averaged over 155 months with Newey-West errors, and the paired difference from the t-statistic.

| Score | Signed excess, all events | Against the t-statistic | Opened positions | Against the t-statistic |
| --- | --- | --- | --- | --- |
| t-statistic | −0.25 (t −1.2) | | −0.57 (t −2.0) | |
| OpenSkill, $\mu - 3\sigma$ | −0.39 (t −1.7) | −0.14 (t −0.4) | −0.15 (t −0.4) | +0.42 (t 0.9) |
| Shrunk mean | −0.41 (t −1.7) | −0.16 (t −0.5) | −0.58 (t −1.6) | −0.01 (t −0.0) |

![Figure 4: five groups of three bars, one group per fifth. Every score's fifths are between +0.14% and +0.33%, and the top fifth is below the bottom fifth for each score.](media/fund.svg)

**Figure 4.** Each fifth's mean signed return over the equal-weighted universe in the 63 trading days after an opened or closed position became public, by the filer's score at that time.

Each score's top fifth is below its bottom fifth, so a good record does not predict a good next position. The rating's spread of −0.39 points is not far from the t-statistic's −0.25 points: their paired difference is −0.14 points (t = −0.4). A filer's game here is against the universe at a price of 0.5, so the bias of Figure 2 does not enter. This suggests that the null result comes from the filers, not from the score.

A follower who buys after the positions that the rating's top fifth opened earns 0.49% over the universe in 63 trading days (t = 1.3), from 197,933 opened positions, before costs. In the cost model, a round trip in these stocks costs about one spread, near 2.5 basis points, and a commission, so costs do not change the sign. But the gain is not far from zero. The fund-copy paper found 0.65% for filers chosen by a hash, on the closes of its run, so a random choice did as well.

## Does OpenSkill rate football teams better than Elo and the pi-ratings?

In football, OpenSkill forecasts worse than Elo and the pi-ratings, and no rating adds information to the closing odds. Each rating reads the matches in date order. Its number for a match goes through the same causal ordered logit, which each division refits every 7 days once it has 300 matches in which both teams had 20 rated matches. This is the rule of `football-pi-ratings`. For OpenSkill, each team is a player of its division, and a home-advantage player of the division joins the home team. A draw is a tie. We also score the package's own chances of a win and a draw. The closing odds have the margin taken out, from the sharpest closing book. Figure 3 gives each forecast's log loss over the 28,895 matches from July 2012 to May 2026 that every forecast covers.

![Figure 3: five horizontal bars of mean log loss. Closing odds 1.027, Elo 1.046, pi-ratings 1.049, OpenSkill 1.051, and OpenSkill's own chances 1.068.](media/football.svg)

**Figure 3.** The mean log loss of each forecast over the same 28,895 matches. Lower is better.

The closing odds have a log loss of 1.027. Elo has 1.046, the pi-ratings 1.049, and OpenSkill through the ordered logit 1.051. OpenSkill is worse than Elo by 0.0050 a match (t = 4.0, with errors clustered by day), and worse than the pi-ratings by 0.0026 (t = 2.1). The package's own chances are worse still, at 1.068. Its chance of a draw comes from a fixed rule, not from the data, which may explain the gap of 0.014 from its fit through the ordered logit. Every rating is behind the odds by 0.019 to 0.038 a match, each with a t-statistic above 9.

The last test asks whether a rating adds information to the odds. We fit a pooled ordered logit on the odds' log ratio of a home win to an away win, refit every 7 days from 1,000 earlier matches, with and without each rating's number. Over 27,876 matches, adding OpenSkill changes the log loss by −0.00003 (t = −0.2). Adding Elo changes it by +0.00008 (t = 0.5), and the pi-ratings by +0.00015 (t = 1.0). So the closing odds already hold what each rating knows. The issue asked for a betting rule only if a rating adds information to the odds, so we write none.

## Discussion

The rating fails on real traders for two reasons that the simulation and the calibration test name. First, its cautious score sorts traders by the prices that they pay, as well as by their skill. With no skill, it puts three quarters of the top decile on buyers at middle prices. Polymarket's wallets differ in the prices that they pay, so on real data the score's bottom decile holds wallets with an uncertain rating, not those that lose. Second, the rating's uncertainty is about five times too small, because markets that settle together are not independent games. Each fault is in the pre-registered design, not in the package, and #3761 tests a design that addresses both: a score that is neutral across prices, and games that settle together grouped into one update.

The t-statistic is not neutral across prices either: with no skill, it puts 74% of the top decile on buyers of favourites. It still ranks the same wallets far better than the rating, which suggests that its bias costs less on this data. One reading is that the t-statistic's bias falls on traders with long runs of small gains, who seldom have the lowest returns next. The rating's bias falls on the bottom decile, which carries most of the t-statistic's spread in the wide-ranking paper.

Among 13F filers, where the price of each game is the same, the rating and the t-statistic agree: neither finds skill that persists. In football, the rating is a little worse than the two older ratings. The pi-ratings and Elo read goal margins, while OpenSkill reads only the result, so it uses less of each match. No rating improves on the closing odds, which agrees with the rejection of the repository's Elo and pi-rating rules. It also agrees with Angelini and De Angelis (2019, [review](../../docs/literature/football-betting-efficiency.md)), who find the mean odds of 11 European leagues efficient.

## Limitations

- **One design was tested.** We pre-registered one game, one score and the package's default settings, and we did not tune them. A neutral score, grouped games or another $\tau$ may do better, and #3761 tests the first two.
- **The minor side is left out.** A wallet with dollars on both sides of a market plays only its main side, and 36% of the wallet-market pairs had both sides.
- **Taker trades only.** As in the wide-ranking paper's first sections, the rating reads only taker trades, not the maker's side of each fill.
- **The 13F closes moved.** The t-statistic's 13F spreads differ from the published ones because the closes were pulled again. The comparison here is like for like, but it is not the published sample's prices.
- **The price must be fair.** With no skill, a trader's chance of a win equals the price only when prices are calibrated. Snowberg and Wolfers (2010, [review](../../docs/literature/favourite-longshot-bias.md)) find that betting odds overprice longshots and underprice favourites. If Polymarket's prices have that bias, buyers of favourites gain rating with no skill, and buyers of longshots lose it.
- **A game against the universe at 0.5.** A 13F filer's chance of beating the universe with no skill may not be 0.5, because stock returns are skewed. The same offset applies to every filer, so it does not change the ranking within a month, but it moves each filer's mean.
- **Costs of the 13F follower** are estimated from the cost model's spread, not replayed through the harness.

## Conclusion

As pre-registered, an OpenSkill rating does not measure trader skill better than the t-statistic. With the price as an opponent, its update gives a trader with no skill no gain at any price, and it recovers planted skill a little better than the t-statistic in a simulation. But its cautious score favours traders at middle prices, and its uncertainty is about five times too small on Polymarket. For the same wallets, its spread is 3.3 points against 20.0 for the t-statistic. Among 13F filers, no score finds skill that persists. In football, it forecasts worse than Elo, the pi-ratings and the odds, and adds nothing to the odds. No copy or betting rule follows.

## References

- Constantinou, A. C., & Fenton, N. E. (2013). *Determining the level of ability of football teams by dynamic ratings based on the relative discrepancies in scores between adversaries*. Journal of Quantitative Analysis in Sports, 9(1), 37–50. [doi.org/10.1515/jqas-2012-0036](https://doi.org/10.1515/jqas-2012-0036).
- Angelini, G., & De Angelis, L. (2019). *Efficiency of online football betting markets*. International Journal of Forecasting, 35(2), 712–721. [doi.org/10.1016/j.ijforecast.2018.07.008](https://doi.org/10.1016/j.ijforecast.2018.07.008).
- Hvattum, L. M., & Arntzen, H. (2010). *Using ELO ratings for match result prediction in association football*. International Journal of Forecasting, 26(3), 460–470. [doi.org/10.1016/j.ijforecast.2009.10.002](https://doi.org/10.1016/j.ijforecast.2009.10.002).
- Joshy, V. (2024). *OpenSkill: A faster asymmetric multi-team, multiplayer rating system*. Journal of Open Source Software, 9(93), 5901. [doi.org/10.21105/joss.05901](https://doi.org/10.21105/joss.05901).
- Newey, W. K., & West, K. D. (1987). *A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix*. Econometrica, 55(3), 703–708. [doi.org/10.2307/1913610](https://doi.org/10.2307/1913610).
- Reichenbach, F., & Walther, M. (2026). *Testing market efficiency and market selection: Evidence from prediction markets*. SSRN working paper. [papers.ssrn.com/sol3/papers.cfm?abstract_id=7745681](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7745681).
- Snowberg, E., & Wolfers, J. (2010). *Explaining the favorite–long shot bias: Is it risk-love or misperceptions?* Journal of Political Economy, 118(4), 723–746. [doi.org/10.1086/655844](https://doi.org/10.1086/655844).
- Weng, R. C., & Lin, C.-J. (2011). *A Bayesian approximation method for online ranking*. Journal of Machine Learning Research, 12, 267–300. [jmlr.org/papers/v12/weng11a.html](https://jmlr.org/papers/v12/weng11a.html).

## Appendices

### Reproduce

The rating uses the `openskill` package, version 6.2.0, in the project's `dev` dependency group. Stage the Polymarket series from the Volume as the wide-ranking paper's *Reproduce* appendix says. The 13F part reads the shared store of `scripts/backtest.py`, and the football part reads the staged football-data matches. Then run each part, and draw the figures:

```bash
uv run python scripts/skill_rating_study.py simulation   # seed 3709
uv run python scripts/skill_rating_study.py polymarket
uv run python scripts/skill_rating_study.py fund
uv run python scripts/skill_rating_study.py football
uv run python scripts/paper_figures.py
```

Each part replaces its own lines in `results.jsonl`. The simulation's seeds are 3709 for the traders with no skill, and 3709 plus the record length for the planted skill. The measures are in `scripts/skill_rating_measures.py`, the simulation in `scripts/skill_rating_simulation.py`, and each part's code is in `scripts/skill_rating_polymarket.py`, `scripts/skill_rating_fund.py` and `scripts/skill_rating_football.py`. `tests/test_skill_rating.py` tests them, including that a trader with no skill has an expected change of zero at any price.

### The deciles for every wallet

**Table 5.** Each decile for every wallet. The value is the mean over 21 cut-offs of the decile's mean return per dollar in the next 30 days, with its standard error in points. The t-statistic column repeats the wide-ranking paper.

| Decile | t-statistic | OpenSkill, $\mu - 3\sigma$ | Shrunk mean |
| --- | --- | --- | --- |
| 1 (lowest) | −24.4% (3.8) | −15.5% (2.1) | +6.0% (24.4) |
| 2 | −8.3% (7.0) | +254.0% (284.4) | −8.6% (1.8) |
| 3 | −7.7% (3.3) | −2.9% (3.9) | −8.1% (1.2) |
| 4 | −10.2% (3.0) | −7.1% (3.2) | −9.9% (3.1) |
| 5 | −11.6% (2.0) | −9.7% (3.6) | −2.7% (5.6) |
| 6 | −6.2% (3.3) | −5.8% (2.1) | −5.5% (7.1) |
| 7 | −12.1% (1.8) | −7.7% (2.1) | +7.8% (8.7) |
| 8 | +11.4% (15.3) | −10.0% (2.5) | −10.3% (3.0) |
| 9 | −6.6% (3.4) | −7.9% (1.7) | −7.2% (1.8) |
| 10 (highest) | −3.0% (4.4) | −5.7% (4.9) | −0.9% (7.5) |
| Top less bottom | +21.4 points (t 4.0) | +9.8 points (t 2.0) | −6.8 points (t −0.4) |
