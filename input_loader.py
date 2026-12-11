"""
Input File Loader (CSV and JSON)
Project: OS200 CPU Scheduling Simulator (Option 1)
Shared Infrastructure - Supported by all group members:
  - Nelson Joseph (225IT01000181)
  - Livingstone Emmanuel (225IT02000181)
  - Kusi Paul (225IT02000109)
"""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Dict, List, Tuple

from models import Process


def load_processes(file_path: str | Path) -> Tuple[List[Process], Dict[str, object]]:
    """
    Load a process workload from a CSV or JSON file.

    Returns:
        (processes, metadata) where metadata may contain optional default parameters
        like quantum, aging_interval, mlfq_quanta, etc.
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Input file not found: {path}")

    suffix = path.suffix.lower()
    if suffix == ".csv":
        return _load_csv(path), {}
    if suffix == ".json":
        return _load_json(path)
    raise ValueError(f"Unsupported file format '{suffix}'. Use .csv or .json.")


def _load_csv(path: Path) -> List[Process]:
    processes: List[Process] = []
    seen_pids = set()

    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            raise ValueError(f"CSV file '{path}' is empty or missing a header row.")

        normalized_fields = {name.strip().lower(): name for name in reader.fieldnames}
        required = {"pid", "arrival_time", "burst_time"}
        missing = required - set(normalized_fields.keys())
        if missing:
            raise ValueError(
                f"CSV file '{path}' is missing required columns: {sorted(missing)}"
            )

        for row_num, row in enumerate(reader, start=2):
            if not any((val or "").strip() for val in row.values()):
                continue
            pid = str(row[normalized_fields["pid"]]).strip()
            if pid in seen_pids:
                raise ValueError(f"Duplicate PID '{pid}' found at row {row_num}.")
            seen_pids.add(pid)

            arrival = int(row[normalized_fields["arrival_time"]].strip())
            burst = int(row[normalized_fields["burst_time"]].strip())
            priority_col = normalized_fields.get("priority")
            priority = (
                int(row[priority_col].strip())
                if priority_col and row[priority_col].strip()
                else 0
            )
            processes.append(
                Process(
                    pid=pid,
                    arrival_time=arrival,
                    burst_time=burst,
                    priority=priority,
                )
            )

    if not processes:
        raise ValueError(f"CSV file '{path}' contains no processes.")
    return processes


def _load_json(path: Path) -> Tuple[List[Process], Dict[str, object]]:
    with path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)

    metadata: Dict[str, object] = {}
    if isinstance(data, dict):
        raw_processes = data.get("processes")
        if raw_processes is None:
            raise ValueError(f"JSON file '{path}' object must contain a 'processes' key.")
        metadata = {k: v for k, v in data.items() if k != "processes"}
    elif isinstance(data, list):
        raw_processes = data
    else:
        raise ValueError(f"JSON file '{path}' must be a list or an object with 'processes'.")

    processes: List[Process] = []
    seen_pids = set()
    for idx, item in enumerate(raw_processes):
        if not isinstance(item, dict):
            raise ValueError(f"Process entry at index {idx} must be a JSON object.")
        pid = str(item["pid"]).strip()
        if pid in seen_pids:
            raise ValueError(f"Duplicate PID '{pid}' found at index {idx}.")
        seen_pids.add(pid)

        processes.append(
            Process(
                pid=pid,
                arrival_time=int(item["arrival_time"]),
                burst_time=int(item["burst_time"]),
                priority=int(item.get("priority", 0)),
            )
        )

    if not processes:
        raise ValueError(f"JSON file '{path}' contains no processes.")
    return processes, metadata
