"""Edge-case tests for Module 3 (MLFQ and context-switch cost)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from models import Process
from module3_mlfq_context_switch import mlfq


def timeline(res):
    return [(s.label, s.start_time, s.end_time) for s in res.gantt_chart]


def completion(res):
    return {r.pid: r.completion_time for r in res.process_results}


class TestModule3EdgeCases(unittest.TestCase):
    def test_single_process_no_switch(self):
        res = mlfq([Process("A", 0, 5)], boost_interval=None)
        self.assertEqual(completion(res), {"A": 5})
        self.assertEqual(res.context_switches, 0)

    def test_one_unit_process(self):
        res = mlfq([Process("A", 0, 1)], boost_interval=None)
        self.assertEqual(timeline(res), [("A", 0, 1)])

    def test_same_arrival_runs_in_pid_order(self):
        res = mlfq([Process("B", 0, 1), Process("A", 0, 1)], boost_interval=None)
        self.assertEqual([t[0] for t in timeline(res)], ["A", "B"])

    def test_late_first_arrival_starts_with_idle(self):
        res = mlfq([Process("A", 3, 2)], boost_interval=None)
        self.assertEqual(timeline(res), [("IDLE", 0, 3), ("A", 3, 5)])

    def test_zero_cost_has_no_switch_segments(self):
        res = mlfq([Process("A", 0, 6), Process("B", 0, 6)], boost_interval=None)
        self.assertFalse(any(s.is_context_switch for s in res.gantt_chart))

    def test_one_queue_behaves_like_round_robin(self):
        res = mlfq([Process("A", 0, 4), Process("B", 0, 4)], (2,), None)
        self.assertEqual(timeline(res),
                         [("A", 0, 2), ("B", 2, 4), ("A", 4, 6), ("B", 6, 8)])

    def test_bigger_quantum_means_fewer_switches(self):
        jobs = [Process("A", 0, 12), Process("B", 0, 12)]
        small = mlfq(jobs, (1, 1, 1), None).context_switches
        large = mlfq(jobs, (6, 6, 6), None).context_switches
        self.assertLess(large, small)

    def test_boost_off_with_zero_or_none(self):
        jobs = [Process("A", 0, 9), Process("B", 3, 3)]
        self.assertEqual(timeline(mlfq(jobs, boost_interval=None)),
                         timeline(mlfq(jobs, boost_interval=0)))

    def test_invalid_quanta(self):
        jobs = [Process("A", 0, 3)]
        with self.assertRaises(ValueError):
            mlfq(jobs, (2, 0, 8))
        with self.assertRaises(ValueError):
            mlfq(jobs, ())

    def test_switch_cost_adds_exactly_switches_times_cost(self):
        jobs = [Process("A", 0, 9), Process("B", 0, 3)]
        base = mlfq(jobs, boost_interval=None, context_switch_cost=0)
        costly = mlfq(jobs, boost_interval=None, context_switch_cost=2)
        self.assertEqual(costly.makespan, base.makespan + 2 * base.context_switches)


if __name__ == "__main__":
    unittest.main()