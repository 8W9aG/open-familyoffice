# Lay a champion that has already clinched the title

The second trial in the family of `football-clinched-champion-fade`. It was drawn as `draw-1224022431`: a revise draw in sports betting, at a quarterly horizon, of `football-clinched-champion-fade`.

## In brief

- **Claim:** A clinched champion drops points through draws and losses, so laying it beats outright underdog bets and bills.
- **Rule:** In each match of a clinched champion across twelve divisions, split 1% equally by payout across the opponent's win and the draw.
- **Result:** +1.4% a year against bills' +1.9% a year from 2000 to 2026, Sharpe −0.07, drawdown −21.2%; rejected.

## Thesis

### What failed in the first trial

`football-clinched-champion-fade` backed the opponent of a clinched champion to win across twelve divisions. Over 446 bets from 2000 to 2026, it earned +1.5% per unit staked against −9.0% for price-matched random bets (p = 0.064). Even so, it earned +1.7% a year against bills' +1.9% a year. Its Sharpe ratio was +0.03, its DSR was 0.556, and its drawdown was −33.8%. The harness rejected it.

Two flaws in the bet structure explain why positive ROI produced weak risk-adjusted returns:

- **Draws lost the full stake.** A clinched champion that rotates starters or plays without urgency is still stronger than most opponents. When it coasts, it often draws rather than loses. Backing only the opponent's win forfeits every draw.
- **Extreme longshot exposure.** Because the champion is almost always a heavy favourite, backing the opponent to win takes long odds (from 1.60 to 48.75). The favourite–longshot bias charges the highest margin on long prices (`docs/literature/football-betting-efficiency.md`, `docs/literature/favourite-longshot-bias.md`). Flat 1% stakes on longshots also create high variance and a 33.8% drawdown on only 318 active match dates.

### The claim

When a team clinches its league title before the season ends, bookmakers still price it on its season-long strength. It drops points more often than its pre-match win odds imply. Splitting one unit across the opponent's win and the draw at best pre-match prices earns a positive return per unit staked. It also beats bills on Sharpe ratio.

### The mechanism

A team that has already won its league has no table incentive to risk players or chase three points. It rests key starters before cup finals or European ties, gives minutes to reserves, and plays with less intensity. Its opponent often still plays for survival, promotion, or European places. Bookmakers anchor prices to full-season form, and public bettors keep backing the champion. Those who lose to the rule are bettors who back the champion to win on its season record.

Laying the champion via a synthetic double chance matches that mechanism better than an outright underdog bet. First, it pays on both ways the champion drops points: a draw or a loss. Second, it compresses effective odds out of the steep longshot tail, lowering variance and exposure to the favourite–longshot bias. Third, it keeps every match of the parent rule rather than shrinking an already small sample.

Three risks still cut against the rule:

- The league table is public, so bookmakers can shade the champion's price down once the title ends. In the first trial, closing line value was −2.6%, and only 41.5% of bets beat the closing price.
- Splitting one unit across two outcomes pays bookmaker margin on two legs, even at best individual prices.
- The sample stays small: at most one clinched champion per division per season, and many titles go to the final day.

### The sources

No paper or post tests this rule. The rule is a revision of `football-clinched-champion-fade`, so its spec sets `family: football-clinched-champion-fade` and no `source`.

- `football-clinched-champion-fade`: the first trial in this family, with the twelve divisions and the arithmetic clinch test.
- `football-relegation-desired-result` and `football-home-longshot-lay`: earlier strategies in this registry that split one unit across two outcomes in proportion to inverse odds so both outcomes pay the same.
- `docs/literature/football-betting-efficiency.md` (Angelini and De Angelis, 2019): calibration of European football odds and the favourite–longshot bias in best prices.
- `docs/literature/favourite-longshot-bias.md` (Snowberg and Wolfers, 2010): why longshots carry higher effective losses than shorter prices.

### What the dependency graph says

Nothing. The dependency graph reads daily price and macro series, not football match tables. `docs/tickers/D1.md` reports that `registry/graphs/all.json` has no edge into or out of D1, and no other division has a node. This thesis uses no graph edge.

### The exact rule

