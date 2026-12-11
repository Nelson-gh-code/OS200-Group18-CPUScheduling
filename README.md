# OS200 CPU Scheduling Simulator (Option 1)

**Course:** Operating Systems — Faculty of Science, Valley View University (Fall 2026)  
**Project Option:** #1 — CPU Scheduling Simulator  

---

## Group Members & Module Ownership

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
```bash
python --version
```

---

## How to Run

### 1. Visual GUI Simulator (Animated Gantt Charts + Live Controls)
```bash
python main.py
```
Features:
- Load CSV or JSON workloads from `inputs/` or browse any file.
- Animated Gantt charts (`Play`, `Pause`, `Step +1`, `Reset`, `Show Full`, speed slider).
- Live parameter controls (`Tie-Break Rule` and `Context-Switch Cost`) that re-run and update charts immediately.
- Unified comparison table + bar charts + step-by-step execution trace + live `HH:MM:SS` clock in the header.

### 2. Interactive CLI Mode
```bash
python main.py --cli --input inputs/basic_processes.csv
```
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
