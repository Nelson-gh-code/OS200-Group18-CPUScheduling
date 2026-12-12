# Module 3: MLFQ and Context-Switch Cost

**Owner:** Opoku Paul Kusi (225IT02000109)
**Files:** `module3_mlfq_context_switch.py`, `tests/test_module3.py`

## What it does

MLFQ (Multi-Level Feedback Queue) has several waiting lines. Defaults: 3 queues with turn lengths (quanta) 2, 4 and 8.

1. Every new process joins the top queue (Q0).
2. The CPU runs the first process of the highest non-empty queue.
3. If a process uses its whole turn and is not finished, it moves down one queue. The last queue is round robin.
4. A process that arrives in a higher queue interrupts the running one.
5. Every `boost` time units, all processes go back to Q0 (this stops long jobs from starving).
6. Switching to a different process costs `context_switch_cost` time units (shown as `CS` in the Gantt chart).

## How to run

```bash
python module3_mlfq_context_switch.py
python module3_mlfq_context_switch.py --input inputs/starvation_aging.json --cs-cost 1 --boost 15
python module3_mlfq_context_switch.py --input inputs/mixed_workload.json --quanta 3,6,12 --cs-cost 2
python -m unittest tests/test_module3.py -v
```

Options: `--input` (CSV or JSON), `--quanta` (for example 2,4,8), `--boost` (0 = off), `--cs-cost`.

The program prints the Gantt chart, the per-process table (AT, BT, CT, TAT, WT, RT), the averages, and a context-switch sensitivity table for costs 0 to 3.

## Results (quanta 2,4,8 and boost 20)

Average waiting time / time when all work ends:

| Input file | cost 0 | cost 1 | cost 2 | cost 3 |
| :--- | :--- | :--- | :--- | :--- |
| basic_processes.csv | 13.00 / 26 | 21.50 / 36 | 30.25 / 48 | 38.00 / 59 |
| edge_case_idle_ties.csv | 2.00 / 22 | 4.60 / 26 | 7.40 / 30 | 10.00 / 34 |
| mixed_workload.json | 10.25 / 41 | 18.50 / 58 | 28.12 / 75 | 40.00 / 98 |
| starvation_aging.json | 11.00 / 29 | 19.17 / 40 | 26.17 / 51 | 35.17 / 62 |

Conclusion: MLFQ does about 7 to 19 context switches on these inputs. Every extra unit of switch cost makes the average waiting time and the finish time worse, so switching is not free.

## Tests

`tests/test_module3.py` has 12 tests. Two are hand-worked on paper: P1=9 and P2=3 (finish at 12, average wait 4.5, and 16 with switch cost 1), and the textbook workload basic_processes.csv (P1 ends at 23, P2 at 14, P3 at 26, P4 at 21).

## AI use

Claude (an AI assistant) helped write and explain this module and its tests. GitHub Copilot suggested one line. The owner ran and tested all code, and can explain it.