# The OpenSky Network

**Citation.** The OpenSky Network, a research network of volunteer receivers that collect ADS-B and Mode S messages from aircraft. Site: [opensky-network.org](https://opensky-network.org/). API documentation: [openskynetwork.github.io/opensky-api](https://openskynetwork.github.io/opensky-api/), version 1.4.0. The documentation asks publications to cite one paper, by Matthias Schäfer, Martin Strohmeier, Vincent Lenders, Ivan Martinovic and Matthias Wilhelm. It is "Bringing Up OpenSky: A Large-scale ADS-B Sensor Network for Research", *IPSN 2014*, pp. 83–94, [doi.org/10.1109/IPSN.2014.6846743](https://doi.org/10.1109/IPSN.2014.6846743). This page didn't read that paper. The API is for "research and non-commerical purposes" [sic]. The terms of use returned 403 and weren't read. **A mismatch:** the REST page limits flights by aircraft to two days per query, and the Python page says "smaller than 30 days".

**Status.** **Planned.** The dependency graph (#187) could take air traffic as a node between macro series and tickers. The terms are unread and the history is out of reach without approval, so nothing is wired in. No code in the repo uses it.

**Read.** Read on 2026-11-28 through a web-fetch subagent. It read in full the documentation's index, the REST API, the Python API and the Trino page on historical data. The paper's DOI page and the terms of use returned nothing. I found one study that nowcasts with flight-tracking data, and read it only through search summaries. The documentation contains a line addressed to AI tools. The subagent and I treated it as page text, and no agent contacted OpenSky.

## Summary

**Claim.** OpenSky collects messages from aircraft through a network of receivers run by volunteers. It offers them through a REST API for recent data and through Trino, a SQL service, for the full history.

**Method.** The access, in the documentation's words:

- **REST.** For anonymous users, "Only the most recent state vectors are available". Authenticated users can read state vectors "up to 1 hour in the past". A query for flights in an interval "must not be larger than two hours". Flights are updated in a batch at night, so they reach the previous day. Tracks are "purely experimental".
- **Credits.** Each day, anonymous users have 400, standard users 4,000, and active feeders 8,000. Licensed users have 14,400 an hour. A global query of state vectors costs 4 credits.
- **Trino.** The full history, with state vectors "unlimited since 2013" and flights from 2016. Free access is for "university-affiliated researchers, governmental organisations, and aviation authorities for aviation-related research and incident investigations". Private or commercial entities "must contact us for a licence".
- **Cloud.** "we may block AWS and other hyperscalers due to generalized abuse from these IPs."

**Findings, as the source reports them.** The Trino page lists data lost for good, and changes in processing.

| Setting | Number | Value |
| --- | --- | --- |
| Gaps lost for good | count, 2023 to January 2026 | 9, the longest about five days (18–23 January 2023) |
| Processing changes | dates | 13 and 14 August 2026: changes to the decoder, then refactored code |
| Flights' airports | how set | inferred from the track, and can be null |
| A state vector | dropped after | 15 seconds with no update |

**A study that uses such data.** Miller, Moat and Preis (2020), *Scientific Reports*, nowcast UK and US airline activity and aviation's share of GDP. They used ADS-B Exchange, a different network, not OpenSky. By the search summaries, their data caught 83% of UK flights and 41% of US flights, from July 2016 to December 2018. The official figures they compare with come out about three months late.

## Where the claims go beyond the evidence

**Coverage grows with the network.** The receivers are run by volunteers, so the share of flights caught rises as receivers are added, and differs by region. Flight counts then rise with coverage as well as with traffic. The documentation read doesn't say how coverage has changed or how to correct for it.

**History can change.** Airports are inferred from tracks, processing changed in August 2026, and nine gaps are lost for good. So a count for a past day can differ depending on when it was computed, and across the processing changes.

**The terms and the paper are unread.** What may be stored and published is in the terms, which returned 403. The network's design and its stated limits are in the 2014 paper, which this page couldn't read.

**Credit.** The documentation lists the lost data by the hour, and dates each change in processing. It states the credit costs exactly, and says plainly who may have free historical access.

## Use in this repo

**The history is probably out of reach.** Free Trino access is for university researchers, governments and aviation authorities. The project is a personal open-source project, which fits none of them, so its access would need a licence from OpenSky. The REST API keeps one hour. So a backtest could use only the tick's own recordings, from the day they start, or licensed history. The documentation addresses AI tools and asks not to be contacted for access. Any request must come from the maintainer, as a person, if the maintainer chooses to make one.

**Modal may be blocked.** The hourly tick runs on Modal, a cloud service. OpenSky says it may block cloud addresses, so the tick may not be able to pull from it at all.

**A count must beat the official figures.** The TSA publishes daily checkpoint numbers, and the Bureau of Transportation Statistics publishes airlines' traffic monthly. A flight count from OpenSky is worth something only if it comes earlier than these, and predicts them, or prices, out of sample (#87). Miller and colleagues' gain came from official figures three months late. The TSA's daily numbers leave a much smaller gap.

**Divide by coverage.** A count should be divided by a measure of coverage. One measure is the count at a set of airports whose coverage is known to be stable. Otherwise it trends with the network's growth, and a graph edge to it (#187) would be an edge to the volunteers.

**Aggregates only.** Tracking particular aircraft, such as corporate jets, to guess at deals targets identifiable people. Some owners block their aircraft from public display through the FAA's LADD and PIA programmes. The project should use only counts by airport, route or airline, and never track a particular aircraft or person.

**Questions for the maintainer.**

1. Confirm the rule: aggregates only, with no tracking of particular aircraft or people.
2. Should the project ask OpenSky for a licence for its history? That would be a request from you, not from an agent. Or should it skip OpenSky, and use the TSA's daily numbers for air traffic?
