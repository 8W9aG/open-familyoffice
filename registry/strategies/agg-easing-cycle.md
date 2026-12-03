# Aggregate bonds in a falling-rate cycle

Draw `draw-1203170900`: an explore draw for a quarterly strategy in the bonds market. This thesis was committed before any test.

## The claim

US investment-grade bonds earn more than bills in an easing cycle, and about the same as bills in a tightening cycle. At the start of each quarter, hold `AGG` (iShares Core U.S. Aggregate Bond ETF) with its coupons reinvested while the three-month Treasury bill yield (`fred/DTB3`) is lower than it was six months before. Hold bills in other quarters. This should give a higher Sharpe ratio and a smaller drawdown than holding `AGG` all the time.

## The mechanism

- The Fed changes its policy rate in small steps over many meetings, so a cycle that has started usually continues. Bill yields go down before and during a cycle of cuts.
- Bond prices go up when yields go down. In an easing cycle, the market's expectation of future short rates goes down. So the intermediate yields that `AGG` holds go down, and `AGG` earns its coupon and a price gain.
- In a tightening cycle, yields go up and the price loss of `AGG` takes away much of its coupon. In 2022 `AGG` lost about 13%, while bills earned a positive return.
- Who loses: holders who must keep bonds whatever the cycle, such as index funds, and investors who buy duration while the Fed is still increasing rates.
- The rule uses no forecast. It only follows a cycle that has started. So it can lose at a turn: it is in bonds when yields start to go up after the last cut, and it is in bills when yields start to go down after the last increase.

## The sources

- Jensen, G. R., Mercer, J. M. and Johnson, R. R. (1996). Business conditions, monetary policy, and expected security returns. *Journal of Financial Economics* 40(2), 213–237 (RePEc lists it for 1996). It classifies each month as expansive or restrictive from the direction of the Fed's last discount-rate change, and reports that the business-condition variables predict stock and bond returns differently in the two environments. The publisher's page refused automated reading, so only the bibliographic record was read here, not the paper. Its sample end could not be read, so it is not given. The published date is given as the year 1996, the only date the record states.
- The Fed's discount rate isn't a registered series. The three-month bill yield (`DTB3`) is registered, and it follows the policy rate closely. So a fall in `DTB3` over six months stands in for the paper's "last change was a cut".

## The exact rule

- Ticker: `AGG`, from Yahoo Finance, priced with `dividends: reinvested`.
- Dataset: `fred` / `DTB3`, read as known at each bar.
- Horizon: `quarterly`.
- Parameters: `window: 126` (about six months of daily `DTB3` values), `zero: 0`.
- Condition: `difference(series(fred.DTB3), lag(series(fred.DTB3), window)) < $zero`.
- Sizing: `weights: equal`, `side: long`. All in `AGG` when the condition holds, else bills.
- Benchmark: the default, `AGG` bought and held.

## The result expected, and what refutes it

Expected: a higher net Sharpe ratio than `AGG` bought and held, and a much smaller maximum drawdown, because the rule holds bills in 2022. The return a year may be lower than `AGG`'s, because the rule misses the carry of the quarters when bill yields go up slowly. `AGG` starts in 2003, so the sample has only about 90 quarters and about four rate cycles. The deflated Sharpe ratio may fail only because of that.

Refuted if the net Sharpe ratio is not above `AGG`'s, or if `AGG`'s mean quarterly return in the quarters that the rule holds it is not above its mean in the other quarters.
