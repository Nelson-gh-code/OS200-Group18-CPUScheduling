"""
Module 1: First-Come, First-Served (FCFS) and Shortest Job First / Shortest Remaining Time First (SJF / SRTF)
Owner: Nelson Joseph (ID: 225IT01000181)
Project: OS200 CPU Scheduling Simulator (Option 1)
"""

from __future__ import annotations

from typing import Callable, Dict, List, Optional

from models import (
    GanttSegment,
    Process,
    SimulationResult,
    StepEvent,
    build_simulation_result,
)

MODULE_OWNER = "Nelson Joseph (225IT01000181)"


def _validate_cs_cost(context_switch_cost: int) -> None:
    if context_switch_cost < 0:
        raise ValueError("context_switch_cost must be >= 0.")


def _run_non_preemptive(
    algorithm_name: str,
    processes: List[Process],
    key_fn: Callable[[Process], tuple],
    context_switch_cost: int = 0,
) -> SimulationResult:
    """Shared non-preemptive scheduler used by FCFS and SJF."""
    _validate_cs_cost(context_switch_cost)
    if not processes:
        raise ValueError("Process list cannot be empty.")

    pending = sorted(
        [p.clone() for p in processes],
        key=lambda p: (p.arrival_time, p.pid),
    )
    ready: List[Process] = []
    gantt: List[GanttSegment] = []
    steps: List[StepEvent] = []
    first_start: Dict[str, int] = {}
    completion: Dict[str, int] = {}

    time = 0
    idx = 0
    n = len(pending)
    last_pid: Optional[str] = None
    context_switches = 0

    while len(completion) < n:
        while idx < n and pending[idx].arrival_time <= time:
            ready.append(pending[idx])
            idx += 1

        if not ready:
            next_arrival = pending[idx].arrival_time
            gantt.append(
                GanttSegment(label="IDLE", start_time=time, end_time=next_arrival, is_idle=True)
            )
            steps.append(
                StepEvent(
                    time=time,
                    running="IDLE",
                    ready_queue=[],
                    note=f"CPU idle until t={next_arrival} when {pending[idx].pid} arrives.",
                )
            )
            time = next_arrival
            continue

        ready.sort(key=key_fn)
        chosen = ready.pop(0)

        if last_pid is not None and chosen.pid != last_pid:
            context_switches += 1
            if context_switch_cost > 0:
                cs_end = time + context_switch_cost
                gantt.append(
                    GanttSegment(
                        label="CS",
                        start_time=time,
                        end_time=cs_end,
                        is_context_switch=True,
                    )
                )
                steps.append(
                    StepEvent(
                        time=time,
                        running="CS",
                        ready_queue=[p.pid for p in ready],
                        note=f"Context switch from {last_pid} to {chosen.pid} ({context_switch_cost}u).",
                    )
                )
                time = cs_end
                while idx < n and pending[idx].arrival_time <= time:
                    ready.append(pending[idx])
                    idx += 1

        first_start[chosen.pid] = time
        end_time = time + chosen.burst_time
        gantt.append(GanttSegment(label=chosen.pid, start_time=time, end_time=end_time))
        steps.append(
            StepEvent(
                time=time,
                running=chosen.pid,
                ready_queue=[p.pid for p in ready],
                note=f"{chosen.pid} starts (burst={chosen.burst_time}, finishes at t={end_time}).",
            )
        )
        time = end_time
        completion[chosen.pid] = time
        last_pid = chosen.pid

    return build_simulation_result(
        algorithm_name=algorithm_name,
        owner=MODULE_OWNER,
        processes=processes,
        gantt_segments=gantt,
        steps=steps,
        first_start_times=first_start,
        completion_times=completion,
        context_switches=context_switches,
        context_switch_cost=context_switch_cost,
        parameters={"context_switch_cost": context_switch_cost},
    )


def fcfs(processes: List[Process], tie_break: str = "arrival_pid", context_switch_cost: int = 0) -> SimulationResult:
    """
    First-Come, First-Served (Non-Preemptive).
    Tie-breaker: earlier arrival_time, then lexicographical PID.
    """
    return _run_non_preemptive(
        algorithm_name="FCFS",
        processes=processes,
        key_fn=lambda p: (p.arrival_time, p.pid),
        context_switch_cost=context_switch_cost,
    )


def sjf(processes: List[Process], tie_break: str = "arrival_pid", context_switch_cost: int = 0) -> SimulationResult:
    """
    Shortest Job First (Non-Preemptive).
    Tie-breaker: smaller burst_time, then earlier arrival_time, then PID.
    """
    return _run_non_preemptive(
        algorithm_name="SJF",
        processes=processes,
        key_fn=lambda p: (p.burst_time, p.arrival_time, p.pid),
        context_switch_cost=context_switch_cost,
    )


