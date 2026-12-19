# Bitcoin futures, commodities in inflation and Polymarket's daily Bitcoin market, in equal thirds

Draw `draw-1219053507`: an explore draw for a weekly portfolio in the crypto market. This thesis was written before any test.

The draw suggested `bito-vol-managed-monthly`, `commodities-in-inflation-accelerating` and `polymarket-btc-daily-quiet-jump-fade`, with `equal` weighting. The portfolio takes all three suggestions and the weighting as drawn. Two of the members are in the crypto market: BITO holds Bitcoin futures, and the Polymarket contracts pay on Bitcoin's price. No portfolio holds any of the three. The mixed-portfolio harness runs price and contract sleeves as sleeves of one bankroll (#1709), so no member had to be dropped.

**The horizon is not the draw's.** The draw's horizon is weekly, but a portfolio acts at the finest horizon of its members (`portfolios.py`), and `polymarket-btc-daily-quiet-jump-fade` is hourly. No member acts weekly. To keep the draw's weekly horizon, I would have to drop the drawn hourly member, which is choosing the members by hand. So the book runs hourly, and its id says so. The draw still counts as `draw-1219053507`.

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
