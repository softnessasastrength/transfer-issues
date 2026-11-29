"""Eastern Connecticut routing checks using a locally assembled publisher snapshot."""
import io
import os
from pathlib import Path
import unittest
from unittest.mock import patch
import zipfile

import database
import import_gtfs
import routing
import server


class CalendarValidationTests(unittest.TestCase):
    def test_conflicting_exception_is_rejected(self):
        data = io.BytesIO()
        with zipfile.ZipFile(data, 'w') as archive:
            archive.writestr('calendar_dates.txt',
                             'service_id,date,exception_type\nS,20261225,1\nS,20261225,2\n')
        with zipfile.ZipFile(data) as archive:
            with self.assertRaisesRegex(ValueError, 'duplicate service exception'):
                import_gtfs.service_calendar(archive, 'seat')

    def test_invalid_calendar_date_is_rejected(self):
        with self.assertRaises(ValueError):
            import_gtfs.service_date('20260230')


class LastDepartureTests(unittest.TestCase):
    def test_later_departure_must_reach_the_same_stop(self):
        leg = dict(kind='transit', trip='2026-12-01|seat:early', route='seat:1',
                   from_stop='seat:a', to_stop='seat:b', departure=100)
        connections = [
            (200, 300, 'seat:a', 'seat:c', '2026-12-01|seat:branch', 'seat:1', '', 0, 0, 5),
            (400, 500, 'seat:c', 'seat:b', '2026-12-01|seat:branch', 'seat:1', '', 0, 0, 7),
        ]
        with patch.object(routing, 'connections', return_value=connections):
            self.assertEqual(routing.last_departure_warnings('2026-12-01', [leg])[0]['leg_index'], 0)
            connections.append(
                (600, 700, 'seat:a', 'seat:b', '2026-12-01|seat:later', 'seat:1', '', 0, 0, 0))
            self.assertEqual(routing.last_departure_warnings('2026-12-01', [leg]), [])


@unittest.skipUnless(os.getenv('ATLAS_EASTERN_FIXTURE_DIR'), 'requires local publisher snapshot')
class EasternCorridorTests(unittest.TestCase):
    # November 29, 2026 snapshot. If a newer edition changes IDs or schedules,
    # recheck the agency publications before updating these expectations.
    routes = ('cttransit:16054', 'uconn:73655', 'seat:12447-3')

    def setUp(self):
        root = Path(os.environ['ATLAS_EASTERN_FIXTURE_DIR'])
        self.assertTrue((root / 'atlas.sqlite').is_file())
        self.enterContext(patch.object(database, 'DATA', root))
        for cached in (database.connections, routing.network, routing.transfer_graph):
            cached.cache_clear()
            self.addCleanup(cached.cache_clear)
        self.enterContext(patch('socket.create_connection', side_effect=AssertionError('network access')))

    def check_day(self, date, expected_counts, found):
        trip_counts = {route: {row[4] for row in database.connections(date)
                               if row[5] == route and row[4].startswith(date + '|')}
                       for route in self.routes}
        self.assertEqual(tuple(map(len, trip_counts.values())), expected_counts)
        query = {key: [value] for key, value in dict(
            date=date, **{'from': 'cttransit:7682', 'to': 'seat:2745424'},
            time='21600', radius='150', routes=','.join(self.routes)).items()}
        result = server.handle('/api/v1/plan', query)
        self.assertEqual(result['found'], found)
        self.assertEqual({row['feed'] for row in result['coverage']},
                         {'cttransit', 'uconn', 'seat', 'rivervalley'})
        return result

    def test_weekday(self):
        result = self.check_day('2026-12-01', (14, 6, 34), True)
        self.assertTrue(result['route_chain_matched'])
        self.assertEqual(result['arrival'], 9 * 3600 + 20 * 60)
        transfers = [(leg['from_stop'], leg['to_stop']) for leg in result['legs']
                     if leg['kind'] == 'walk' and leg.get('transfer_source')]
        self.assertEqual(transfers, [('cttransit:13574', 'uconn:208545'),
                                     ('uconn:84939', 'seat:2508339')])

    def test_saturday(self):
        self.check_day('2026-12-05', (0, 6, 34), False)

    def test_sunday(self):
        self.check_day('2026-12-06', (0, 6, 19), False)

    def test_christmas_day(self):
        self.check_day('2026-12-25', (14, 6, 0), False)
