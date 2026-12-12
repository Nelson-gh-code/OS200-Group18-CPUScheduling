import unittest
from module2_rr_priority import round_robin, priority_aging


class TestModule2Scheduling(unittest.TestCase):
    def setUp(self):
        self.processes = [
            {"pid": "P1", "arrival": 0, "burst": 5, "priority": 3},
            {"pid": "P2", "arrival": 1, "burst": 3, "priority": 1},
            {"pid": "P3", "arrival": 2, "burst": 1, "priority": 4},
        ]

    def test_round_robin_quantum_2(self):
        timeline, rows = round_robin(self.processes, quantum=2)
        self.assertEqual(
            timeline,
            [("P1", 0, 2), ("P2", 2, 4), ("P3", 4, 5), ("P1", 5, 7), ("P2", 7, 8), ("P1", 8, 9)],
        )
        by_pid = {r["pid"]: r for r in rows}
        self.assertEqual(by_pid["P1"]["waiting"], 4)
        self.assertEqual(by_pid["P1"]["turnaround"], 9)
        self.assertEqual(by_pid["P2"]["waiting"], 4)
        self.assertEqual(by_pid["P2"]["turnaround"], 7)
        self.assertEqual(by_pid["P3"]["waiting"], 2)
        self.assertEqual(by_pid["P3"]["turnaround"], 3)

    def test_priority_aging(self):
        timeline, rows = priority_aging(self.processes, quantum=1, age_every=2)
        self.assertEqual(
            timeline,
            [("P1", 0, 1), ("P2", 1, 4), ("P1", 4, 8), ("P3", 8, 9)],
        )
        by_pid = {r["pid"]: r for r in rows}
        self.assertEqual(by_pid["P1"]["waiting"], 3)
        self.assertEqual(by_pid["P1"]["turnaround"], 8)
        self.assertEqual(by_pid["P2"]["waiting"], 0)
        self.assertEqual(by_pid["P2"]["turnaround"], 3)
        self.assertEqual(by_pid["P3"]["waiting"], 6)
        self.assertEqual(by_pid["P3"]["turnaround"], 7)
    def test_hand_worked_lecture_example(self):
            procs = [
                {"pid": "P1", "arrival": 0, "burst": 5, "priority": 2},
                {"pid": "P2", "arrival": 1, "burst": 3, "priority": 1},
                {"pid": "P3", "arrival": 2, "burst": 1, "priority": 3},
            ]
            timeline, rows = round_robin(procs, quantum=2)
            self.assertEqual(len(rows), 3)


    def test_invalid_quantum_raises_error(self):
        with self.assertRaises(ValueError):
            round_robin(self.processes, quantum=0)

    def test_priority_aging_with_quantum_2(self):
     timeline, rows = priority_aging(self.processes, quantum=2, age_every=2)
     self.assertEqual(len(rows), 3)       

if __name__ == "__main__":
    unittest.main()