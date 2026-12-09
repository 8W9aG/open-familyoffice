# Quarterly volatility-managed BTC and ETH, only while each coin rose over the last year

## What failed in `crypto-vol-managed-trend`

`crypto-vol-managed-trend` held each coin only if its return over the last 90 daily bars was above zero. Its Sharpe ratio fell from `crypto-vol-managed`'s +1.07 to +0.81, and its drawdown stayed at 67%. Its timing earned less than a fixed holding at the same mean exposure. Its write-up gives two causes:

- **It missed recoveries.** The first quarter of a recovery follows a quarter of losses, so a 90-bar condition is false when the recovery starts (2016 Q4, 2017 Q1, 2023 Q4, 2026 Q3).
- **It held through falls that came after a rise** (2018 Q1, 2025 Q1, 2025 Q4).

A 90-bar window is the length of one hold, so one bad quarter turns the condition off. The condition then follows noise from one quarter to the next.

## The claim

If the condition reads each coin's return over the last 365 daily bars, and not 90, it stays true through a short fall inside a rising year, and turns off only in a bear market that has lasted most of a year. Then the volatility-managed book keeps most of the recoveries that the 90-bar rule missed, still avoids most of the long bear markets (2018 to 2019, 2022), and has a higher Sharpe ratio and a smaller drawdown than `crypto-vol-managed`.

## The mechanism

Moskowitz, Ooi and Pedersen (2012) find that a contract's excess return over the last 12 months predicts its next month's return. The 12-month rule has a positive gross Sharpe ratio in each of the 58 futures that they test. The persistence lasts up to 12 months and then partly reverses. The 12-month lookback is their main case. This rule holds for a quarter, not a month, so it uses the first three months of that persistence.

In crypto, the long bear markets (2018, 2022) each lasted about a year. A 12-month condition turns off only after most of a year of losses, so it is slow at the top. But it also stays on through a one-quarter fall inside a bull market, which is where the 90-bar rule lost the most.

The volatility scale stays as in `crypto-vol-managed`. Harvey et al. (2018) find that volatility targeting helps mostly where the leverage effect works like momentum. Baur and Dimpfl (2018) find no significant asymmetry in Bitcoin's and Ether's volatility. So the trend condition gives the momentum, and the volatility scale controls risk.

Who loses: holders of a coin through a year-long bear market, and sellers who leave a bull market after one bad quarter.

The risk: a 12-month condition is late at the top. 2018 Q1 and 2021 Q4 to 2022 Q1 come after a rising year, so the rule holds through their falls. If the losses at the tops are larger than the losses that it avoids in the long bear markets, the claim fails.

## The sources

- **The main source:** Moskowitz, Ooi and Pedersen (2012), "Time series momentum", *Journal of Financial Economics* 104(2), pp. 228–250. `docs/literature/time-series-momentum.md` reviews it. Its sample ends in 2009, and it was published in 2012. Crypto came after the sample, so all of this test is out of sample for the rule.
- Harvey, Hoyle, Korgaonkar, Rattray, Sargaison and Van Hemert (2018), "The Impact of Volatility Targeting" (`docs/literature/impact-of-volatility-targeting.md`), for the volatility scale.
- Baur and Dimpfl (2018), "Asymmetric volatility in cryptocurrencies" (`docs/literature/asymmetric-volatility-cryptocurrencies.md`), for the lack of a leverage effect in BTC and ETH.
- `crypto-vol-managed-trend`'s run and write-up.

**Hindsight.** I read these results before I wrote this thesis:

- `crypto-vol-managed-trend`'s quarter-by-quarter table, which names the quarters that the 90-bar rule missed.
- `time-series-momentum-crypto`, a monthly 365-day rule on the same two coins, long or short. It was rejected, with a Sharpe ratio of +0.42 and a drawdown of 89%. Its short leg is the main difference from this rule, which holds bills in place of a short.
- `time-series-momentum-crypto-blend`, a monthly vote of 30-, 91- and 365-day returns, long or short. It was rejected too.

So this thesis is not blind to the sample. It is a new trial in the `crypto-vol-managed` family, and the deflated Sharpe ratio counts it.

## The exact rule

- **When it acts:** at the start of each quarter.
- **Condition:** hold a coin only if its return over the last 365 daily bars is above zero.
- **Weights:** the coins held are weighted by the inverse of their volatility over the last 90 daily bars. If one coin passes, it takes the whole book before the scale.
- **Volatility target:** scale the book down to 40% a year on the same 90 bars, never up. The rest is in three-month Treasury bills. If no coin passes, the book is all in bills.
- **Parameters:** `vol_window: 90`, `target_vol: 0.40`, `lookback: 365`, `zero: 0`. The lookback is the source's main window (12 months, and crypto trades every day). The volatility window and the target are `crypto-vol-managed`'s. This is the one trial of this rule.
- **Family:** `crypto-vol-managed`. **Benchmark:** `cash`, as for the other members, so that the records compare.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above `crypto-vol-managed`'s (+1.07 in its record of 2026-12-09) and above `crypto-vol-managed-trend`'s +0.81, and a maximum drawdown under 60%, against `crypto-vol-managed`'s 69%.

Refuted if the net Sharpe ratio is not above `crypto-vol-managed`'s over the same span, or if the drawdown is not smaller. A pass against bills alone does not support the claim, because any rule that held these two coins over this span beat bills.
