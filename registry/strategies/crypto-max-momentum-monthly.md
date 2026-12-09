# The four coins with the biggest one-day jump last month, monthly

## The claim

Among the coins that Coinbase listed by 2019, the coins with the largest single-day rise over the last month earn more over the next month than the average coin. In stocks the sign is the other way (Bali, Cakici and Whitelaw, 2011): the "MAX effect" says that lottery-like stocks are overpriced and then lag. In crypto, several papers report that the sign turns: high-MAX coins go on to rise ("MAX momentum").

## The mechanism

A coin's biggest day is usually news: a listing, a partnership, a protocol upgrade or a burst of attention. Crypto has no analysts, no earnings dates and slow, retail-led diffusion of news, so the price takes weeks to absorb a shock, as Liu, Tsyvinski and Wu's one-to-four-week momentum in coins also says (`docs/literature/crypto-risk-factors.md`). Holders who buy after the jump, from attention, keep pushing the price up for a while. Those who lose are the sellers who take profit at once, and the holders of the coins left behind. The rule doesn't short, so it doesn't need the overpricing that the stock result relies on to reverse.

The opposite view comes from the stock result and from this registry. `crypto-low-volatility-monthly` holds the calmest four of the same 14 coins, and its record is a paper trade. A high-MAX coin is nearly always a volatile coin, so this rule is close to the mirror image of that one. If calm coins win, jumpy coins should lose.

## The sources

- Özdamar, Akdeniz and Şensoy (2021), "Lottery-like preferences and the MAX effect in the cryptocurrency market", *Financial Innovation* 7. The main source. Its abstract reports a positive, significant link between a coin's largest daily return of the last month and its next returns, and a value-weighted high-minus-low MAX spread of 1.58% (t = 5.17), from weekly cross-sectional tests, 0.91% (t = 2.72) with a control for volatility. The authors suspect that MAX partly stands for volatility. I read only the abstract and the search summaries: the full text was not reachable from here. So this thesis gives no sample end and no publication day, and the spec's `source` has neither.
- Li, Urquhart, Wang and Zhang (2021), "MAX momentum in cryptocurrency markets", *International Review of Financial Analysis* 77. Its abstract reports the same sign: coins with higher maximum daily returns earn higher returns later. Not read in full, for the same reason.
- Bali, Cakici and Whitelaw (2011), "Maxing out: Stocks as lotteries and the cross-section of expected returns", *Journal of Financial Economics* 99. The stock result, with the opposite sign.

## The exact rule

- **Universe:** the 14 coins of `crypto-low-volatility-monthly` and `crypto-momentum-cross-section-3w`: each Coinbase Exchange coin quoted in US dollars that traded in the 300 days to 2019-12-31, delisted ones too, less stablecoins and XRP. These are BTC, ETH, LTC, BCH, ETC, ZRX, XLM, EOS, REP, LINK, XTZ, ALGO, DASH and OXT.
- **Score:** the largest one-day change in the coin's close over its last 30 daily bars, `max(return(price, 1), 30)`.
- **Holding:** at the start of each month, hold in equal shares, long only, the four coins with the highest score. Until more than four coins can be ranked, hold every coin that can.
- **Parameters:** `one: 1`, `window: 30`, `top: 4`. These are the papers' "prior month" and the registry's sibling's four holdings. They are not tuned.
- **Benchmark:** 1/N of the listed coins, as for the sibling units.

## The result expected, and what refutes it

Expected: a Sharpe ratio above 1/N's over 2016 to 2026, with a deeper drawdown than 1/N's, since the book holds the most volatile coins.

Refuted: a Sharpe ratio at or below 1/N's, or a verdict of rejected. Since the sibling low-volatility rule has a paper-trade record on the same coins, a refutation here would say that in this universe the volatility tilt goes the stock way, and MAX momentum doesn't survive Coinbase's coins and costs.
