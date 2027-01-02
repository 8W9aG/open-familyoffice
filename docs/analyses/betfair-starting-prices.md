# Bets on horse races at Betfair's starting price (2026-12-30)

The pool's best members rest on a fair value that is known from another price. Bets are also the members that use the least capital. The registry has no rule on horse racing.

**The data:** Betfair publishes a free file for each day, country and market (win or place), from about 2010 to now. Each row is one horse: its starting price (BSP), its mean price before the race, its mean price in the morning, its highest and lowest price before the race, the money traded, and whether it won or was placed. Betfair's terms weren't read here. The files are only used on this machine, as those of football-data are.

**Why a bet at the BSP is honest:** the exchange fills each bet of this type at one price when the race starts. The bettor can set a lowest price to back at, or a highest price to lay at, and the bet is void outside it. So a rule can depend on the BSP through that limit, although nobody knows the BSP before the race.

**Who pays:** a bettor who bets for fun, or a bookmaker who sheds a risk at the start whatever the price.

## HR1, fixed before the test

The author looked at the columns and three rows of two files, and no return was computed before this section was committed.

- **Races:** the UK's, on every third day from 2010, win and place markets, joined by the horse and the start time. A race needs 5 or more horses with a price in both markets. Files that don't exist are left out.
- **Fair chance to win:** one over the mean price before the race, made to add up to 1.
- **Fair chance to be placed:** from the chances to win, by Harville's formula with the exponents of Lo and Bacon-Shone, 0.76 for the second place and 0.62 for the third and later ones. The number of places is the number that the market paid, which is known before a race.
- **P1, back for a place:** at the BSP, with a lowest price of 1.10 over the fair chance.
- **P2, lay for a place:** at the BSP, with a highest price of 0.90 over the fair chance.
- **W1, back horses that drift:** in the win market at the BSP, with a lowest price of 1.25 times the morning's mean price. The morning needs GBP 50 or more of trade on the horse.
- **W2, lay horses that shorten:** in the win market at the BSP, with a highest price of 0.80 times the morning's mean price, and the same trade.
- **All four:** only where the BSP is between 1.2 and 30, and the money traded on the horse before the race is GBP 200 or more.
- **Size:** each bet risks 0.1% of the capital. The stake of a back is the risk. The liability of a lay is the risk.
- **Costs:** 5% of the net gain on each market, which is Betfair's usual rate in the UK. No price impact, so a stake must be small.
- **Discovery, 2010 to 2017:** a rule goes on with a t-statistic of 3 or more after costs. The margins of 10%, 25% and 20% are not changed.
- **Confirmation, from 2018, one time:** a monthly Sharpe ratio of +0.8 or more, a t-statistic of 2 or more, and a gain from 2023. The bar is higher than for other tests, because the sample is a third of the days.
- **Reported, but never a pass:** how often a horse wins at each level of the BSP.
- **Then:** if a rule passes, the other days and the other countries are pulled, and the rule must hold there unchanged. Then it joins the pool.

## Result of HR1: nothing goes on

The discovery read 21,736 races on 974 days from 2010 to 2017.

| Rule | Bets | Gain per unit of risk, before commission | After | t after costs |
| --- | --- | --- | --- | --- |
| P1, back for a place | 39,560 | +1.0% | -1.9% | -1.4 |
| **P2, lay for a place** | 22,362 | +2.1% | +0.8% | **1.5** |
| W1, back horses that drift | 40,139 | +4.4% | +0.2% | 0.1 |
| W2, lay horses that shorten | 30,104 | +0.6% | -0.1% | -0.4 |

- **No rule reached a t-statistic of 3,** so the confirmation wasn't run. The results from 2018 weren't read. The download stopped in 2018.
- **The commission takes most of each gain.** At 5% of the net gain on a market, a rule needs an edge of about 3% on bets of this kind.
- **The best rule was fading.** P2 has a ratio below 0 over its last four years.
- **The starting price is close to fair.** From 1.5 to 60, a horse wins about as often as its price says, in the win market and in the place market. Above 60 a back loses more, but a lay there risks much to gain little.
