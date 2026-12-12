"""
Unit Tests for Module 3 (MLFQ and context-switch cost)
Owner: Opoku Paul Kusi (225IT02000109)
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from models import Process
from module3_mlfq_context_switch import analyze_context_switch_impact, mlfq


def timeline(result):
    return [(s.label, s.start_time, s.end_time) for s in result.gantt_chart]


class TestModule3(unittest.TestCase):
    def setUp(self):
        # Hand-worked: P1 needs 9, P2 needs 3, both arrive at 0, quanta 2,4,8
        self.two = [Process("P1", 0, 9), Process("P2", 0, 3)]

    def test_hand_worked_timeline(self):
        res = mlfq(self.two, boost_interval=None)
        self.assertEqual(
            timeline(res),
            [("P1", 0, 2), ("P2", 2, 4), ("P1", 4, 8), ("P2", 8, 9), ("P1", 9, 12)],
        )

    def test_hand_worked_metrics(self):
        res = mlfq(self.two, boost_interval=None)
        ct = {r.pid: r.completion_time for r in res.process_results}
        wt = {r.pid: r.waiting_time for r in res.process_results}
        self.assertEqual(ct, {"P1": 12, "P2": 9})
        self.assertEqual(wt, {"P1": 3, "P2": 6})
        self.assertAlmostEqual(res.avg_waiting_time, 4.5)

    def test_process_needing_exactly_one_quantum_does_not_move_down(self):
        res = mlfq([Process("A", 0, 2)], boost_interval=None)
        self.assertEqual(timeline(res), [("A", 0, 2)])
        self.assertEqual(res.gantt_chart[0].queue_level, 0)

    def test_context_switch_cost(self):
        res = mlfq(self.two, boost_interval=None, context_switch_cost=1)
        self.assertEqual(res.context_switches, 4)
        self.assertEqual(res.context_switch_time, 4)
        self.assertEqual(res.makespan, 16)
        ct = {r.pid: r.completion_time for r in res.process_results}
        self.assertEqual(ct, {"P1": 16, "P2": 12})

    def test_new_arrival_interrupts_lower_queue(self):
        res = mlfq([Process("P1", 0, 9), Process("P2", 3, 3)], boost_interval=None)
        self.assertEqual(
            timeline(res),
            [("P1", 0, 2), ("P1", 2, 3), ("P2", 3, 5), ("P1", 5, 8), ("P2", 8, 9), ("P1", 9, 12)],
        )

    def test_idle_gap(self):
        res = mlfq([Process("A", 0, 1), Process("B", 5, 1)], boost_interval=None)
        self.assertEqual(timeline(res), [("A", 0, 1), ("IDLE", 1, 5), ("B", 5, 6)])

    def test_priority_boost_helps_long_job(self):
        jobs = [Process("L", 0, 12)] + [Process(f"S{i}", 1 + 2 * i, 2) for i in range(5)]
        no_boost = mlfq(jobs, boost_interval=None)
        boosted = mlfq(jobs, boost_interval=6)
        rt = lambda r: next(x for x in r.process_results if x.pid == "L")
        # with the boost, L gets the CPU again before the short jobs are done
        second_run = lambda r: [s.start_time for s in r.gantt_chart if s.label == "L"][1]
        self.assertLess(second_run(boosted), second_run(no_boost))
        self.assertEqual(rt(boosted).completion_time, rt(no_boost).completion_time)

    def test_analyzer_rows(self):
        rows = analyze_context_switch_impact(
            self.two, {"MLFQ": lambda p, cs: mlfq(p, boost_interval=None, context_switch_cost=cs)}, (0, 1)
        )
        self.assertEqual([r["makespan"] for r in rows], [12, 16])
        self.assertEqual(rows[1]["cs_overhead_time"], 4)

    def test_bad_input(self):
        with self.assertRaises(ValueError):
            mlfq([], context_switch_cost=0)
        with self.assertRaises(ValueError):
            mlfq(self.two, context_switch_cost=-1)


class TestModule3OnGroupInputs(unittest.TestCase):
    """Tests that use the group's real input files in inputs/."""

    INPUTS = Path(__file__).resolve().parent.parent / "inputs"

    def load(self, name):
        from input_loader import load_processes

        return load_processes(self.INPUTS / name)

    def test_textbook_workload_hand_worked(self):
        # Hand-worked on paper: quanta 2,4,8 and boost every 20.
        # P1 ends at 23, P2 at 14, P3 at 26, P4 at 21 (average waiting 13.00).
        procs, _ = self.load("basic_processes.csv")
        res = mlfq(procs, (2, 4, 8), 20)
        ct = {r.pid: r.completion_time for r in res.process_results}
        self.assertEqual(ct, {"P1": 23, "P2": 14, "P3": 26, "P4": 21})
        self.assertAlmostEqual(res.avg_waiting_time, 13.0)

    def test_all_input_files_conserve_work(self):
        for name in ("basic_processes.csv", "edge_case_idle_ties.csv",
                     "mixed_workload.json", "starvation_aging.json"):
            procs, _ = self.load(name)
            for cs in (0, 2):
                res = mlfq(procs, (2, 4, 8), 15, cs)
                busy = sum(s.duration for s in res.gantt_chart
                           if not s.is_idle and not s.is_context_switch)
                self.assertEqual(busy, sum(p.burst_time for p in procs), name)
                for r in res.process_results:
                    self.assertGreaterEqual(r.completion_time, r.arrival_time + r.burst_time)

    def test_bigger_switch_cost_never_finishes_sooner(self):
        procs, _ = self.load("mixed_workload.json")
        ends = [mlfq(procs, (2, 4, 8), 20, c).makespan for c in (0, 1, 2, 3)]
        self.assertEqual(ends, sorted(ends))


if __name__ == "__main__":
    unittest.main()