def srtf(processes: List[Process], tie_break: str = "arrival_pid", context_switch_cost: int = 0) -> SimulationResult:
    """
    Shortest Remaining Time First (Preemptive SJF).
    Tie-breaker: smaller remaining_time, then earlier arrival_time, then PID.
    """
    _validate_cs_cost(context_switch_cost)
    if not processes:
        raise ValueError("Process list cannot be empty.")

    pending = sorted(
        [p.clone() for p in processes],
        key=lambda p: (p.arrival_time, p.pid),
    )
    remaining: Dict[str, int] = {p.pid: p.burst_time for p in pending}
    ready: List[Process] = []
    gantt: List[GanttSegment] = []
    steps: List[StepEvent] = []
    first_start: Dict[str, int] = {}
    completion: Dict[str, int] = {}

    time = 0
    idx = 0
    n = len(pending)
    last_pid: Optional[str] = None
    context_switches = 0

    while len(completion) < n:
        arrived_now: List[str] = []
        while idx < n and pending[idx].arrival_time <= time:
            ready.append(pending[idx])
            arrived_now.append(pending[idx].pid)
            idx += 1

        if not ready:
            next_arrival = pending[idx].arrival_time
            gantt.append(
                GanttSegment(label="IDLE", start_time=time, end_time=next_arrival, is_idle=True)
            )
            steps.append(
                StepEvent(
                    time=time,
                    running="IDLE",
                    ready_queue=[],
                    note=f"CPU idle until t={next_arrival} when {pending[idx].pid} arrives.",
                )
            )
            time = next_arrival
            continue

        ready.sort(key=lambda p: (remaining[p.pid], p.arrival_time, p.pid))
        chosen = ready[0]

        if last_pid is not None and chosen.pid != last_pid:
            context_switches += 1
            if context_switch_cost > 0:
                cs_end = time + context_switch_cost
                gantt.append(
                    GanttSegment(
                        label="CS",
                        start_time=time,
                        end_time=cs_end,
                        is_context_switch=True,
                    )
                )
                steps.append(
                    StepEvent(
                        time=time,
                        running="CS",
                        ready_queue=[p.pid for p in ready if p.pid != chosen.pid],
                        note=f"Context switch from {last_pid} to {chosen.pid} ({context_switch_cost}u).",
                    )
                )
                time = cs_end
                while idx < n and pending[idx].arrival_time <= time:
                    ready.append(pending[idx])
                    idx += 1

        if chosen.pid not in first_start:
            first_start[chosen.pid] = time

        prev_was_different = last_pid != chosen.pid
        if prev_was_different or arrived_now:
            note_parts = []
            if arrived_now:
                note_parts.append(f"Arrived: {', '.join(arrived_now)}")
            note_parts.append(f"Running {chosen.pid} (rem={remaining[chosen.pid]})")
            steps.append(
                StepEvent(
                    time=time,
                    running=chosen.pid,
                    ready_queue=[p.pid for p in ready if p.pid != chosen.pid],
                    note="; ".join(note_parts),
                )
            )

        gantt.append(GanttSegment(label=chosen.pid, start_time=time, end_time=time + 1))
        remaining[chosen.pid] -= 1
        time += 1
        last_pid = chosen.pid

        if remaining[chosen.pid] == 0:
            ready.remove(chosen)
            completion[chosen.pid] = time
            steps.append(
                StepEvent(
                    time=time,
                    running=chosen.pid,
                    ready_queue=[p.pid for p in ready],
                    note=f"{chosen.pid} completed at t={time}.",
                )
            )

    return build_simulation_result(
        algorithm_name="SRTF",
        owner=MODULE_OWNER,
        processes=processes,
        gantt_segments=gantt,
        steps=steps,
        first_start_times=first_start,
        completion_times=completion,
        context_switches=context_switches,
        context_switch_cost=context_switch_cost,
        parameters={"context_switch_cost": context_switch_cost},
    )


if __name__ == "__main__":
    sample = [
        Process("P1", arrival_time=0, burst_time=8),
        Process("P2", arrival_time=1, burst_time=4),
        Process("P3", arrival_time=2, burst_time=9),
        Process("P4", arrival_time=3, burst_time=5),
    ]
    print(f"=== Module 1 Standalone Demo | Owner: {MODULE_OWNER} ===")
    for fn in (fcfs, sjf, srtf):
        res = fn(sample)
        timeline = " | ".join(f"{s.label}[{s.start_time}-{s.end_time}]" for s in res.gantt_chart)
        print(
            f"\n{res.algorithm_name}: Avg WT={res.avg_waiting_time:.2f}, "
            f"Avg TAT={res.avg_turnaround_time:.2f}, Avg RT={res.avg_response_time:.2f}, "
            f"CS={res.context_switches}"
        )
        print(f"Gantt: {timeline}")
