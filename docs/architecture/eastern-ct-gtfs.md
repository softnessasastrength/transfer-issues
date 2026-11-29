# Eastern Connecticut GTFS verification

The November 29, 2026 publisher snapshots imported without validation errors.
The following counts describe the scheduled routes with imported trips.

| Pack | Routes | Stops | Trips |
| --- | ---: | ---: | ---: |
| WRTD / UConn (`uconn`) | 28 | 229 | 550 |
| SEAT (`seat`) | 17 | 610 | 808 |
| River Valley Transit (`rivervalley`) | 16 | 816 | 906 |

Build the local database with `python3 scripts/prepare_data.py`, then export
the agency packs with `python3 scripts/build_lan_packs.py` and verify them with
`python3 scripts/verify_lan_catalog.py`. Assemble the explicitly selected
packs with `python3 scripts/assemble_offline_network.py --agencies cttransit uconn seat rivervalley`.
Set `ATLAS_DATA_DIR` to the directory containing the assembled `atlas.sqlite`
before starting the local planner. Android exposes the three new choices
unchecked by default.

## Hartford to Mohegan Sun

The corridor test uses Asylum Street at Bushnell Park and ends at Indian
Summer Garage, with an ordered route chain and a 150 m transfer radius.
The GTFS schedule was queried separately for each date using the assembled
SQLite database.

| Service date | CTtransit 918 trips | WRTD 991 trips | SEAT 1 trips | Corridor result |
| --- | ---: | ---: | ---: | --- |
| Tue Dec 1, 2026 | 14 | 6 | 34 | 6:15 a.m. departure, 9:20 a.m. arrival |
| Sat Dec 5, 2026 | 0 | 6 | 34 | No 918 departure |
| Sun Dec 6, 2026 | 0 | 6 | 19 | No 918 departure |
| Fri Dec 25, 2026 | 14 | 6 | 0 | SEAT holiday closure |

Trip counts include both directions. On the weekday, route 918 reaches
Willimantic at 7:18 a.m., route 991 leaves there at 8:00 a.m. and reaches
Norwich at 8:37 a.m., and SEAT 1 leaves Norwich at 9:00 a.m. The planner
estimates the two stop-to-stop walks at 37 m and 9 m. River Valley Transit
was included in the assembled network and is outside this route chain.

The CTtransit ZIP retains weekday 918 trips on December 25. CTtransit's
[holiday schedule](https://oldweb.cttransit.com/how-ride/tips-help-us-serve-you-better/holiday-service-schedule)
lists Sunday service for Christmas. Treat the archive's 918 rows for that
date as a publication discrepancy. [WRTD](https://wrtd.org/norwich/) lists
daily 991 service, including holidays, and
[SEAT](https://www.southeastareatransitdistrict.com/holiday-weather-schedules/)
confirms its Christmas closure. The results cover this route chain and
published snapshot only. Android device and pedestrian-path verification
remain open.

Run the snapshot assertions against a locally assembled network with
`ATLAS_EASTERN_FIXTURE_DIR=build/offline-network python3 -m unittest discover -s tests -p test_eastern_ct_corridor.py -v`.
The dated assertions expect the November 29 snapshot. The test never fetches
live data. Raw ZIPs and assembled SQLite files stay out of Git.
