# Long the euro against the dollar in US trading hours

Draw `draw-1202024813`: an explore draw for an hourly strategy in the fx market. This thesis was written before any test.

## The claim

A currency tends to weaken during its own country's trading hours. So the euro falls against the dollar in European hours, and the dollar falls against the euro in US hours. Hold EURUSD long in the US afternoon, from 12:00 to 20:00 London time, and hold bills the rest of the day. This earns more than holding EURUSD, after costs.

## The mechanism

Local investors and firms are net buyers of foreign currency in their own hours, when they trade abroad: European importers and investors buy dollars in the European morning, and US ones buy euros in the US afternoon. That order flow pushes the local currency down while its market is open, and the move isn't fully reversed overnight. The ones who lose to the rule are those who trade currency at the time of day their own market is open, without regard to the hour.

## The sources

- Breedon, F. and Ranaldo, A. (2013). Intraday patterns in FX returns and order flow. *Journal of Money, Credit and Banking* 45(5), 953–965. <https://doi.org/10.1111/jmcb.12032>. Its working paper is SNB Working Paper 2011-04: <https://www.snb.ch/en/publications/research/working-papers/2011/working_paper_2011_04>. Only its indexed summaries were read: currencies weaken in their local trading hours, across currencies and time zones, the order flow shows the same pattern, and for EUR/USD the pattern gives a simple profitable strategy.
- `docs/literature/intraday-periodicity.md` and `fx-liquidity.md`, on intraday patterns and FX costs.

## The exact rule

- Ticker: `EURUSD`, Yahoo Finance's `EURUSD=X`, hourly bars.
- Horizon: hourly.
- Signal: hold while `clock(Europe/London) >= $us_start and clock(Europe/London) < $us_end`, with `us_start: 12` and `us_end: 20`. The hours are this thesis's choice, the US session after New York opens until near its close, chosen before the test and not tuned.
- Sizing: the whole book long EURUSD in those hours, else bills.
- Benchmark: the default, EURUSD bought and held.

Yahoo keeps hourly FX bars for about two years, so the sample is short.

## The result expected, and what refutes it

Expected: a small positive mean return in the held hours before costs, and a Sharpe ratio above EURUSD's after costs.

Refuted if its mean excess over EURUSD after costs is at or below zero, or the deflated Sharpe ratio is below the harness's level. The rule trades twice a day, so costs of even half a basis point a trade may take the whole edge. That would refute it as a strategy here.
