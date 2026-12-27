# Bitcoin futures, commodities in inflation and Polymarket's daily Bitcoin market, in equal thirds

Draw `draw-1219053507`: an explore draw for a weekly portfolio in the crypto market. This thesis was written before any test.

The draw suggested `bito-vol-managed-monthly`, `commodities-in-inflation-accelerating` and `polymarket-btc-daily-quiet-jump-fade`, with `equal` weighting. The portfolio takes all three suggestions and the weighting as drawn. Two of the members are in the crypto market: BITO holds Bitcoin futures, and the Polymarket contracts pay on Bitcoin's price. No portfolio holds any of the three. The mixed-portfolio harness runs price and contract sleeves as sleeves of one bankroll (#1709), so no member had to be dropped.

**The horizon is not the draw's.** The draw's horizon is weekly, but a portfolio acts at the finest horizon of its members (`portfolios.py`), and `polymarket-btc-daily-quiet-jump-fade` is hourly. No member acts weekly. To keep the draw's weekly horizon, I would have to drop the drawn hourly member, which is choosing the members by hand. So the book runs hourly, and its id says so. The draw still counts as `draw-1219053507`.

## In brief

- **Claim:** BITO under a volatility target, commodities while inflation speeds up and a Polymarket Bitcoin jump fade, in equal thirds, beat the best of the three alone.
- **Rule:** Hold the three drawn strategies as sleeves of one bankroll, a third each, set again at each bar.
- **Result:** Sharpe −0.00 and +1.6% a year, against bills' +1.8% a year, from 2005 to 2026, with a drawdown of 32%; rejected.

## The members

- `bito-vol-managed-monthly` (monthly): BITO at min(1.0, 0.30 / its 21-day annualized volatility), set at the start of each month, with the rest in bills. Its record is rejected (Sharpe −0.04 against BITO's −0.04 from 2021 to 2026, drawdown 58%).
- `commodities-in-inflation-accelerating` (quarterly): DBA, DBB, DBE, GLD and SLV, a fifth each, while US CPI rose more than 3% in 12 months and its 3-month rise is more than a quarter of that, else bills. Its record is rejected (Sharpe −0.05 from 2005 to 2026, drawdown 53%).
- `polymarket-btc-daily-quiet-jump-fade` (hourly): in Polymarket's daily "Bitcoin up or down" markets, when Bitcoin barely moved over 3 hours, buy the side whose price fell 10c or more in the last hour, at 15c to 85c, with 5% of the bankroll, held to resolution. Its record is rejected (Sharpe +0.55 and +18.1% a year against bills' +4.0% from 2025 to 2026, drawdown 30.6%).

I read these three summaries before writing the thesis, so the book is not a blind test of its members. All three are rejected alone.

## The claim

Equal thirds of the three sleeves, set again at each bar, give a book whose Sharpe ratio over cash is higher than the best member's sleeve on the same calendar.

## The mechanism

- **Three unlike sources of return.** The BITO sleeve holds Bitcoin's futures premium, scaled down when Bitcoin is volatile. The commodities sleeve holds real assets only while inflation speeds up, and it is in bills most of the time. The Polymarket sleeve earns from takers who push a daily market's price with no move in Bitcoin itself, which is a bet on order flow, not on Bitcoin's direction. So the correlation of the Polymarket sleeve with the BITO sleeve should be near 0, though both read Bitcoin. The commodities sleeve's correlation with the others should be near 0 too.
- **1/N estimates nothing.** DeMiguel, Garlappi and Uppal (2009) find that estimated weights rarely beat 1/N out of sample. With three sleeves of near-zero correlation, 1/N cuts the book's variance to about a third of a sleeve's, if their variances are alike.
- **But the variances are not alike, and the means are poor.** Two of the three members have a Sharpe ratio below 0. 1/N gives each of them a full third. A book of one good sleeve and two sleeves with a Sharpe ratio near 0 has a Sharpe ratio near the good sleeve's divided by √3, when the sleeves are uncorrelated and of equal variance.

