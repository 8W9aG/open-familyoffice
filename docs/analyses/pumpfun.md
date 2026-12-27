# Every pump.fun launch of 24 days, bought at its launch and at its graduation (#1713)

pump.fun is a launchpad on Solana where anyone can make a token in a minute. This study takes every token that was launched from 2026-08-09 to 2026-09-01 (UTC), dead ones included. It asks how many of them get anywhere, what a buyer of all of them has after fees and slippage, and who earns the money.

## Decisions

**A buyer of every launch loses, and a buyer of every graduation loses almost everything.** Each row spends 0.5 SOL on each token, 30 seconds after its launch or its graduation, and sells after a fixed time. The numbers are multiples of the cost, in SOL, after every fee.

| What is bought | Held for | Tokens | Mean | Median | Mean without the best 0.1% | Made money |
| --- | --- | --- | --- | --- | --- | --- |
| Each launch | 1 day | 915,517 | 0.87 | 0.96 | 0.82 | 0.76% |
| Each launch | 7 days | 915,517 | 0.83 | 0.96 | 0.82 | 0.35% |
| Each launch | 30 days | 915,517 | 0.82 | 0.96 | 0.82 | 0.22% |
| Each graduation | 1 day | 25,328 | 0.21 | 0.02 | 0.16 | 4.7% |
| Each graduation | 7 days | 25,328 | 0.11 | 0.01 | 0.07 | 0.79% |
| Each graduation | 30 days | 25,328 | 0.08 | 0.01 | 0.05 | 0.30% |

- **The harness rejects all six replays.** Each one has a negative excess return over bills after tax.
- **The market is data, not a strategy.** No strategy can hold a memecoin (`tradable: false`). pump.fun isn't regulated, and it has been closed to UK users since December 2024.
- **2.8% of the launches graduate, and a graduation isn't a success.** The median purchase at a graduation lost 98% of its cost in a day.

## The method

`scripts/pumpfun_pull.py` pulls the trades, `scripts/pumpfun_tokens.py` reduces them to one row for each token, and `scripts/pumpfun_study.py` writes the results. `open_familyoffice/memecoins/curve.py` works out each purchase and sale, and `open_familyoffice/memecoins/replay.py` replays each rule day by day.

- **The curve.** A new token trades against a bonding curve whose first virtual reserve is 30 SOL. The price rises as people buy. After about 85 SOL of purchases the curve has sold its tokens, and the token graduates to a pool on PumpSwap.
- **Buy.** The purchase uses the reserves 30 seconds after the launch or the graduation. It pays its own price impact, a fee of 1.25% and 0.001 SOL to be included. The curve refused 196 purchases because it had too few tokens left.
- **Sell.** The sale is 1, 7 or 30 days later, at the reserves of that time. It pays its price impact and the same costs. A sale on a curve can take out only the SOL that is really there. A token that nobody else trades gives back 0.97 of its cost, which is why the median launch seems to lose little.
- **The fee.** 1.25% is the highest one that pump.fun charges. The pools of more valuable tokens charge less, so the study is a little too strict there. A check of the first sales in the pools gave exactly this fee.
- **Replay.** Each day's tokens get equal stakes. The stake is set in advance for 50,000 launches or 2,000 graduations a day. Idle cash earns the bill rate.
- **Not in SOL.** 23,892 launches (2.5%) trade against another coin. They count as launches and graduations, but the study doesn't buy them, because the archive has no reserves for them.

## Is every launch there?

**The archive is one person's recording, so the study checks it against the chain.** Solana's public RPC lists every transaction that names pump.fun's launch authority.

- **It missed about 1.5% of the launches.** The list has 958,534 transactions in the span, and 18,937 of them aren't in the archive. A random 1,500 of those were read in full. 1,140 are launches, and 360 are pools that people made by hand on PumpSwap. So the archive missed about 14,400 launches, and most of them fall in its outages.
- **The missed launches look like the others.** 33 of the 1,140 sold their whole curve (2.9%), by the curves' accounts on the chain. The returns don't buy a missed launch, because the archive missed its first trades too.
- **The graduations are right.** 6,000 random launches of the archive were compared with their curves' accounts on 2026-12-28. The archive has 171 graduations among them, and the chain has all 171. The chain has 2 more, which can also come from after the archive's end.

## What becomes of a launch

| Tokens | Launches | Graduated | Share | Graduated within a minute |
| --- | --- | --- | --- | --- |
| All | 939,612 | 26,767 | 2.8% | 11,503 |
| Ordinary, paired with SOL | 758,630 | 18,264 | 2.4% | 11,160 |
| Mayhem Mode, paired with SOL | 157,090 | 7,359 | 4.7% | 92 |
| Not paired with SOL | 23,892 | 1,144 | 4.8% | 251 |

