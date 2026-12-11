# OS200 CPU Scheduling Simulator (Option 1)

**Course:** Operating Systems — Faculty of Science, Valley View University (Fall 2026)  
**Project Option:** #1 — CPU Scheduling Simulator  

---

## Group Members & Module Ownership

| Module | Topic Covered | Owner | Student ID | Primary Files |
| :--- | :--- | :--- | :--- | :--- |
| **Module 1** | FCFS and SJF / SRTF | **Nelson Joseph** | `225IT01000181` | `module1_fcfs_sjf.py`, `tests/test_module1.py` |
| **Module 2** | Round Robin (configurable quantum) & Priority with Aging | **Livingstone Emmanuel** | `225IT02000181` | `module2_rr_priority_aging.py`, `tests/test_module2.py` |
| **Module 3** | MLFQ & Context-Switch Cost | **Kusi Paul** | `225IT02000109` | `module3_mlfq_context_switch.py`, `tests/test_module3.py` |
| **Shared** | Data models, CSV/JSON loader, comparison table, Tkinter GUI, CLI | All Members | — | `models.py`, `input_loader.py`, `comparison.py`, `visualizer.py`, `main.py` |

---

## Requirements & Installation

- **Python 3.10+** (standard library only — **no third-party `pip` packages required**; uses built-in `tkinter`, `csv`, `json`, `unittest`, `argparse`).
- On Windows, install Python from [python.org](https://www.python.org/downloads/) and check **"Add Python to PATH"** (and ensure `tcl/tk` is included, which is enabled by default).

Verify Python works:
```bash
python --version
```

---

## How to Run

### 1. Visual GUI Simulator (Recommended for Demo & Exploration)
```bash
python main.py
```
The GUI includes:
- **Animated Gantt Charts** across all 6 algorithms with Play, Pause, Step +1, Reset, and Speed controls.
- **Live Parameter Controls** (change RR Quantum, Aging Interval/Step, Preemptive Priority toggle, MLFQ Queue Quanta, MLFQ Priority Boost Interval, and Context-Switch Cost while running, then click **Apply & Run All**).
- **Comparison Table & Bar Charts** for Average Waiting Time, Turnaround Time, Response Time, CPU Utilization, Throughput, Makespan, and Context Switches.
- **Step-by-Step Execution Trace** & per-process metrics (`AT, BT, PR, ST, CT, TAT, WT, RT`).
- **Context-Switch Cost Impact** tab comparing `cs_cost = 0, 1, 2, 3`.
- **Built-in Live Clock (`HH:MM:SS`)** in the header bar.

### 2. Interactive CLI Mode
```bash
python main.py --cli --input inputs/basic_processes.csv
```
Or pass custom parameters directly:
```bash
python main.py --cli --input inputs/mixed_workload.json --quantum 3 --aging-interval 4 --mlfq-quanta 2,4,8 --boost-interval 15 --cs-cost 1
```
Inside interactive CLI mode, you can change parameters live, view step-by-step traces, switch input files, or launch the GUI.

### 3. Run Individual Modules Standalone
Each member can run and demonstrate their own module independently:
```bash
python module1_fcfs_sjf.py
python module2_rr_priority_aging.py
python module3_mlfq_context_switch.py
```

---

## How to Run Unit Tests

Run all unit and integration tests (each module verifies hand-worked textbook examples plus edge cases):
```bash
python -m unittest discover -s tests -v
```
Or run one module's tests individually:
```bash
python -m unittest tests/test_module1.py -v
python -m unittest tests/test_module2.py -v
python -m unittest tests/test_module3.py -v
```

---

## Sample Input Files (`inputs/`)

| File | Format | Purpose |
| :--- | :--- | :--- |
| `inputs/basic_processes.csv` | CSV | Classic 4-process textbook workload for hand verification |
| `inputs/starvation_aging.json` | JSON | Demonstrates starvation under static priority vs recovery with aging and MLFQ boost |
| `inputs/edge_case_idle_ties.csv` | CSV | **Edge case:** simultaneous arrivals (`t=0`), tie-breaking on burst/priority, single-tick burst (`BT=1`), and long CPU idle gap (`t=6..15`) |
| `inputs/mixed_workload.json` | JSON | 8-process mixed short interactive + long batch workload for full comparison |

### Input Schema
- **CSV:** columns `pid,arrival_time,burst_time,priority` (`priority` optional, defaults to `0`; lower number = higher priority).
- **JSON:** either a list of process objects or an object with `"processes": [...]` and optional default parameter keys (`quantum`, `aging_interval`, `mlfq_quanta`, `boost_interval`, `context_switch_cost`).
