import unittest
from caddy_transform import transform


class RouteTests(unittest.TestCase):
    def test_staging_schema3_route_precedes_unchanged_legacy_exclusion(self):
        source='''other.example { respond 200 }
wz2100.uk {
\t@gameModeCount path /api/game-mode-count
\t@gameModeCountExcluded {
\t\tmethod POST
\t\tremote_ip 192.0.2.0/24
\t}
\troute @gameModeCount {
\t\trespond @gameModeCountExcluded 204
\t\treverse_proxy 127.0.0.1:8796 {
\t\t\theader_up -X-*
\t\t\ttransport http {
\t\t\t\tdial_timeout 2s
\t\t\t}
\t\t}
\t}
\t@warzonePlayers path /players /players/* /api/players
\treverse_proxy @warzonePlayers 127.0.0.1:8796
}
www.wz2100.uk { redir https://wz2100.uk{uri} }
'''
        result=transform(source)
        self.assertEqual(result.count('respond @gameModeCountExcluded 204'),1)
        self.assertIn('header X-WZ-Telemetry-Schema 3',result)
        self.assertLess(result.index('reverse_proxy @gameModeCountV3Excluded'),result.index('respond @gameModeCountExcluded 204'))
        self.assertEqual(result.count('remote_ip 192.0.2.0/24'),2)
        self.assertIn('reverse_proxy @warzonePlayers 127.0.0.1:8796',result)
        self.assertTrue(result.startswith('other.example { respond 200 }'))
        with self.assertRaises(ValueError):transform(result)

    def test_unexpected_exclusion_shape_fails_closed(self):
        with self.assertRaises(ValueError):transform('wz2100.uk {}')
