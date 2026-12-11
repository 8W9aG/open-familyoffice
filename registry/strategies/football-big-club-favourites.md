# Back last season's top three clubs when they are strong favourites, outside Spain

Draw `draw-1211094043`: an explore draw for a quarterly strategy in the sports betting market. Its suggestions put first the divisions P1, F2, D2, D1 and SP2, the dataset football-data, and five ideas from the D1 and SP1 research reports. The D1 ideas on the ghost-game home share and on draws are built in `football-low-home-share-away` and `football-draws-other-divisions`. This unit builds the third idea of SP1's report, "Big clubs or all favourites". This thesis was written before any test. A betting strategy is replayed match by match, on match dates; its horizon label is quarterly.

## In brief

- **Claim:** Strong favourites that were among their division's three best clubs last season are priced too long outside Spain, so backing them beats the price.
- **Rule:** Bet one unit at Pinnacle's pre-match price on a home or away team with a fair probability above 0.6 that was in its division's top three last season, in eleven divisions.
- **Result:** Sharpe -0.23 and -0.0% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 43%; rejected.

## The claim

In SP1's research report, outcomes priced over 0.6 at Pinnacle's close, with the margin scaled out, returned +1.9% a bet from August 2012 to May 2025. Of those 1,439 bets, the 941 on Barcelona, Real Madrid and Atlético Madrid returned +2.4% a bet, and the other 498 returned +1.0%. If the bias follows the big clubs and not the price, then a strong favourite that was one of its division's three best clubs last season is priced too long in every league. One unit on such a team at Pinnacle's pre-match price, in the eleven registered divisions other than SP1, returns more than 0 a unit staked.

## The mechanism

Forrest and Simmons (2008) argue that Spanish bookmakers set better odds on the clubs with the most supporters, because those supporters bet on their own club whatever the price, and a bookmaker that competes for their money shades the price in their favour. The big clubs of a league have the most supporters, and last season's top three is a public, causal proxy for them. The bettors who lose to the rule are the ones on the other side of those prices: the bookmaker's margin on the big club is smaller, and the bettors who back the opponent or the draw pay for it.

The counter-claim is strong. The SP1 figures are inside two standard errors (+1.9% with a standard error of 1.6%), the big-club split was found after the fact in one league, and Pinnacle is a sharp bookmaker that takes large bets, so a sentiment shade there would be small. The registry has many favourite rules, and none has beaten its price by much: `football-favourites-best-price`, `football-favourites-pinnacle-value-all-divisions` and `football-favourites-southern-europe` are among them. `football-relegated-clubs`, which backed relegated clubs on the same Forrest and Simmons argument, also lost.

## The sources

- SP1's research report, `docs/tickers/SP1.md`, section 4 ("Calibration at Pinnacle's close") and section 8, the third idea ("Big clubs or all favourites"), with `data_through: 2026-05-24`. The report read the full history up to that day, so the idea carries hindsight: it is counted as a trial, and the spec's `source` sets `sample_end: 2026-05-24`. This unit removes SP1 from the test, so the eleven divisions are out of sample for the idea over all their years. The span after the source date is the few match dates to the data's end.
- Forrest and Simmons (2008), sentiment in the betting market on Spanish football. Its review is open as issue #1691; this run did not read it, as an unattended run reads no outside page. The report states no sample end for it, so the thesis gives none.
- Angelini and De Angelis (2019), `docs/literature/football-betting-efficiency.md`, on which leagues' favourites are priced too long.

## What the dependency graph says

SP1's report, section 4: `registry/graphs/all.json` has no edge into or out of SP1. The graph reads daily series, and a match table is not one. The same holds for the other eleven divisions. So this thesis uses no edge, and it agrees or disagrees with none.

## The exact rule

