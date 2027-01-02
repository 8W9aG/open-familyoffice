# Large moves after zero volume

Run the audit on the raw cache before applying ticker windows.

```sh
store="$HOME/.cache/open-familyoffice/backtests/rights-offering-companies-short"
uv run python scripts/price_gaps.py "$store/observations/alpha-vantage-prices"
```

Each row gives the symbol, date, count of preceding zero-volume bars, previous close and current close.
The scan requires at least ten such bars and a close above twice or below half the prior close.
The current bar can also have zero volume. Consecutive flags can share a run.
The local cache yielded 48 flags across 14 symbols, including the known NES splice.
A quote change alone cannot prove that a holder could trade or that the share survived.

## Filing checks

Each symbol links to the filing or exchange notice. Keep the registry unchanged in this audit.
The strongest candidates for date limits are AMPG and TRAW. Check their consumers before altering the windows.

| Symbol | Flags | Evidence and limits |
| --- | ---: | --- |
| [AMPG](https://www.sec.gov/Archives/edgar/data/1518461/000147793217003903/R6.htm) | 7 | Six flags in 2000–04 predate incorporation in 2010. The 2013 flag follows the 2012 reverse acquisition. Exclude early quotes from research. |
| [CLRO](https://www.sec.gov/Archives/edgar/data/840715/000084071506000045/form10-kdated06302006.pdf#page=30) | 1 | Pink Sheets quotes began on 2003-04-21, the exact flag date. The venue changed. |
| [CONNQ](https://www.sec.gov/Archives/edgar/data/1223389/000135445724000657/conndelistreason.txt) | 1 | Nasdaq suspended trading in August 2024. The April 2025 drop to $0.000001 came later. Delisting alone gives no payout date. |
| [DESLF](https://www.sec.gov/Archives/edgar/data/1340476/000095017023046784/drtt-ex99_1.htm) | 3 | DIRTT announced its Nasdaq exit in 2023 and kept its Toronto listing. That leaves the 2004, 2016 and December 2023 prices unverified. |
| [HCMC](https://www.sec.gov/Archives/edgar/data/844856/000095012310030980/c98669e10vk.htm) | 4 | All four flags precede Miller’s September 2009 Smoke acquisition. Check the predecessor before using these quotes. |
| [MAMS](https://www.sec.gov/Archives/edgar/data/832488/000114420406048728/v057721_10qsb.htm) | 7 | The 2000 and May 2005 quotes precede the W3 to Aftersoft reverse acquisition. The filing does not establish a wipeout. |
| [OPXA](https://www.sec.gov/Archives/edgar/data/1069308/000115752305007283/a4948943.txt) | 1 | The ninefold drop on 2004-05-11 falls in the month of the PharmaFrontiers reverse acquisition. The exchange ratio needs separate proof. |
| [PVCT](https://www.sec.gov/Archives/edgar/data/315545/000107878202000085/ppi8kex99.htm) | 8 | The 2000–01 flags predate the 2002 reorganization agreement. Treat these as possible predecessor quotes. |
| [SONN](https://www.sec.gov/Archives/edgar/data/1106838/000149315220005741/ex3-3.htm) | 2 | The 2006 and 2009 flags fall in the Chanticleer period. A name change alone gives no reason to split the series. |
| [TNLX](https://www.sec.gov/Archives/edgar/data/99106/000110465926015115/R1.htm) | 6 | Trans-Lux still reported common shares in 2026. The filing cannot validate the six individual prices in 2022–26. |
| [TRAW](https://www.sec.gov/Archives/edgar/data/1130598/000104746914002718/R25.htm) | 2 | ONTX began trading on 2013-07-25 after 2,222 empty bars. Reject the 2002 quote and the return into the IPO. |
| [WCRS](https://www.sec.gov/Archives/edgar/data/1363958/000114420414042255/v383601_8k.htm) | 2 | A June 2014 one-for-20 reverse split roughly explains $0.16 to $3.50 in July. It cannot explain July 2012. |
| [WLMSQ](https://www.sec.gov/Archives/edgar/data/1143313/000114331323000048/ruleprovisionnotice.htm) | 3 | NYSE American removed the stock in 2023. The three late 2024 moves between tiny prices do not prove cancellation. |

## Recover the old Nuverra holding

The [ticker history](../tickers/NES.md) dates both OTC symbols.
Alpha Vantage rejected NESC but returned 408 daily bars under NESCQ.
The January 19 close of $0.2584 matches the old NYSE close.
The [plan](https://www.sec.gov/Archives/edgar/data/1403853/000119312518125055/d481208ds1a.htm)
cancelled the old shares on 2017-08-07. That day 22,973 shares traded with a close of $0.017.
A holder through cancellation lost 100% from the previous close of $0.015.
Drop the six later bars with zero volume. Never join the result to the new NES on 2017-10-12.

Save this as `/tmp/nuverra.py`. Run `uv run --env-file .env python /tmp/nuverra.py`
with an Alpha Vantage key. Keep the 391 daily OTC rows local.
The return measures the change in holding value from the previous close.

```python
import csv
import os
import requests

response = requests.get(
    "https://www.alphavantage.co/query",
    params=dict(
        function="TIME_SERIES_DAILY_ADJUSTED",
        symbol="NESCQ",
        outputsize="full",
        apikey=os.environ["ALPHA_VANTAGE_API_KEY"],
    ),
    timeout=60,
)
bars = response.json()["Time Series (Daily)"]
start, end = "2016-01-20", "2017-08-07"
assert start in bars and end in bars
with open("/tmp/nuverra-old.csv", "w", newline="") as output:
    writer = csv.writer(output)
    writer.writerow(["date", "ticker", "close", "volume", "holding_value", "return"])
    prior = float(bars["2016-01-19"]["4. close"])
    for day in sorted(d for d in bars if start <= d <= end):
        ticker = "NESC" if day < "2017-05-02" else "NESCQ"
        close = float(bars[day]["4. close"])
        value = 0 if day == end else close
        writer.writerow([day, ticker, close, bars[day]["6. volume"], value, value / prior - 1])
        prior = value
```