- Tickers: the twelve registered divisions E0, E1, E2, E3, D1, D2, I1, I2, SP1, SP2, F2 and P1 from football-data.co.uk, on pre-closing odds. The rule omits G1 because its seasons from 2019/20 end with play-off rounds.
- Table and clinch test: identical to `football-clinched-champion-fade`. Build each division's season table from earlier league matches (3 points for a win, 1 for a draw, no point deductions). A season has `2 × (teams − 1)` rounds. Wait until every team plays at least `teams − 1` matches. Then the points leader clinches when its points exceed every other team's points plus 3 for each remaining match. A tie is not a clinch.
- Bet: in each match of a clinched champion, lay the champion by splitting one unit (`unit_stake: 0.01`, 1% of bankroll) between the opponent's win and the draw. Take the best pre-match price among the individual bookmakers in the file for each of the two outcomes (not `Avg`, `Max`, or the Betfair exchange). Set each leg's stake in proportion to its inverse price (`(1 / odds) / (1 / opponent_odds + 1 / draw_odds)`), so both non-champion outcomes pay the same amount. Do not bet the champion or other matches.
- Forecast for the scoring checks: the mean odds across the same individual bookmakers, scaled to sum to 1.
- Benchmark: cash.
- Parameters: `unit_stake: 0.01`. The rule fits no parameters.

### The result expected, and what would refute it

Expected: a positive return per unit staked above zero and a return above bills over 2000 to 2026. The rule should also post a lower drawdown and higher bankroll Sharpe ratio than `football-clinched-champion-fade` (+0.03 Sharpe, −33.8% drawdown).

Refuted: a return per unit staked at or below zero, or a bankroll Sharpe ratio below bills. The claim also fails if the deflated Sharpe ratio over the family's two trials falls below 0.95.

## The result

Rejected. The harness ran the rule from 2000-08-11 to 2026-05-31 across 6,323 match dates, with 446 clinched-champion matches and 892 bets (two legs per match). The family now counts 2 trials. Rerunning `football-clinched-champion-fade` lowered its DSR from 0.556 to 0.487, and its verdict stays rejected.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | −2.0% | Price-matched random bets: −9.0% (p = 0.081), and the favourite: −5.5% |
| Mean bookmaker margin | 7.5% | Shin margin paid: 42.1% of starting capital across 892 bets |
| Mean closing line value | −3.9% | 32.1% of the 530 bets with closing odds beat the closing line |
| Bankroll return a year | +1.4% | Bills: +1.9% a year (+42.5% vs +61.2% total) |
| Bankroll Sharpe ratio | −0.07 | Volatility 5.1% a year vs parent's 8.8% a year |
| Max drawdown | −21.2% | Parent: −33.8% |
| Deflated Sharpe ratio | 0.298 | Level 0.95, over 2 trials |
| Mean gross exposure | 0.07% | In the market on 318 of 6,323 match dates |

Every refutation condition triggered. The return per unit staked fell to −2.03%, below zero and below the parent's +1.50%. Bankroll returns trailed bills (+1.4% against +1.9% a year). The Sharpe ratio fell to −0.07, and the deflated Sharpe ratio over two trials was 0.298 against 0.95. StepM did not reject zero, and monthly excess Sharpe against bills was −0.0211 (p = 0.6260 over 298 months).

Adding the draw leg cut risk as expected, lowering volatility from 8.8% to 5.1% and drawdown from −33.8% to −21.2%. Yet it hurt pricing and returns. Mean closing line value fell from −2.65% in the parent (41.5% beating close) to −3.92% (32.1% beating close). Adding the draw exposed the bankroll to worse closing prices and dragged ROI from +1.5% to −2.0%. Together, the two trials show that bookmakers price a clinched champion's reduced incentive accurately enough to leave no edge after margin.

The rule passed the position check (892 bets) and the look-ahead oracle check. It failed the shared-pool screen (in-market return −0.029%, in-market PSR 0.367 vs 0.95, null p = 0.081). Its mean-odds forecast scored worse than closing odds on log score (1.0118 vs 1.0081) and Brier score (0.6060 vs 0.6036), matching the parent. Because the spec sets no `source`, the harness ran no after-the-source split.

## What the unit had to do without

- No points deductions. The table uses match results only, so a season with a deduction can shift the clinch date.
- No team sheets. The rule cannot tell whether the champion actually rested starters or fielded its full squad.
- No tie-breaks. A leader level on points with another team's maximum never triggers a bet.
- No G1. The Greek league's post-2019/20 play-off rounds break the `2 × (teams − 1)` round count.
- Pre-closing odds only. Closing odds moved against both legs, and the harness bets pre-closing prices.

## Datasets that would help

The spec records two wanted datasets: official points deductions for each league (`football-points-deductions`) and official starting line-ups (`football-team-sheets`). Line-ups would test whether rested squads drive any edge that the full sample hides.

## Literature

The thesis cites `docs/literature/football-betting-efficiency.md` and `docs/literature/favourite-longshot-bias.md`, both already reviewed in `docs/literature/`. The thesis cites no new source, so this run opens no literature issue.