- Tickers: E0, E1, E2, E3, D1, D2, I1, I2, SP2, F2 and G1 from football-data.co.uk, on pre-closing odds. SP1 is left out, because the idea was found in it.
- Big clubs: at each match date, from the played matches before it, the table of each division's previous season (3 points a win, 1 a draw). Of the clubs that play in the division this season and also played in it last season, the three with the most points last season are its big clubs. Ties on points go by goal difference, then goals scored. A division with no previous season in the data has no big clubs, so its first season is not bet. The big clubs are set only once the season's first round is played, that is once a club has played two matches of the season; the clubs that play this season are the clubs with a played match of the season. (This last sentence was added before any test: the first unit test showed that on a season's first date the clubs that play this season are not yet known, so a smaller club could rank in the top three.)
- Fair probabilities: Pinnacle's pre-match home, draw and away odds, as probabilities scaled to sum to 1.
- Bet: one unit on the home or the away team when that team is a big club and its fair probability is above 0.6. A match between two big clubs can have at most one such team, as two fair probabilities above 0.6 can't sum to 1 or less. The draw is never bet.
- Price: Pinnacle's own pre-match price on the team. Stake 1% of the bankroll a unit.
- No bet without all three of Pinnacle's prices, or from 23 July 2025, when football-data says Pinnacle's odds became out of date.
- Forecast for the scoring checks: Pinnacle's fair probabilities when it has prices, else the mean-odds probabilities of `football-favourites-best-price`.
- Benchmark: cash.
- Parameters: `min_prob: 0.6`, `top: 3`, `unit_stake: 0.01`. They are the report's, and the rule is run once.

## The result expected, and what refutes it

Expected: a return per unit staked from −2% to +2%. Pinnacle's pre-match margin on a strong favourite is near 1% to 2%, and the SP1 bias at the close was +2.4% a bet for the big clubs, inside two standard errors.

Refuted if the return per unit staked over all bets is not above 0. Also refuted if the closing line value is not above 0: a price that is too long should shorten before kick-off. The report's own test, that the big clubs' strong favourites do better than the others' by one standard error, is reported after the test as a description from the same matches, not as a second trial.

## The test

`uv run python scripts/backtest.py football-big-club-favourites`, run once with the parameters above. The record is `backtests/football-big-club-favourites.json`. The first run cut the spec's `cite` at "issue", because an unquoted ` #` starts a YAML comment. The cite was quoted and the unit was run again with no other change, and the result is the same.

- **Verdict:** rejected. The span is August 2000 to May 2026 (6,267 match dates). Pinnacle's prices in the files start in July 2012, so every bet is from 2012/13 to July 2025. The bankroll returned −0.0% a year with a Sharpe of −0.23 and a drawdown of 42.8%. Bills returned +1.9% a year.
- **Bets:** 3,470, on strong favourites at prices from 1.05 to 1.63.
- **Return per unit staked:** −1.21%, with a standard error near 1.05%. A price-matched random bet returned −3.21% (p = 0.03), and a bet on the favourite −5.90%. So the big clubs lost less than a random bet at the same prices, but they did not beat their price.
- **Closing line value:** −1.91%, and only 32.7% of bets beat the close. The big club's price lengthened before kick-off more often than it shortened, so the market did not move toward the rule's view.
- **Scores:** Pinnacle's pre-match forecast has a log score of 1.0175 and a Brier score of 0.6102, worse than the close's 1.0142 and 0.6080. The forecast is Pinnacle's, not the rule's, so this only says that the pre-closing odds are less accurate than the closing odds.
- **After the source:** only 2 match dates follow SP1's report (24 May 2026), too few to judge. The eleven divisions are out of sample for the idea over all their years, as SP1 is left out.
- **Big clubs against the rest** (the report's own test; a description after the test, from the same matches and the same rule with the big-club filter turned around, not a trial): the 4,201 strong favourites that were not big clubs returned −0.64% a unit at Pinnacle's pre-match price, with a standard error near 1.05%. The big clubs' 3,470 returned −1.21%. The difference is −0.57% with a standard error of 1.49%: less than one standard error, and on the other side from SP1's.
- **By division** (the same description): the big clubs' return was above zero in G1 (+2.3%, 550 bets), I1 (+2.3%, 669), F2 (+5.1%, 98) and E2 (+1.0%, 138), and below it in the other seven. D1 was the worst large division, at −6.0% over 719 bets. Each division's figure has a standard error of 2% or more, so none is clear of noise.

## Did the thesis hold?

No. The return per unit staked is −1.2%, below 0, and the closing line value is −1.9%, below 0, so both refutation tests hold. The report's own test fails too: outside Spain the big clubs' strong favourites did no better than the other strong favourites, and the difference is less than one standard error. The SP1 split (+2.4% against +1.0% at the close) does not carry to the other divisions, so the bias that SP1 shows does not follow last season's best clubs. Pinnacle's pre-match price, a sharp price with a small margin, left about −1% a bet on strong favourites whoever they were.

## What the unit had to do without

- Pinnacle's closing price cannot be bet: the harness bets only a pre-match price, so the test is at Pinnacle's pre-match price, with a larger margin than the close's. The SP1 figures were at the close.
- Last season's top three is a proxy for the clubs with the most supporters. Attendance or betting-volume data by club would measure the supporters directly. In second divisions the top three of last season are mostly promoted, so the big clubs there are the next ones down, and few of them are strong favourites.
- The bets stop in July 2025, when Pinnacle's odds in the files became out of date, and the span after the source is 2 match dates.

## Literature issues

None new. Forrest and Simmons (2008) is open for review as issue #1691. Angelini and De Angelis (2019) is reviewed in `docs/literature/football-betting-efficiency.md`. No outside source was read: this was an unattended run, which does not search the web.
