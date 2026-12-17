"""Synthetic Connecticut schedules. No network or published service assumptions."""
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

import database
import fares
import routing
import server


class ConnecticutJourneys(unittest.TestCase):
    def setUp(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.object(database, 'DATA', root))
        database.connections.cache_clear()
        self.addCleanup(database.connections.cache_clear)
        self.enterContext(patch.object(routing, 'coverage', return_value=[]))
        self.day = '2026-12-16'
        trips = [
            ('cttransit:905', 'Enfield', 600, 'Hartford', 645),
            ('cttransit:950', 'Hartford', 655, 'Union', 810),
            ('cttransit:60', 'West', 600, 'Hartford', 645),
            ('hartford:HART', 'Platform', 651, 'Union', 735),
            ('hartford:HART', 'Platform', 652, 'Union', 740),
            ('amtrak:coast', 'NHV', 745, 'Saybrook', 835),
            ('amtrak:coast', 'NHV', 750, 'Saybrook', 840),
        ]
        stops = dict.fromkeys('Enfield Hartford West Gate Platform Union NHV Saybrook London'.split())
        self.enterContext(patch.object(routing, 'network', return_value=(stops, {}, {})))
        walks = {'Hartford': 'Gate', 'Gate': 'Platform', 'Union': 'NHV'}
        graph = {a: [dict(to=b, seconds=60, meters=50, source='proximity')]
                 for a, b in walks.items()}
        self.enterContext(patch.object(routing, 'transfer_graph', return_value=graph))
        with closing(sqlite3.connect(root / 'atlas.sqlite')) as db, db:
            db.executescript("""
                CREATE TABLE calendar(service,start,end,days);
                CREATE TABLE exceptions(service,date,type);
                CREATE TABLE trips(id,route,service,headsign);
                CREATE TABLE times(trip,seq,stop,arr,dep,pickup,dropoff,ordinal);
                INSERT INTO calendar VALUES('weekday','20261201','20261231','1111100');
                INSERT INTO exceptions VALUES('weekday','20261217',2);
                INSERT INTO exceptions VALUES('weekday','20261219',1);
            """)
            for i, (route, a, dep, b, arr) in enumerate(trips):
                db.execute("INSERT INTO trips VALUES(?,?,'weekday','Test')", (str(i), route))
                calls = [(a, dep), (b, arr)]
                if i == 6:
                    calls.append(('London', 905))
                for seq, (stop, hhmm) in enumerate(calls):
                    seconds = hhmm // 100 * 3600 + hhmm % 100 * 60
                    db.execute('INSERT INTO times VALUES(?,?,?,?,?,0,0,?)',
                               (str(i), seq, stop, seconds, seconds, seq))

    def journey(self, origin, dest, *routes, day=None, start=21600):
        return routing.plan(day or self.day, origin, dest, start, 36000, route_chain=routes)

    def test_express_and_service_exceptions(self):
        for day, expected in [('2026-12-16', True), ('2026-12-17', False),
                              ('2026-12-19', True), ('2026-12-20', False)]:
            with self.subTest(day=day):
                self.assertEqual(self.journey('Enfield', 'Hartford', day=day)['found'], expected)
        self.assertFalse(self.journey('Enfield', 'Hartford', start=21601)['found'])
        self.assertEqual(self.journey('Hartford', 'Union', 'cttransit:950')['arrival'], 29400)

    def test_local_bus_two_walks_and_exact_buffer(self):
        for chain in [(), ('cttransit:60', 'hartford:HART')]:
            legs = self.journey('West', 'Union', *chain)['legs']
            self.assertEqual([leg['kind'] for leg in legs], ['transit', 'walk', 'walk', 'transit'])
            self.assertEqual(legs[1]['transfer_source'], 'proximity')
            self.assertEqual(legs[-1]['departure'], 24720)  # 06:52, missed 06:51

    def test_coastal_connection_via_new_haven(self):
        for dest, arrival in [('Saybrook', 31200), ('London', 32700)]:
            plan = self.journey('Hartford', dest, 'hartford:HART', 'amtrak:coast', start=24600)
            self.assertEqual(plan['arrival'], arrival)
            self.assertEqual(plan['legs'][-1]['departure'], 28200)
            self.assertEqual(plan['legs'][-2]['from_stop'], 'Union')

    def test_compilation_fare_uses_operator(self):
        route = 'amtrak:coast'
        names = {'a': 'New Haven', 'b': 'Old Saybrook Amtrak Station'}
        leg = dict(kind='transit', route=route, from_stop='a', to_stop='b')
        for agency, status in [('Shore Line East', 'supported'), ('Amtrak', 'unknown')]:
            info = {route: dict(agency=agency)}
            result = fares.for_plan(dict(found=True, legs=[leg]), names, info)
            self.assertEqual(result['status'], status)
            with patch.object(database, 'query', side_effect=[
                    [dict(id=k, name=v) for k, v in names.items()], [info[route]]]):
                direct = server.handle('/api/v1/fares', {'from': ['a'], 'to': ['b'], 'route': [route]})
                self.assertEqual(direct['status'], status)

    def test_direct_express_fare_uses_public_number(self):
        with patch.object(database, 'query', side_effect=[[], [dict(agency='CTtransit', short='950')]]):
            result = server.handle('/api/v1/fares', {'route': ['cttransit:16448']})
        self.assertEqual(result['status'], 'unknown')
        self.assertIn('from_zone', result['reason'])