Who loses: Polymarket takers who chase a jump with no news, and holders who buy commodities after inflation has peaked. The portfolio adds no edge of its own. It can only spread risk.

## The sources

- DeMiguel, V., Garlappi, L. and Uppal, R. (2009), reviewed in `docs/literature/optimal-versus-naive-diversification.md`: the 1/N weighting.
- The members' sources, as each member's spec gives them: Moreira and Muir (2017) for the BITO sleeve, and Gorton and Rouwenhorst (2006) for the commodities sleeve. The Polymarket sleeve has no source.

No source tests this combination, so it gives no sample end for it. The spec has no `source`, and there is no `after the source` split. Each member's own after-source check is in its record.

## What the dependency graph says

No ticker report exists for BITO, BTC-USD or `POLYMARKET-BTC-DAILY` in `docs/tickers/`. Section 4 of `docs/tickers/GLD.md` says that the latest build has no usable edge into `GLD`. The 2020 build's suggested edges (`registry/graphs/suggested-edges.json`, `all-2020-01-01`) put edges onto three of the commodities sleeve's funds: euro-area CPI onto `GLD` (lag 1 month, negative) and `DBE` (lag 5 months, negative), the Danish interbank rate and `EZA` onto `DBB`, and `NQ=F`, `EEM` and `QQQ` onto `SLV` (lag 1 day, positive). None reaches BITO or the Polymarket series, and none has US CPI as its source. The rule uses no edge. The negative euro-area CPI edges onto GLD and DBE do not agree with the commodities member's idea that rising inflation helps commodities, but the book only holds that member as it is.

## The exact rule

- Holdings: the three members above, each run by its own spec.
- Weighting: `equal`, a third each at every bar. A sleeve in bills keeps its third in bills. Before a sleeve's first bar (BITO lists in October 2021, and the Polymarket series starts in 2025), its third earns the bill rate, as the mixed-portfolio harness does.
- Horizon: hourly, the finest of the members'.
- The calendar is every time at which a member has a return.
- The harness's defaults for the venue, the tax regime and the bill rate (FRED `DTB3`). The benchmark is cash.

## The result expected, and what refutes it

Expected: the Polymarket sleeve is the only one with a Sharpe ratio above 0, and it has returns only from 2025. Over the whole calendar, from 2005, the book is mostly the commodities sleeve's third and bills, so its Sharpe ratio over cash will be near 0. I expect the book to be rejected, with a Sharpe ratio over cash below the Polymarket sleeve's.

Refuted if the book's Sharpe ratio over cash is not above the best member's sleeve on the same calendar, or if the deflated Sharpe ratio is below 0.95.

## The result

The test: `scripts/backtest_portfolios.py --betting crypto-hourly-bito-inflation-jump-fade-equal`, one run, through the mixed-portfolio harness (`mixed_portfolios.evaluate_mixed`). The store was a scratch folder with the members' own stored series (Yahoo's BITO, DBA, DBB, DBE, GLD and SLV, Coinbase's daily and hourly BTC-USD, FRED's `CPIAUCSL` and `DTB3`) and a clone of the Polymarket contracts staged from the Modal Volume. The run has 6,154 periods from 2005-01-04 to 2026-12-17: the union of the members' times, about 280 a year, with more periods from March 2025, when the Polymarket sleeve starts. It placed 401 bets and 227 trades. The Polymarket member's own record filled 402 of its 863 orders, so the sleeve here is the member's run. The benchmark is cash.

**Verdict label: rejected.** The thesis did not hold, by both of its tests.

