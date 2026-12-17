"""Opt-in check for the December 2026 six-archive snapshot. Run from repo root."""
import unittest

import database
import routing


class Snapshot(unittest.TestCase):
    def test_corridors(self):
        expected = {
            'cttransit': '90abd4b20024', 'hartford': 'c7247cc10a04',
            'amtrak': '164de147b8f3', 'seat': 'f020c77423df',
            'rivervalley': '1bb7fdf72551', 'uconn': 'aabae5662f49',
        }
        actual = {s['id']: s['sha256'][:12] for s in database.sources()
                  if s.get('status') == 'imported'}
        self.assertEqual(actual, expected, 'Different snapshot. Recheck route IDs and schedules.')
        rail = 'hartford:HART'
        coast = 'amtrak:42948'
        for origin, destination, chain, start, arrival in [
            ('cttransit:11948', 'cttransit:7918', ['cttransit:16545'], 25000, 27600),
            ('cttransit:9168', 'cttransit:4321', ['cttransit:16448'], 17000, 26160),
            ('hartford:62', 'hartford:65', [rail], 17000, 26280),
            ('cttransit:8759', 'hartford:65', ['cttransit:16497', rail], 17000, 26280),
            ('hartford:62', 'amtrak:OSB', [rail, coast], 17000, 31980),
            ('hartford:62', 'amtrak:NLC', [rail, coast], 17000, 33300),
        ]:
            with self.subTest(origin=origin, destination=destination):
                result = routing.plan('2026-12-16', origin, destination, start, 79200,
                                      route_chain=chain, radius=350, buffer=300)
                self.assertTrue(result['found'])
                self.assertEqual(result['arrival'], arrival)
                rides = [leg for leg in result['legs'] if leg['kind'] == 'transit']
                self.assertEqual([ride['route'] for ride in rides], chain)
                if coast in chain:
                    self.assertEqual(rides[0]['to_stop'], 'hartford:65')
                    self.assertEqual(rides[1]['from_stop'], 'amtrak:NHV')


if __name__ == '__main__':
    unittest.main()
