"""
Shared Data Models and Metrics Engine
Project: OS200 CPU Scheduling Simulator (Option 1)
 module1-core-components
Repository Initiator & Module 1 Owner: Nelson Joseph (ID: 225IT01000181)
Note: Designed so Module 2 (Livingstone Emmanuel) and Module 3 (Kusi Paul)
can plug directly into this shared model via Pull Requests.

Group Members:
  - Nelson Joseph (225IT01000181) - Module 1: FCFS & SJF/SRTF
  - Livingstone Emmanuel (225IT02000181) - Module 2: Round Robin & Priority with Aging
  - Kusi Paul (225IT02000109) - Module 3: MLFQ & Context-Switch Cost
 main
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class Process:
    """Represents a single OS process to be scheduled."""

    pid: str
    arrival_time: int
    burst_time: int
    priority: int = 0

    def __post_init__(self) -> None:
        if not self.pid or not str(self.pid).strip():
            raise ValueError("Process pid cannot be empty.")
        self.pid = str(self.pid).strip()
        if self.arrival_time < 0:
            raise ValueError(f"Process {self.pid}: arrival_time must be >= 0.")
        if self.burst_time <= 0:
            raise ValueError(f"Process {self.pid}: burst_time must be > 0.")

    def clone(self) -> "Process":
        return Process(
            pid=self.pid,
            arrival_time=self.arrival_time,
            burst_time=self.burst_time,
            priority=self.priority,
        )


@dataclass
class GanttSegment:
    """A contiguous execution, idle, or context-switch block on the CPU."""

    label: str  # pid, "IDLE", or "CS"
    start_time: int
    end_time: int
 module1-core-components
    queue_level: Optional[int] = None

    queue_level: Optional[int] = None  # Used by MLFQ (0, 1, 2...)
 main
    is_idle: bool = False
    is_context_switch: bool = False

    @property
    def duration(self) -> int:
        return self.end_time - self.start_time


@dataclass
class StepEvent:
    """Step-by-step trace entry describing scheduler state at a discrete time."""

    time: int
    running: str  # pid, "IDLE", or "CS"
    ready_queue: List[str] = field(default_factory=list)
    note: str = ""


@dataclass
class ProcessResult:
    """Per-process scheduling metrics."""

    pid: str
    arrival_time: int
    burst_time: int
    priority: int
    start_time: int
    completion_time: int
    turnaround_time: int
    waiting_time: int
    response_time: int


@dataclass
class SimulationResult:
    """Complete output of running one scheduling algorithm on a process list."""

    algorithm_name: str
    owner: str
    parameters: Dict[str, object]
    gantt_chart: List[GanttSegment]
    steps: List[StepEvent]
    process_results: List[ProcessResult]
    avg_waiting_time: float
    avg_turnaround_time: float
    avg_response_time: float
    cpu_utilization: float
    throughput: float
    makespan: int
    context_switches: int
    context_switch_time: int


def merge_gantt_segments(segments: List[GanttSegment]) -> List[GanttSegment]:
    """Coalesce adjacent segments with identical label and flags."""
    if not segments:
        return []
    merged: List[GanttSegment] = [
        GanttSegment(
            label=segments[0].label,
            start_time=segments[0].start_time,
            end_time=segments[0].end_time,
            queue_level=segments[0].queue_level,
            is_idle=segments[0].is_idle,
            is_context_switch=segments[0].is_context_switch,
        )
    ]
    for seg in segments[1:]:
        prev = merged[-1]
        if (
            prev.label == seg.label
            and prev.queue_level == seg.queue_level
            and prev.is_idle == seg.is_idle
            and prev.is_context_switch == seg.is_context_switch
            and prev.end_time == seg.start_time
        ):
            prev.end_time = seg.end_time
        else:
            merged.append(
                GanttSegment(
                    label=seg.label,
                    start_time=seg.start_time,
                    end_time=seg.end_time,
                    queue_level=seg.queue_level,
                    is_idle=seg.is_idle,
                    is_context_switch=seg.is_context_switch,
                )
            )
    return merged


def build_simulation_result(
    algorithm_name: str,
    owner: str,
    processes: List[Process],
    gantt_segments: List[GanttSegment],
    steps: List[StepEvent],
    first_start_times: Dict[str, int],
    completion_times: Dict[str, int],
    context_switches: int,
 module1-core-components

    context_switch_cost: int = 0,
 main
    parameters: Optional[Dict[str, object]] = None,
) -> SimulationResult:
    """Compute standard OS scheduling metrics from execution results."""
    merged_gantt = merge_gantt_segments(gantt_segments)
    proc_results: List[ProcessResult] = []

    for proc in processes:
        st = first_start_times[proc.pid]
        ct = completion_times[proc.pid]
        tat = ct - proc.arrival_time
        wt = tat - proc.burst_time
        rt = st - proc.arrival_time
        proc_results.append(
            ProcessResult(
                pid=proc.pid,
                arrival_time=proc.arrival_time,
                burst_time=proc.burst_time,
                priority=proc.priority,
                start_time=st,
                completion_time=ct,
                turnaround_time=tat,
                waiting_time=wt,
                response_time=rt,
            )
        )

    n = len(proc_results)
    avg_wt = sum(r.waiting_time for r in proc_results) / n if n else 0.0
    avg_tat = sum(r.turnaround_time for r in proc_results) / n if n else 0.0
    avg_rt = sum(r.response_time for r in proc_results) / n if n else 0.0

    makespan = merged_gantt[-1].end_time if merged_gantt else 0
    total_burst = sum(p.burst_time for p in processes)
    cpu_util = (total_burst / makespan * 100.0) if makespan > 0 else 0.0
    throughput = (n / makespan) if makespan > 0 else 0.0
    cs_time = sum(s.duration for s in merged_gantt if s.is_context_switch)

    return SimulationResult(
        algorithm_name=algorithm_name,
        owner=owner,
        parameters=parameters or {},
        gantt_chart=merged_gantt,
        steps=steps,
        process_results=proc_results,
        avg_waiting_time=avg_wt,
        avg_turnaround_time=avg_tat,
        avg_response_time=avg_rt,
        cpu_utilization=cpu_util,
        throughput=throughput,
        makespan=makespan,
        context_switches=context_switches,
        context_switch_time=cs_time,
    )