- **Most graduations of ordinary tokens happen at once.** 61% of them come within a minute of the launch. One buyer, or a few that act together, take the whole curve.
- **Mayhem Mode counts apart.** A creator can let pump.fun's own agent trade the token for 24 hours. The agent pays no fee and moves the virtual reserve. Nearly all of these tokens graduate with less than 80 SOL in their pool, where an ordinary token has 85.
- **Most tokens are dead within the hour.** 75% of the tokens paired with SOL had no trade after their first hour, and 86% had none after their first day. The study follows each one for at least 30 days.
- **Few rise.** The highest price of the median token is 1.2 times its first one. 3.1% reach ten times.
- **Creators sell.** 87% of the creators who bought their own token sold more than half of it within a day.

Mancino (2025, <https://arxiv.org/abs/2512.11850>) studies the fourth quarter of 2024. Fewer than 2% of its tokens moved to a large exchange. I read only the abstract. Mayhem Mode and the tokens that aren't paired with SOL are part of the difference.

## Who earns the money

The table has the 262,885 launches of the first week that trade against SOL. It counts every wallet that traded them in the 7 days after the launch. A gain is the SOL that a wallet took out, less what it paid in, after the fees. A token still held counts for nothing.

| Wallet | Positions | Paid in, SOL | Gain, SOL | Median gain, SOL | Made money |
| --- | --- | --- | --- | --- | --- |
| The token's creator | 221,094 | 596,820 | 368,340 | 0.000 | 44% |
| Bought in the launch's slot | 360,064 | 2,155,900 | -910,950 | -0.009 | 40% |
| Sold, but never bought | 737,072 | 0 | 982,060 | 0.049 | 100% |
| Bought in the first 30 seconds | 2,492,859 | 2,626,600 | -216,280 | -0.011 | 33% |
| Bought later | 8,372,272 | 11,400,000 | -570,120 | -0.004 | 31% |
| pump.fun's agent | 44,217 | 216,280 | -521 | 0.114 | 63% |

- **Everyone who bought after the launch's slot lost 786,000 SOL together.** That is 5.6% of what they paid in, in a week of launches.
- **Read the first three rows together.** A wallet that sold without a purchase got its tokens from another wallet. Someone can buy in the launch's slot and send the tokens to other wallets. That shows as a loss in one row and a gain in the next. The three rows together gained 439,000 SOL.
- **The rest went to fees, or is still there.** The curves charged 91,500 SOL for pump.fun and 11,700 SOL for the creators. 127,300 SOL was still in the curves and the pools after the 7 days. The balance, about 117,000 SOL, is what the pools charged. It is a subtraction and not a count.
- **Little of the volume is one wallet that trades with itself.** That means a wallet that bought and sold the same token in one slot. It is 1.0% of the volume on the curves and 0.8% of the volume in the pools. This finds only the simplest wash trade. Wallets of one owner that trade with each other look like two people here.

## The replays

| Rule | Return over the 56 days | Sharpe ratio | Verdict |
| --- | --- | --- | --- |
| Each launch, 1 day | -81.9% | -0.62 | rejected |
| Each launch, 7 days | -35.9% | -0.72 | rejected |
| Each launch, 30 days | -9.8% | -0.72 | rejected |
| Each graduation, 1 day | -100.0% | -0.85 | rejected |
| Each graduation, 7 days | -81.8% | -0.84 | rejected |
| Each graduation, 30 days | -32.5% | -0.85 | rejected |

The Sharpe ratio is for one day, not a year. A longer hold loses less in total only because it trades less often. Six rules is the number of trials, and the deflated Sharpe ratio counts them all.

## What to read with care

- **It is 24 days of one summer.** The share that graduates changes with the market and with pump.fun's rules. #4559 asks for it by month since 2024.
- **The returns are in SOL.** SOL's own move against the dollar comes on top.
- **The purchases don't change what others do.** 0.5 SOL is a large order on a new curve, and other buyers would have paid more after it. The replay leaves this out.
- **A purchase after 30 seconds always goes through here.** On the chain, many transactions fail when a token is popular. So the winners are easier to buy here than in reality.
- **The mean depends on a few tokens.** The best purchase of a launch gave 3,237 times its cost. Without the best 0.1% the mean of the first row falls from 0.87 to 0.82.
- **The groups of wallets aren't people.** The archive has no transfers, so it can't say which wallets have one owner. #4560 asks for that.
- **Creators also earn a fee in the pools.** The archive doesn't have it, so the creators' gain is too low.

**Source.** Data provided by Slink21, *Pumpfun Solana Dataset* (2026), <https://huggingface.co/datasets/Slinky21/Pumpfun_v2_dataset>, licensed under CC BY 4.0. The changes: duplicates removed, columns left out, and the trades reduced to one row for each token and to totals.

Each number is in [pumpfun.jsonl](pumpfun.jsonl).
