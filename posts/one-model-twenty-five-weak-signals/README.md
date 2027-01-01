# One Model, Twenty-Five Weak Signals, and the One-Dollar Fee That Stops It

Published 2027-01-01.

We put 25 weak signals on US shares into one model, and let it trade only when its forecast was above its costs. Most of the signals had failed alone. Together they give a Sharpe ratio of 0.75 since 2018, after costs. That is our best result on shares in this search. It still misses the bar that we fixed before the test. It also needs about USD 100,000 for itself. In a portfolio of USD 100,000, its share is about USD 10,000, and a fee of USD 1 a trade takes the whole gain.

All ratios here are monthly returns after costs. They come from a research test. The project's own backtest system has not run this model, so it has no verdict and no page in the registry.

## 1. Why one model

[A book on Renaissance Technologies](../../docs/literature/man-who-solved-the-market.md) says that its Medallion fund put all its signals into one model. Our search tested signals one at a time, and costs ended most of them.

Statistical arbitrage shows the problem. We tested [the rule of Avellaneda and Lee](../../docs/literature/avellaneda-lee-stat-arb.md) with the numbers of their paper, on the US shares that cost least to trade. Before costs, its ratio is 0.83 over 19 years, and it holds in every period. But each dollar traded earns 0.02% and costs 0.09%. After costs, its ratio is -2.77.

A signal that small can't pay for a trade. It can still help to choose between trades that other signals want.

## 2. The rule

We wrote the rule down before we saw any result.

- **Shares:** US shares at USD 3 or more, with a median traded value of USD 1 million a day or more. The model uses the third of them that costs least to trade, about 860 shares. It makes the list again each month.
- **Returns:** each share's return less the part that the market and small companies explain.
- **Signals:** the 25 in the table below. Each is a rank among the shares on that day. A missing value counts as the middle.
- **Target:** the return over the next 10 sessions, against the average share, divided by the share's own volatility.
- **Model:** one ridge regression for all shares, with a penalty of 1% of the number of rows. It is fitted again each January, only on results that were known by then. The first trades are in 2012.
- **Open:** when the forecast is above the cost to buy and sell that share.
- **Close:** when the forecast changes sign, or the share leaves the list.
- **Limits:** at most 50 shares bought and 50 sold short. A trade is made at the close one day after its signal.
- **Costs:** an estimated spread, a fee of USD 1 a trade, and 0.5% a year to borrow shares.

| Group | Signals |
| --- | --- |
| Own price | returns over 1, 5 and 21 sessions, and over the year before the last month |
| | the same 10 sessions one year before, RSI over 2 and 14 sessions, and distance from the 52-week high |
| Time of day | returns overnight, and returns inside the day, over 21 sessions |
| Risk | volatility over 60 sessions, and the best day of the last 21 |
| Volume | the last 5 sessions against the last 60, and the same with the sign of the return |
| Other shares | the score of Avellaneda and Lee, the return against 20 similar shares, and the return of those shares |
| Reports | the reaction to the last report, the days before the next one, and the return in a week with a filing |
| Insiders | purchases by officers and directors in the last 63 sessions |
| Accounts | gross profit, accruals, growth of assets, and growth of the share count |

The first version gave each share 2% of the capital. It took the largest forecasts, and those belong to the wildest shares. So we made a second version with two changes:

- **Even risk:** a calm share gets up to 3% of the capital, and a wild one as little as 1%.
- **No bet on volatility:** the forecast loses the part that a share's volatility and its link to the market explain. The model then ranks trades by their gain over cost for each unit of volatility.

## 3. The results

| After costs | 2012 to 2026 | To 2017 | Since 2018 | Since 2023 | Volatility |
| --- | ---: | ---: | ---: | ---: | ---: |
| First version | 0.42 | 0.77 | 0.32 | 0.07 | 17.5% |
| Second version | 0.69 | 0.58 | 0.75 | 0.63 | 7.2% |

The second version earns 5.0% a year on top of its hedge, and its largest fall is 10.2%. Costs no longer decide. Each dollar traded earns 0.48% and costs 0.13%.

**It is a fail by our own rule.** A second try on the same years needs more proof, so we asked for a t-statistic of 3. It has 2.7.

Before each real run, the model ran on random returns. It found nothing there.

## 4. We tried to break it

We listed these tests before we ran them. None of them changes the rule.

| Change | Since 2018 |
| --- | ---: |
| None | 0.75 |
| Twice the spread | 0.72 |
| Twice the spread and the fee | 0.63 |
| Each trade one session later | 0.69 |
| Each trade three sessions later | 0.66 |
| 3% a year to borrow shares | 0.52 |
| One random half of the shares | 0.43 |
| The other half | 0.84 |
| Without its 3 best months | 0.55 |
| Without its 6 best months | 0.36 |
| Without the own-price signals | 0.14 |
| Without the accounts | 0.28 |

Two groups do nearly all the work: a share's own price, and the company's accounts. The other six groups add nothing that we can see, and that includes statistical arbitrage. The model also holds a share for 24 sessions in the middle case. So it is less like Medallion than we hoped. It is closer to known slow effects, joined with care for risk and cost.

## 5. The one-dollar fee

The model opens a position of about USD 2,000 when it has USD 100,000. A fee of USD 1 is then 0.05% of the trade. With USD 10,000, the position is about USD 200, and the same fee is 0.5%. That is as much as the trade earns.

[Our best portfolio](../../registry/portfolios/fifteen-sources-new-listings.md) would give the model about 11% of its money. We added the two records to see what happens.

| The whole account | The model's share | Portfolio alone | With the model |
| --- | ---: | ---: | ---: |
| USD 1,000,000 | USD 104,000 | 1.83 | 2.05 |
| USD 500,000 | USD 52,000 | 1.83 | 2.02 |
| USD 250,000 | USD 26,000 | 1.83 | 1.97 |
| USD 100,000 | USD 10,400 | 1.83 | 1.82 |

The project judges itself on USD 100,000, so this model doesn't help it. The ratio of 2.05 is an estimate for a larger account. It is not a result of the backtest system.

The 1.83 is also too high for a small account. Our backtest system runs each strategy of a portfolio on USD 100,000 of its own, and then scales it down. So the other fifteen don't pay the fees of their small trades either. A [second fault](https://github.com/8W9aG/open-familyoffice/issues/5170) lets a short position keep 15% of each US dividend that it owes. We don't know yet how far the two together lower the ratio.

## 6. What this can't show

- **We had seen these years.** We knew how most of the signals did before we joined them, and the second version came after the first. The true ratio is probably lower.
- **The range is wide.** When we draw blocks of months again at random, 95% of the ratios fall between 0.26 and 1.20.
- **Spreads and borrow fees are estimates.** We have no record of what each share cost to borrow.
- **Small accounts can't sell part of a share short.** We didn't model that, and it makes the last row of the table worse.

The next ideas must work with few trades, and each trade must be large enough to carry its fee.
