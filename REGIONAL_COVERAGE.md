# CT/MA regional coverage checkpoint — 2026-11-15

This is a source and test inventory, not a claim of complete transit coverage
or live operation. A `verified` outing means both legs exist in the loaded
published timetable; it does not confirm a seat, ticket, pickup, accessibility,
or a vehicle arriving as scheduled.

## Connecticut recovery checkpoint, 2026-12-17

All six registry URLs returned HTTP 200 ZIPs and imported with zero reported
errors. The [CTtransit developer page](https://www.cttransit.com/about/developers)
links separate Hartford Line and Amtrak downloads. Shore Line East now appears
in the latter under agency 1230, with 84 trips on route 42948, type 2.
Selecting only Hartford Line misses this connection. The UConn and WRTD
services share one publisher label. Counts below are imported schedule
records across the feed period, not daily frequencies.

| Download | Routes | Trips | Calendar envelope |
| --- | ---: | ---: | --- |
| [CTtransit](https://www.cttransit.com/sites/default/files/gtfs/googlect_transit.zip) | 184 | 20,645 | 2026-08-30 to 2027-01-09 |
| [Hartford Line](https://ctrides.com/hlgtfs.zip) | 1 | 82 | 2026-10-05 to 2027-10-04 |
| [Amtrak including Shore Line East](https://content.amtrak.com/content/gtfs/GTFS.zip) | 63 | 2,547 | 2026-12-13 to 2027-12-14 |
| [River Valley Transit](https://data.trilliumtransit.com/gtfs/ninetown-connecticut-us/ninetown-connecticut-us.zip) | 17 | 933 | 2026-11-03 to 2027-11-30 |
| [SEAT](https://gtfs.remix.com/seat_preston_ct_us.zip) | 17 | 808 | 2026-06-29 to 2027-06-27 |
| [UConn and WRTD](https://passio3.com/uconn/passioTransit/gtfs/google_transit.zip) | 28 | 550 | 2025-01-01 to 2027-12-31 |

CTtransit contributed 9,611 used stops, including service on 905, 950,
921 and local 60. The importer skipped 42 untimed UConn/WRTD rows.
Separate WRTD route completeness, campus term exceptions and actual station
access remain unverified. A feed's date envelope does not imply daily service.

### Scheduled journeys on Wednesday, 2026-12-16

Ordered searches used a 350 m radius per walking edge, a five-minute
transfer buffer and a 22:00 deadline. Walking can span multiple edges.
All times are Eastern. No realtime data or street graph was used.

| Journey | Scheduled result |
| --- | --- |
| Enfield N Main at Enfield St to Hartford Pearl at Trumbull | 905 from 07:03:08 to 07:40 |
| Hartford Union bus terminal to New Haven Union Ave at Cinque Grn | 950 from 06:00 to 07:16 |
| Hartford to New Haven Union Station | Hartford Line from 06:31 to 07:18 |
| West Hartford S Main at Banknorth to New Haven | 60 at 04:57, Hartford at 05:13, estimated 82 s walk, 06:31 train |
| Hartford to Old Saybrook via New Haven | 06:31 train, estimated 96 s walk at Union, 08:05 Shore Line East to 08:53 |
| Hartford to New London via New Haven | Same connection, arrive 09:15 |

### Reproduce locally

Use Python 3.12 with timezone data. From the repository root, run
`python3 -m unittest discover -s tests` with local loopback available.
The baseline at `ce6a0c6` passed 332 tests. The synthetic corridor tests
need no downloads. For the separate snapshot check, put the six ZIPs
named by registry ID into a fresh directory and run the following in Bash.

```bash
export ATLAS_DATA_DIR=/path/to/six-archives
python3 - <<'PY'
import json, os, pathlib
root = pathlib.Path(os.environ['ATLAS_DATA_DIR'])
ids = {'cttransit', 'hartford', 'amtrak', 'rivervalley', 'seat', 'uconn'}
feeds = json.loads(pathlib.Path('config/feeds.json').read_text())
assert all((root / (i + '.zip')).is_file() for i in ids)
(root / 'sources.json').write_text(json.dumps([f for f in feeds if f['id'] in ids]))
PY
python3 import_gtfs.py
PYTHONPATH=. python3 tests/ct_snapshot.py
```

The check compares SHA-256 prefixes before asserting the six journeys.
Publishers replace archives in place. With different hashes, review the
new calendars, route IDs, stops and times before updating expectations.
No downloaded data is committed.

## Earlier feed inventory (December checkpoint takes precedence)

| Service | Evidence and tested state | Limits |
| --- | --- | --- |
| CTtransit and Hartford DASH | [CTtransit GTFS](https://www.cttransit.com/about/developers) is already configured. The tested archive contains route `DASH`, 48 trips, and its published stops. | [CTtransit describes regular DASH as weekday service](https://prod2.cttransit.com/services/hartford-dash-shuttle); event service varies. The app uses only dates in the feed. |
| Hartford Line and Shore Line East | November archives combined both services. See the December checkpoint above for the split. | Verify agency and route type on each refresh. |
| Metro-North | [MTA developer resources](https://api.mta.info/) publish a current GTFS archive. Disposable import: 6 routes, 36,909 trips, 14,074 connections on 2026-11-15. | 16,233 scoped transfer rules were excluded by the current importer. Platform/transfer assurance is incomplete. |
| LIRR | The existing [MTA GTFS source](https://rrgtfsfeeds.s3.amazonaws.com/gtfslirr.zip) is now selected by default. Disposable import: 12 routes, 1,871 trips, 16,678 connections on 2026-11-15. | 344 scoped transfer rules were excluded. The Grand Central interchange in a sample journey is an estimated walk. |
| MTA NYCT — subway and five bus boroughs | The [MTA developer resources page](https://www.mta.info/developers) links the official archives on rrgtfsfeeds.s3.amazonaws.com. Disposable import 2026-11-16, zero errors on every feed: subway 29 routes / 20,310 trips / 989 stops (the archive carries the Staten Island Railway as route SI, route_type 2 — no separate SIR static feed is published); Bronx 46 / 41,156 / 1,890; Brooklyn 68 / 58,357 / 4,575; Manhattan 41 / 37,872 / 1,823; Queens 40 / 31,199 / 1,422; Staten Island 58 / 16,524 / 1,965. Times Sq-42 St (`mta_subway:127`), Grand Central-42 St (`mta_subway:631`) and the SIR terminus St George (`mta_subway:S31`) resolve; MNR Grand Central → Times Sq plans via the M42 crosstown bus, Grand Central → Flushing rides the 7 to an MTA Bus Company stop, and St George → Tottenville rides the SIR end to end. | Bus editions are quarterly (service to 2027-01-02) — poll for republication. Subway departures are published at platform stops; a parent station returns no departures board of its own. No MTA archive publishes GTFS fares, so MTA itinerary fares remain explicit unknowns in the fare layer. |
| MTA Bus Company | Same official source (`gtfs_busco.zip`); the archive's agency is distinct (MTABC, "MTA Bus Company"). Disposable import 2026-11-16: 92 routes, 45,424 trips, 2,758 stops; service to 2027-01-02. | Quarterly edition — poll for republication. No GTFS fares published. |
| Greyhound | [FlixMobility's published GTFS](https://gtfs.gis.flix.tech/gtfs_generic_us.zip) includes Greyhound and FlixBus. This branch selects only Greyhound agency routes and normalizes its UTC timetable. Disposable import: 150 routes, 4,799 trips, 6,145 connections on 2026-11-15. | Ticket purchase and seat availability are not verified. The feed's service period and actual operation need regular checking. |
| SEAT (Southeast Area Transit District) | [SEAT's official GTFS page](https://www.southeastareatransitdistrict.com/gtfs-feed/) publishes the current archive (the Remix-hosted zip the FTA NTD weblink lists for SEAT). Full ten-feed import on 2026-11-15: 17 routes, 808 trips, 610 stops, zero import errors; feed service period 2026-06-29 – 2027-06-27. Norwich and Groton — stop-less in the 2026-11-15 CT cities sweep — now resolve and plan to/from Hartford in both directions (via New London + Amtrak). | Fixed-route scheduled service only; SEAT demand-response is not in the GTFS and is not represented. Long SEAT headways keep 60-minute return-feasible bubbles small (Norwich Transportation Center 219, Groton Square 9 on 2026-11-17). |
| GBT (Greater Bridgeport Transit) | [GBT's "For Transit Geeks" page](https://gogbt.com/for-transit-geeks/) is the agency's GTFS contact point; the current archive is published by GBT's GTFS vendor Trillium at the producer URL the Mobility Database registers for GBT (mdb-530). Disposable six-feed import on 2026-11-15: 16 routes, 1,753 trips, 1,183 stops, zero import errors; feed service period 2026-09-23 – 2026-12-27. Bridgeport Transportation Center resolves (parent station plus 15 berths) and plans to/from Hartford in both directions (via MNR Bridgeport → New Haven + Amtrak). | Fixed-route scheduled service only; GBT demand-response (GBT Connect) is not in the GTFS and is not represented. Shortest feed window of any configured feed (ends 2026-12-27) — poll for republication. Departures are carried on the terminal's berth stops, not the parent station record. |
| Norwalk Transit District (WHEELS) | The agency hosts its GTFS on its own InfoPoint portal (mystop.norwalktransit.com) — the URL the FTA NTD GTFS weblinks dataset lists for Norwalk Transit District (NTD 10057) and the direct-download URL the Mobility Database carries for this service (mdb-2242; the older agency-site GTFS_Data.zip URL in the deprecated mdb-529 record returns 403 and is not used). Disposable six-feed import on 2026-11-15: 9 routes, 943 trips, 253 stops, zero import errors; feed_info service period 2026-10-19 – 2027-05-31. Burnell Blvd Hub resolves and plans to/from Hartford in both directions (via South Norwalk MNR → New Haven + Amtrak). | Fixed-route scheduled service only; Norwalk demand-response is not in the GTFS and is not represented. All trip service is enumerated date-by-date in calendar_dates.txt (the calendar.txt base service is used by no trip) and regular service is enumerated only through 2026-12-31 — the declared 2027-05-31 end is three 2027 holiday dates — so poll for republication before year-end. Route 8 Coastal Link is the joint GBT/Norwalk service; each agency publishes its own trips for it. |
| HART (HARTransit) | HARTransit publishes its GTFS on its Passio platform at https://passio3.com/hart/passioTransit/gtfs/google_transit.zip — the URL the FTA NTD GTFS Weblinks dataset lists for Housatonic Area Regional Transit (NTD 10051) and Transitland's `static_current` for f-hartransit~ct~us; a separate feed from the shared UConn/WRTD Passio archive (passio3.com/uconn/...). Disposable seven-feed import on 2026-11-15: 16 routes, 624 trips, 125 stops, zero import errors; feed_info edition 2026-11-14 – 2026-12-15. Pulse Point in Danbury (hart:74163) resolves and plans to/from Hartford in both directions (via the MNR Danbury branch → New Haven + Amtrak/Hartford Line), and the Danbury–Norwalk 7 Link runs direct between Pulse Point and HART's Norwalk WHEELS Hub stop (hart:74703), a short walk from Norwalk Transit's Burnell Blvd Hub. | Fixed-route scheduled service only; HART demand-response is not in the GTFS and is not represented. The publisher times only its timepoints: 17,580 of the archive's 21,422 stop_times are untimed and are skipped by the importer — never interpolated — so only the 125 timed stops are carried and the 450 published stops that appear in no timed trip are absent. calendar.txt patterns span 2025-01-01 – 2027-12-31, far beyond the declared edition window: service past 2026-12-15 is the current pattern projected, not a publisher guarantee — poll weekly for the next edition. |
| River Valley Transit (Estuary Transit District) | The merged agency's GTFS is published by its vendor Trillium at the URL the Mobility Database registers for this service (mdb-551, marked official; the record still names legacy provider Middletown Area Transit) and Transitland carries as the Estuary Transit District feed `f-drke-ninetown~connecticut~us`. A second Trillium URL (`rivervalley-ct-us.zip`) serves byte-identical content (verified 2026-11-15 by per-file hash comparison) and is deliberately not configured — one feed only. Disposable seven-feed import on 2026-11-15: 16 routes with trips, 906 trips, 859 stops, zero import errors; calendar patterns span 2026-11-03 – 2027-11-30 (feed_info declares 2026-11-13 – 2027-11-04). Middletown's Downtown Terminal resolves (rivervalley:2750874) and plans to/from Hartford in both directions (via CTtransit at the Hartford end). | Fixed-route scheduled service only; RVT demand-response service is not in the GTFS and is not represented (a GTFS-Flex variant exists and is likewise not imported). The edition publishes no calendar_dates exceptions at all — holidays run the ordinary weekday pattern as published. The seasonal Clinton Trolley route publishes zero trips in this edition and is not carried; 117 published stops are referenced by no trip and are not carried. |
| UConn / WRTD (University of Connecticut + Windham Region Transit District) | UConn Transportation Services publishes the shared GTFS for both agencies on the Passio platform at https://passio3.com/uconn/passioTransit/gtfs/google_transit.zip — the URL the FTA NTD GTFS Weblinks dataset lists for Windham Region Transit District (NTD 10149) and Transitland's `static_current` for f-university~of~connecticut; a separate feed from HART's own Passio archive (passio3.com/hart/...). agency.txt carries a single record naming both: "University of Connecticut (UCONN / WRTD)". WRTD's own homepage links riders to the same UConn Passio portal; no WRTD-only archive exists. Disposable seven-feed import on 2026-11-15: 28 routes, 550 trips, 229 stops, zero import errors; feed_info edition 2026-11-14 – 2026-12-15. The Nash-Zimmer Transportation Center in Storrs (uconn:84931 EB / uconn:84932 WB) resolves — metres from CTtransit's own NZTC stop (cttransit:12794) — and plans to/from Hartford in both directions (CTtransit Storrs–Hartford service). The Windham Intermodal Center in Willimantic (uconn:141918, one of three stop records for the facility within ~30 m) likewise plans to/from Hartford in both directions (674 to Storrs + CTtransit; CTtransit + walk), the 674 loop runs Storrs ↔ Willimantic direct, and the 991 runs direct from the Intermodal Center to Norwich Transportation Center (uconn:84939). | Fixed-route scheduled service only; WRTD Dial-A-Ride demand-response is not in the GTFS and is not represented. calendar.txt patterns span 2025-01-01 – 2027-12-31 while calendar_dates.txt carries 2,159 exceptions — all removals — expressing the UConn academic calendar and the Village Heights closure detour switchover: service past the declared 2026-12-15 edition end is the current pattern projected, not a publisher guarantee — poll weekly for the next edition. One published stop (Roanoak Ave at Cameo Dr) is referenced only by untimed stop_times rows (42) and is not carried; no time is invented for it. Twelve Red Line trips ride a service pattern with no active weekdays and no additions, so as published they never run. |
| Milford Transit District | The district's GTFS is hosted at https://hosted-gtfs-feeds.s3.amazonaws.com/Milford/gtfs.zip — the weblink the FTA NTD GTFS Weblinks dataset lists for Milford Transit District (NTD 10107, FTA-validated 2026-02-17), the direct-download URL of the Mobility Database's official record ntd-10107 (its bounding box matches the archive's stop extents exactly), and Transitland's `static_current` for f-milford~transit~district. The archive's agency_id is the NTD ID itself (10107); feed_info names the publisher as Arcadis. Disposable seven-feed import on 2026-11-15: 3 routes, 57 trips, 15 stops, zero import errors; service period 2025-12-31 – 2026-12-31. Milford Center (milford:MILFORD-CENTER) resolves — a short walk from the MNR Milford station — and plans to/from Hartford in both directions (via the MNR New Haven Line to New Haven + Amtrak/Hartford Line). | Fixed-route scheduled service only; Milford demand-response is not in the GTFS and is not represented. Every published trip is a loop out of Milford Center (starts at MILFORD-CENTER, ends at its southbound twin MILFORD-CENTER-S); Route 2 is weekday-only and there is no Sunday service. The edition publishes no calendar_dates.txt at all — holidays run the ordinary weekday/Saturday patterns exactly as published. The service window ends 2026-12-31 — poll for republication. |
| NECTD (Northeastern Connecticut Transit District) | The district's GTFS is hosted at https://hosted-gtfs-feeds.s3.amazonaws.com/NECTD/gtfs.zip — the weblink the FTA NTD GTFS Weblinks dataset lists for Northeastern Connecticut Transit District (NTD 10156, FTA-validated 2026-01-14) and Transitland's `static_current` for f-northeastern~connecticut~transit~district. The archive's agency_id is the NTD ID itself (10156); feed_info names the publisher as Arcadis. Disposable seven-feed import on 2026-11-15: 5 routes, 54 trips, 50 stops, zero import errors; service period 2025-12-31 – 2026-12-31. The Commerce Ave Commuter Lot in Danielson (nectd:GREEN-1, the feed's most-served stop) resolves and plans to/from Hartford in both directions (NECTD to Killingly Commons, a short walk to CTtransit's own Killingly Commons stop, then CTtransit to Hartford; the reverse by CTtransit + NECTD's Red-Purple Shuttle). | Fixed-route scheduled service only; NECTD demand-response is not in the GTFS and is not represented. Two calendar patterns only — Weekdays (Mon–Fri) and Weekender (Sat–Sun) — and no calendar_dates.txt at all: holidays run the ordinary patterns exactly as published. The Orange route's southern terminus, Lisbon Landing/SEAT Connection (nectd:ORANGE-13), is co-located with SEAT's Lisbon Landing stops and through-plans to/from Norwich Transportation Center in both directions; WRTD's Danielson Downtown stop (uconn:84886) sits at identical coordinates to nectd:GREEN-1, and the 993 runs from there to Willimantic. The service window ends 2026-12-31 — poll for republication. |
| NWCTD (Northwestern Connecticut Transit District) | The district's GTFS is hosted at https://hosted-gtfs-feeds.s3.amazonaws.com/NWCTD/gtfs.zip — the weblink the FTA NTD GTFS Weblinks dataset lists for Northwestern Connecticut Transit District (NTD 10131, FTA-validated 2026-01-14). The archive's agency_id is the NTD ID itself (10131); feed_info names the publisher as Arcadis. Neither the Mobility Database nor Transitland carries a record for this service that could be located — the FTA registry is the authoritative cross-check. Disposable seven-feed import on 2026-11-15: 6 routes, 78 trips, 36 stops, zero import errors; service period 2026-07-28 – 2026-12-31 (feed_info declares a 2026-07-20 start no calendar pattern covers). John St in downtown Torrington (nwctd:John St, the feed's most-served stop) resolves — co-located with CTtransit's Mason St @ John St stop — and plans to/from Hartford in both directions (via CTtransit's 450 to Waterbury and the 928 express; the reverse by the 928 + 450). | Fixed-route scheduled service only; NWCTD demand-response is not in the GTFS and is not represented. Four calendar patterns — Weekdays (Mon–Fri), Saturday, and two winter patterns (WD_Winter Mon–Fri, WND_Winter Sat, 2026-08-27 – 2026-12-23) carrying the Winsted College Only route alone; no pattern runs on Sunday. The edition publishes no calendar_dates.txt at all — holidays run the ordinary patterns exactly as published. Twelve of the forty-eight published stops are referenced by no trip and are not carried. The route named SaturdayTorrington also runs seven weekday trips, as published. The service window ends 2026-12-31 — poll for republication. |
| Other configured local service | CTtransit, PVTA, WRTA, MBTA, Amtrak and Hartford Line were configured before this branch. | The six-feed smoke database here did not include PVTA, WRTA or MBTA; prior local data and tests do not prove all CT/MA districts are covered. |

The disposable six-feed database passed `scripts/check_data_integrity.py`.
A scheduled New Haven (`mnr:149`) → Jamaica (`lirr:102`) round trip for
2026-11-16, leaving no earlier than 08:00, allowing at least two hours at the
destination and home by 22:00, returned `verified`. It included MNR, an
estimated Grand Central walk, LIRR, and the reverse. The computed arrival at
Jamaica was 10:54, latest return departure 19:24, and arrival home 21:43:19.
This is test evidence for the downloaded archives, not a promise of operation
or a guaranteed station transfer.

## Unresolved services

- **Peter Pan:** imported under the owner's explicit doctrine exception of 2026-11-15, labelled unofficial/stale. The [MassDOT-listed GTFS download](https://www.mass.gov/lists/mbta-and-transit-data-for-developers) remains stale (its `feed_info.txt` ends on 2024-12-31) and Peter Pan publishes no timetable PDFs, so the Atlas imports the Peter Pan agencies (IBG agency_ids 40 and 71) from the third-party UTEL-UIUC Intercity Bus GTFS (2025; Peter Pan rows compiled from Transcor Data Services platform data) under the standard regional clip: 59 routes / 242 trips / 56 stops, including direct Hartford → Worcester service. The official feed replaces this source as soon as a current edition is published; see the exception record in `DECISIONS.md`.
- **Greater Hartford Transit District:** [GHTD Link](https://www.ghtdlink.com/) is an on-demand service in Enfield/East Windsor; its actual pickup depends on booking. [ADA paratransit](https://www.hartfordtransit.org/ada-paratransit-services/) has eligibility and reservation requirements. Neither can be represented as a fixed scheduled leg without a booking/availability integration.
- **CTtransit Flex:** The current CTtransit GTFS archive and [developer listing](https://www.cttransit.com/about/developers) did not identify a service by that name. Operator identity and authoritative schedule or booking source need confirmation.
- **Other CT/MA districts:** Greater Bridgeport Transit's GTFS is now imported (see the GBT row above): the archive its vendor Trillium publishes is registered in the Mobility Database (mdb-530) and passed the 2026-11-15 freshness gate. Norwalk Transit District's GTFS is likewise imported (see the Norwalk row above): the agency-hosted InfoPoint archive the FTA NTD weblink lists passed the same gate the same day. HART / HARTransit's GTFS is likewise imported (see the HART row above): the Passio-hosted archive the FTA NTD weblink lists for Housatonic Area Regional Transit passed the same gate the same day. River Valley Transit's GTFS is likewise imported (see the River Valley row above): the Trillium archive the Mobility Database registers for the merged Middletown Area Transit + 9 Town Transit agency (mdb-551) passed the same gate the same day; its duplicate Trillium URL is deliberately not configured. Milford Transit District's GTFS is likewise imported (see the Milford row above): the S3-hosted archive the FTA NTD weblink lists for NTD 10107 passed the same gate the same day. Northeastern Connecticut Transit District's (NECTD) GTFS is likewise imported (see the NECTD row above): the S3-hosted archive the FTA NTD weblink lists for NTD 10156 passed the same gate the same day. Northwestern Connecticut Transit District's (NWCTD) GTFS is likewise imported (see the NWCTD row above): the S3-hosted archive the FTA NTD weblink lists for NTD 10131 passed the same gate the same day. The shared UConn / WRTD GTFS is likewise imported (see the UConn / WRTD row above): the Passio-hosted archive the FTA NTD weblink lists for [Windham Region Transit District](https://wrtd.org/) — a single feed covering HuskyGO and WRTD — passed the same gate the same day; WRTD's separately booked Dial-A-Ride is demand-response and remains unrepresented. No comprehensive source audit or successful import exists for every regional transit district. Prioritize official current GTFS where available, then source-backed reviewed schedules. Missing agencies remain `unknown`, never proof of no service.

## Reproduce locally

Use a fresh checkout or worktree so existing `data/` files remain untouched.
`python3 scripts/prepare_data.py` downloads the configured feeds and rebuilds
the ignored SQLite database. Then run:

```sh
python3 scripts/check_data_integrity.py --database data/atlas.sqlite
python3 -m unittest discover -s tests -q
python3 scripts/external_smoke.py
python3 scripts/external_smoke.py --regional --date 2026-11-16
python3 scripts/run_local.py
```

Open the printed loopback URL. The map's Connecticut buttons zoom to major
cities; choose a confirmed origin and use Outings to verify a selected stop.
The current LIRR/Metro-North/Greyhound test used a disposable six-feed import
because the active user database has the older schema. It was not activated.
The regional smoke passed against those downloaded archives on 2026-11-15;
the fixed date is an evidence checkpoint and will cease to be valid when
publisher service periods move forward. Select a newly covered date and
reverify the exact stops for a later run.
The desktop browser was unavailable for a visual click-through in this session;
HTTP smoke, JavaScript syntax, tests, and direct scheduled routing were run.
