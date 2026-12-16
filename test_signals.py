"""Checks for the simulation contract, independent of which policy wins."""

import unittest

from signals import CYCLE, Demand, adaptive, arrivals, fixed, replay


class ReplayTests(unittest.TestCase):
    def test_identical_seed(self):
        self.assertEqual(arrivals(8, 5, "surge"), arrivals(8, 5, "surge"))

    def test_green_bounds(self):
        self.assertEqual(adaptive(Demand(0, 0)), 60)
        self.assertEqual(adaptive(Demand(0, 70)), 30)
        self.assertEqual(adaptive(Demand(70, 0)), 90)
        self.assertEqual(adaptive(Demand(2, 1)), 80)
        with self.assertRaises(ValueError):
            replay([Demand(1, 0)], lambda _: 100)

    def test_all_red_and_service_capacity(self):
        stats, history = replay([Demand(1, 1)] * CYCLE, fixed)
        self.assertEqual(stats.departures, 120)
        self.assertEqual(history[89], 90)
        self.assertEqual(history[94], 100)
        self.assertEqual(history[124], 130)
        self.assertEqual(history[129], 140)

    def test_wait_includes_unfinished_vehicles(self):
        trace = [Demand(0, 1)] + [Demand(0, 0)] * 95
        stats, _ = replay(trace, fixed)
        self.assertEqual(stats.vehicle_seconds, 95)
        self.assertEqual(stats.still_waiting, 0)
        self.assertEqual(replay(trace[:10], fixed)[0].vehicle_seconds, 10)

    def test_policy_only_sees_previous_cycle_backlog(self):
        seen = []

        def observe(queue):
            seen.append(queue)
            return 90

        replay([Demand(0, 1)] * (2 * CYCLE), observe)
        self.assertEqual(seen, [Demand(0, 0), Demand(0, CYCLE - 30)])

    def test_conservation(self):
        for scenario in ("commute", "balanced", "surge"):
            for policy in (adaptive, fixed):
                trace = arrivals(42, 6, scenario)
                stats, history = replay(trace, policy)
                self.assertEqual(stats.arrivals, stats.departures + stats.still_waiting)
                self.assertEqual(len(history), len(trace))
                self.assertGreaterEqual(min(history), 0)


if __name__ == "__main__":
    unittest.main()
