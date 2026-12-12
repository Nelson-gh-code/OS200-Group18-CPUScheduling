# OS200 CPU Scheduling Simulator (Option 1)

**Course:** Operating Systems — Faculty of Science, Valley View University (Fall 2026)  
**Project Option:** #1 — CPU Scheduling Simulator  

---

## Group Members & Module Ownership

 module1-core-components
| Module | Topic | Owner | Student ID | Files |
| :--- | :--- | :--- | :--- | :--- |
| **Module 1** | FCFS and SJF / SRTF | **Nelson Joseph** | `225IT01000181` | `module1_fcfs_sjf.py`, `tests/test_module1.py` |
| **Module 2** | Round Robin (set quantum) & Priority with Aging | **Livingstone Emmanuel** | `225IT02000181` | *To be added via PR (`module2_rr_priority_aging.py`)* |
| **Module 3** | MLFQ & Context-Switch Cost | **Kusi Paul** | `225IT02000109` | *To be added via PR (`module3_mlfq_context_switch.py`)* |
| **Shared** | Models, CSV/JSON loader, comparison table, GUI, CLI | Group (Initialized by Nelson Joseph) | — | `models.py`, `input_loader.py`, `comparison.py`, `visualizer.py`, `main.py` |

> **Note for Teammates (Module 2 & Module 3):** `comparison.py` already includes clean import hooks for `module2_rr_priority_aging.py` and `module3_mlfq_context_switch.py`. Clone this repo, create your feature branch, implement your module + tests, and open a Pull Request to `main`.

---

## Installation

- **Python 3.10+** (uses Python standard library only — **no third-party packages required**).
- On Windows, install from [python.org](https://www.python.org/downloads/) with **"Add Python to PATH"** and **`tcl/tk`** enabled.

Verify installation:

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
 main
```bash
python --version
```

---

## How to Run
### Module 2: Round Robin & Priority Scheduling with Aging
Implemented in `module2_rr_priority.py` with unit tests in `tests/test_module2.py`.

Run Module 2 unit tests:
```bash
python -m unittest tests/test_module2.py -v
 module1-core-components
### 1. Visual GUI Simulator (Animated Gantt Charts + Live Controls)
```bash
python main.py
```
Features:
- Load CSV or JSON workloads from `inputs/` or browse any file.
- Animated Gantt charts (`Play`, `Pause`, `Step +1`, `Reset`, `Show Full`, speed slider).
- Live parameter controls (`Tie-Break Rule` and `Context-Switch Cost`) that re-run and update charts immediately.
- Unified comparison table + bar charts + step-by-step execution trace + live `HH:MM:SS` clock in the header.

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
main

### 2. Interactive CLI Mode
```bash
python main.py --cli --input inputs/basic_processes.csv
```
 module1-core-components
Or pass options directly:
```bash
python main.py --cli --input inputs/edge_case_idle_ties.csv --tie-break priority_pid --cs-cost 1
```

### 3. Run Module 1 Standalone
```bash
python module1_fcfs_sjf.py
```

---

## How to Run Tests

```bash
python -m unittest discover -s tests -v
```

---

## Test Workloads (`inputs/`)

| File | Format | Description |
| :--- | :--- | :--- |
| `inputs/basic_processes.csv` | CSV | 4-process Silberschatz textbook dataset for hand verification |
| `inputs/edge_case_idle_ties.csv` | CSV | **Edge case:** simultaneous arrivals (`t=0`, `t=15`), equal bursts, `BT=1`, and CPU idle gap (`t=6..15`) |
| `inputs/convoy_effect.json` | JSON | Long process arriving first followed by short jobs (demonstrates convoy effect in FCFS vs SJF/SRTF) |
| `inputs/mixed_workload.json` | JSON | 8-process mixed short & long workload |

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
 main