| | Book (net) | `bito-vol-managed-monthly` | `commodities-in-inflation-accelerating` | `polymarket-btc-daily-quiet-jump-fade` | Bills (`DTB3`) |
| --- | --- | --- | --- | --- | --- |
| A year, 2005 to 2026 | +1.6% | +0.1% | +0.9% | +2.9% | +1.8% |
| Volatility | 7.4% | 16.9% | 9.4% | 10.0% | |
| Sharpe ratio over cash | −0.00 | −0.02 | −0.05 | +0.15 | |
| Max drawdown | −31.6% | −59.9% | −52.9% | −30.6% | 0% |
| A year, from 2025-03-16 | +1.0% | −31.0% | +20.0% | +17.9% | |
| Sharpe ratio over cash, from 2025-03-16 | −0.09 | −1.07 | +1.07 | +0.53 | |

The members' columns are their sleeves on the book's calendar, from the record's `members` series. Each earns the bill rate before its first bar. The Sharpe ratios are a period's mean excess over its standard deviation, times the square root of the periods a year. The record gives a Sharpe ratio over cash a period of −0.00002 for the book and +0.0089 for the Polymarket sleeve.

- **Against the best member.** The book's Sharpe ratio over cash, −0.00, is below the Polymarket sleeve's, +0.15, over the whole calendar. From 2025-03-16, when all three sleeves trade, the book's is −0.09, below both the commodities sleeve's +1.07 and the Polymarket sleeve's +0.53. This is the first refutation that the thesis named.
- **The deflated Sharpe ratio** is 0.499 against the level 0.95, over 1 trial. This is the second refutation. StepM does not reject zero alpha, and the book's excess over cash after costs and tax is below 0.
- **The sleeves are not correlated.** The correlations of the sleeves' excess returns are 0.059 (BITO with commodities) and 0.000 for the Polymarket sleeve with each of the others. So the diversification that the mechanism named is there, as in the registry's other mixed books.
- **The BITO sleeve took the risk.** It gave 60% of the book's risk in the record's contributions, but its Sharpe ratio is below 0. From March 2025 it lost 31% a year, as Bitcoin fell, and in that span it took away what the other two sleeves earned. Equal weights read neither variance nor mean, so the most volatile sleeve, and the worst one, had the largest share of the risk. This is the failure that the thesis expected: a book of one sleeve with a Sharpe ratio above 0 and two below it, in equal thirds.
- **The horizon did not matter much.** The book acts at the Polymarket sleeve's hours, but the other two sleeves act monthly and quarterly, so the book made only 227 trades in 22 years.

## What the unit had to do without

- **A short overlap.** The three sleeves trade together for only 21 months, from March 2025, when the Polymarket series starts. Before October 2021 the book is the commodities sleeve and bills, and its mean gross exposure is 9.2%.
- **The Polymarket sleeve's fills.** It fills as a taker at later trades on its side, from the member's own replay. Its record says that a historical order book would fill more orders.
- **The draw's horizon.** The draw asked for a weekly book, but no member acts weekly, and the hourly member sets the book's horizon.

No dataset would change the verdict of this combination, so the spec lists none under `wanted`. The members' own `wanted` entries stand.

## Literature

The thesis cites DeMiguel, Garlappi and Uppal (2009), which `docs/literature/optimal-versus-naive-diversification.md` covers, and the members' sources, which their own write-ups cover. No literature issue was opened.

**Note, 2026-12-23 (#3970): the check "excess after costs and tax" is now after tax.** Before, the harness took no tax off a pool of mixed kinds of strategy, although the check's name said so. The monthly gap over bills is −0.0391, so the check still fails. The run is also the first with price impact (#3492). The verdict is still "rejected". The returns in the record and in the text above stay before tax.

## Rerun with a registered spread (2026-12-27, #4485)

This portfolio holds, through its members, `DBA`, `DBB` and `DBE`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 they now pay 4 bp (`DBA`), 5 bp (`DBB`), 24 bp (`DBE`). Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-19, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +1.55% | +1.56% |
| Sharpe ratio, net | -0.003 | -0.000 |
| Maximum drawdown | -31.7% | -31.7% |
| Deflated Sharpe ratio | 0.495 | 0.499 |

The verdict does not change.
