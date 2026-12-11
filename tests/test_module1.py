"""
Unit Tests for Module 1 (FCFS, SJF, SRTF)
Owner: Nelson Joseph (ID: 225IT01000181)
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from models import Process
from module1_fcfs_sjf import fcfs, sjf, srtf


class TestModule1FCFSSJFSRTF(unittest.TestCase):
    def setUp(self) -> None:
        # Hand-worked Silberschatz textbook example:
        # P1(0,8), P2(1,4), P3(2,9), P4(3,5)
        self.textbook_processes = [
            Process("P1", arrival_time=0, burst_time=8),
            Process("P2", arrival_time=1, burst_time=4),
            Process("P3", arrival_time=2, burst_time=9),
            Process("P4", arrival_time=3, burst_time=5),
        ]

    def test_fcfs_hand_worked(self) -> None:
        res = fcfs(self.textbook_processes)
        ct = {r.pid: r.completion_time for r in res.process_results}
        self.assertEqual(ct, {"P1": 8, "P2": 12, "P3": 21, "P4": 26})
        self.assertAlmostEqual(res.avg_waiting_time, 8.75, places=4)
        self.assertAlmostEqual(res.avg_turnaround_time, 15.25, places=4)
        self.assertAlmostEqual(res.avg_response_time, 8.75, places=4)

    def test_sjf_hand_worked(self) -> None:
        res = sjf(self.textbook_processes)
        ct = {r.pid: r.completion_time for r in res.process_results}
        self.assertEqual(ct, {"P1": 8, "P2": 12, "P4": 17, "P3": 26})
        self.assertAlmostEqual(res.avg_waiting_time, 7.75, places=4)
        self.assertAlmostEqual(res.avg_turnaround_time, 14.25, places=4)

    def test_srtf_hand_worked(self) -> None:
        res = srtf(self.textbook_processes)
        ct = {r.pid: r.completion_time for r in res.process_results}
        self.assertEqual(ct, {"P1": 17, "P2": 5, "P3": 26, "P4": 10})
        self.assertAlmostEqual(res.avg_waiting_time, 6.50, places=4)
        self.assertAlmostEqual(res.avg_turnaround_time, 13.00, places=4)
        self.assertAlmostEqual(res.avg_response_time, 4.25, places=4)

    def test_idle_gap_edge_case(self) -> None:
        procs = [
            Process("P1", arrival_time=2, burst_time=3),
            Process("P2", arrival_time=10, burst_time=2),
        ]
        res = fcfs(procs)
        self.assertEqual(res.makespan, 12)
        self.assertAlmostEqual(res.avg_waiting_time, 0.0, places=4)
        idle_segments = [s for s in res.gantt_chart if s.is_idle]
        self.assertEqual(len(idle_segments), 2)
        self.assertEqual((idle_segments[0].start_time, idle_segments[0].end_time), (0, 2))
        self.assertEqual((idle_segments[1].start_time, idle_segments[1].end_time), (5, 10))


if __name__ == "__main__":
    unittest.main()
