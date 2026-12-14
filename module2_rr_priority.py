"""
Module 2: Round Robin (RR) and Priority Scheduling with Aging
Owner: Livingstone Emmanuel (ID: 225IT02000181)
Project: OS200 CPU Scheduling Simulator (Option 1)
"""

from __future__ import annotations

from collections import deque
from typing import Dict, List, Optional, Sequence, Tuple, Union

from models import (
    GanttSegment,
    Process,
    SimulationResult,
    StepEvent,
    build_simulation_result,
)

OWNER = "Livingstone Emmanuel (225IT02000181)"


# ---------------------------------------------------------------------------
# Legacy Dictionary-Based Helpers (Preserves standalone Module 2 unit tests)
# ---------------------------------------------------------------------------
def _coalesce_timeline(raw_ticks: List[Tuple[int, str]]) -> List[Tuple[str, int, int]]:
    if not raw_ticks:
        return []
    merged: List[Tuple[str, int, int]] = []
    cur_t, cur_pid = raw_ticks[0]
    start = cur_t
    end = cur_t + 1
    for t, pid in raw_ticks[1:]:
        if pid == cur_pid and t == end:
            end = t + 1
        else:
            merged.append((cur_pid, start, end))
            cur_pid = pid
            start = t
            end = t + 1
    merged.append((cur_pid, start, end))
    return merged
def _rr_dict(processes: Sequence[dict], quantum: int = 2) -> Tuple[List[Tuple[int, str]], List[dict]]:
    if quantum <= 0:
        raise ValueError("Quantum must be greater than 0")
    if not processes:
        raise ValueError("Process list cannot be empty.")

    ordered = sorted(processes, key=lambda p: (p["arrival"], p["pid"]))
    remaining = {p["pid"]: p["burst"] for p in ordered}
    first_run: Dict[str, int] = {}
    completion: Dict[str, int] = {}
    ready: deque[dict] = deque()
    timeline: List[Tuple[int, str]] = []

    t = 0
    idx = 0
    n = len(ordered)

    while len(completion) < n:
        while idx < n and ordered[idx]["arrival"] <= t:
            ready.append(ordered[idx])
            idx += 1

        if not ready:
            timeline.append((t, "IDLE"))
            t += 1
            continue

        cur = ready.popleft()
        pid = cur["pid"]
        if pid not in first_run:
            first_run[pid] = t

        slice_len = min(quantum, remaining[pid])
        for _ in range(slice_len):
            timeline.append((t, pid))
            t += 1
            remaining[pid] -= 1
            while idx < n and ordered[idx]["arrival"] <= t:
                ready.append(ordered[idx])
                idx += 1

        if remaining[pid] > 0:
            ready.append(cur)
        else:
            completion[pid] = t

    rows = []
    for p in ordered:
        pid = p["pid"]
        tat = completion[pid] - p["arrival"]
        wt = tat - p["burst"]
        rt = first_run[pid] - p["arrival"]
        rows.append(
            {
                "pid": pid,
                "arrival": p["arrival"],
                "burst": p["burst"],
                "start": first_run[pid],
                "completion": completion[pid],
                "turnaround": tat,
                "waiting": wt,
                "response": rt,
            }
        )
    return _coalesce_timeline(timeline), rows


def _priority_dict(
    processes: Sequence[dict], quantum: int = 1, age_every: int = 3
) -> Tuple[List[Tuple[int, str]], List[dict]]:
    if quantum <= 0 or age_every <= 0:
        raise ValueError("quantum and age_every must be > 0")
    if not processes:
        raise ValueError("Process list cannot be empty.")

    ordered = sorted(processes, key=lambda p: (p["arrival"], p["pid"]))
    remaining = {p["pid"]: p["burst"] for p in ordered}
    eff_prio = {p["pid"]: p.get("priority", 0) for p in ordered}
    wait_streak = {p["pid"]: 0 for p in ordered}
    first_run: Dict[str, int] = {}
    completion: Dict[str, int] = {}
    ready: List[dict] = []
    timeline: List[Tuple[int, str]] = []

    t = 0
    idx = 0
    n = len(ordered)

    while len(completion) < n:
        while idx < n and ordered[idx]["arrival"] <= t:
            ready.append(ordered[idx])
            idx += 1

        if not ready:
            timeline.append((t, "IDLE"))
            t += 1
            continue

        ready.sort(key=lambda p: (eff_prio[p["pid"]], p["arrival"], p["pid"]))
        cur = ready[0]
        pid = cur["pid"]
        if pid not in first_run:
            first_run[pid] = t

        slice_len = min(quantum, remaining[pid])
        for _ in range(slice_len):
            timeline.append((t, pid))
            for other in ready:
                opid = other["pid"]
                if opid != pid:
                    wait_streak[opid] += 1
                    if wait_streak[opid] >= age_every:
                        eff_prio[opid] = max(0, eff_prio[opid] - 1)
                        wait_streak[opid] = 0
            wait_streak[pid] = 0
            t += 1
            remaining[pid] -= 1
            while idx < n and ordered[idx]["arrival"] <= t:
                ready.append(ordered[idx])
                idx += 1

        if remaining[pid] == 0:
            completion[pid] = t
            ready = [p for p in ready if p["pid"] != pid]

    rows = []
    for p in ordered:
        pid = p["pid"]
        tat = completion[pid] - p["arrival"]
        wt = tat - p["burst"]
        rt = first_run[pid] - p["arrival"]
        rows.append(
            {
                "pid": pid,
                "arrival": p["arrival"],
                "burst": p["burst"],
                "priority": p.get("priority", 0),
                "start": first_run[pid],
                "completion": completion[pid],
                "turnaround": tat,
                "waiting": wt,
                "response": rt,
            }
        )
    return _coalesce_timeline(timeline), rows


# ---------------------------------------------------------------------------
# Integrated SimulationResult Implementations (Modules 1, 2, 3 & GUI)
# ---------------------------------------------------------------------------

def _validate_inputs(processes: Sequence[Process], context_switch_cost: int) -> None:
    if not processes:
        raise ValueError("Process list cannot be empty.")
    if context_switch_cost < 0:
        raise ValueError("context_switch_cost must be >= 0.")


def round_robin(
    processes: Sequence[Union[Process, dict]],
    quantum: int = 2,
    context_switch_cost: int = 0,
) -> Union[SimulationResult, Tuple[List[Tuple[int, str]], List[dict]]]:
    """Round Robin scheduling supporting both Process objects and legacy dicts."""
    if processes and isinstance(processes[0], dict):
        return _rr_dict(processes, quantum=quantum)  # type: ignore[arg-type]

    if quantum <= 0:
        raise ValueError("Quantum must be greater than 0.")
    proc_list: List[Process] = list(processes)  # type: ignore[arg-type]
    _validate_inputs(proc_list, context_switch_cost)

    ordered = sorted(proc_list, key=lambda p: (p.arrival_time, p.pid))
    remaining = {p.pid: p.burst_time for p in ordered}
    first_start: Dict[str, int] = {}
    completion: Dict[str, int] = {}

    ready: deque[Process] = deque()
    gantt: List[GanttSegment] = []
    steps: List[StepEvent] = []

    t = 0
    idx = 0
    n = len(ordered)
    last_pid: Optional[str] = None
    context_switches = 0

    while len(completion) < n:
        while idx < n and ordered[idx].arrival_time <= t:
            ready.append(ordered[idx])
            idx += 1

        if not ready:
            next_arrival = ordered[idx].arrival_time
            while t < next_arrival:
                gantt.append(GanttSegment(label="IDLE", start_time=t, end_time=t + 1, is_idle=True))
                steps.append(StepEvent(time=t, running="IDLE", ready_queue=[], note="CPU idle"))
                t += 1
            continue

        cur = ready.popleft()
        pid = cur.pid

        if last_pid is not None and last_pid != pid:
            context_switches += 1
            for _ in range(context_switch_cost):
                gantt.append(
                    GanttSegment(label="CS", start_time=t, end_time=t + 1, is_context_switch=True)
                )
                steps.append(
                    StepEvent(
                        time=t,
                        running="CS",
                        ready_queue=[pid] + [p.pid for p in ready],
                        note=f"Context switch {last_pid} -> {pid}",
                    )
                )
                t += 1
                while idx < n and ordered[idx].arrival_time <= t:
                    ready.append(ordered[idx])
                    idx += 1

        if pid not in first_start:
            first_start[pid] = t

        slice_len = min(quantum, remaining[pid])
        for tick in range(slice_len):
            gantt.append(GanttSegment(label=pid, start_time=t, end_time=t + 1))
            steps.append(
                StepEvent(
                    time=t,
                    running=pid,
                    ready_queue=[p.pid for p in ready],
                    note=f"RR slice {tick + 1}/{slice_len} (rem={remaining[pid] - 1})",
                )
            )
            t += 1
            remaining[pid] -= 1
            while idx < n and ordered[idx].arrival_time <= t:
                ready.append(ordered[idx])
                idx += 1

        last_pid = pid
        if remaining[pid] > 0:
            ready.append(cur)
        else:
            completion[pid] = t

    return build_simulation_result(
        algorithm_name=f"Round Robin (Q={quantum})",
        owner=OWNER,
        processes=proc_list,
        gantt_segments=gantt,
        steps=steps,
        first_start_times=first_start,
        completion_times=completion,
        context_switches=context_switches,
        context_switch_cost=context_switch_cost,
        parameters={"quantum": quantum, "context_switch_cost": context_switch_cost},
    )


def priority_aging(
    processes: Sequence[Union[Process, dict]],
    quantum: int = 1,
    age_every: Optional[int] = None,
    aging_interval: int = 3,
    aging_step: int = 1,
    preemptive: bool = True,
    context_switch_cost: int = 0,
) -> Union[SimulationResult, Tuple[List[Tuple[int, str]], List[dict]]]:
    """Priority scheduling with aging (lower numeric priority = higher priority)."""
    interval = age_every if age_every is not None else aging_interval
    if processes and isinstance(processes[0], dict):
        return _priority_dict(processes, quantum=quantum, age_every=interval)  # type: ignore[arg-type]

    if interval <= 0 or aging_step <= 0:
        raise ValueError("aging_interval and aging_step must be > 0.")
    proc_list: List[Process] = list(processes)  # type: ignore[arg-type]
    _validate_inputs(proc_list, context_switch_cost)

    ordered = sorted(proc_list, key=lambda p: (p.arrival_time, p.pid))
    remaining = {p.pid: p.burst_time for p in ordered}
    eff_prio = {p.pid: p.priority for p in ordered}
    wait_streak = {p.pid: 0 for p in ordered}
    first_start: Dict[str, int] = {}
    completion: Dict[str, int] = {}

    ready: List[Process] = []
    gantt: List[GanttSegment] = []
    steps: List[StepEvent] = []

    t = 0
    idx = 0
    n = len(ordered)
    current_proc: Optional[Process] = None
    last_pid: Optional[str] = None
    context_switches = 0

    while len(completion) < n:
        while idx < n and ordered[idx].arrival_time <= t:
            ready.append(ordered[idx])
            idx += 1

        if not ready:
            gantt.append(GanttSegment(label="IDLE", start_time=t, end_time=t + 1, is_idle=True))
            steps.append(StepEvent(time=t, running="IDLE", ready_queue=[], note="CPU idle"))
            t += 1
            continue

        ready.sort(key=lambda p: (eff_prio[p.pid], p.arrival_time, p.pid))
        if not preemptive and current_proc is not None and remaining[current_proc.pid] > 0:
            chosen = current_proc
        else:
            chosen = ready[0]

        pid = chosen.pid
        if last_pid is not None and last_pid != pid:
            context_switches += 1
            for _ in range(context_switch_cost):
                gantt.append(
                    GanttSegment(label="CS", start_time=t, end_time=t + 1, is_context_switch=True)
                )
                steps.append(
                    StepEvent(
                        time=t,
                        running="CS",
                        ready_queue=[p.pid for p in ready],
                        note=f"Context switch {last_pid} -> {pid}",
                    )
                )
                t += 1
                while idx < n and ordered[idx].arrival_time <= t:
                    ready.append(ordered[idx])
                    idx += 1

        if pid not in first_start:
            first_start[pid] = t

        current_proc = chosen
        gantt.append(GanttSegment(label=pid, start_time=t, end_time=t + 1))

        aged_notes: List[str] = []
        for other in ready:
            opid = other.pid
            if opid != pid:
                wait_streak[opid] += 1
                if wait_streak[opid] >= interval:
                    old_p = eff_prio[opid]
                    eff_prio[opid] = max(0, old_p - aging_step)
                    wait_streak[opid] = 0
                    if eff_prio[opid] != old_p:
                        aged_notes.append(f"{opid}:{old_p}->{eff_prio[opid]}")
        wait_streak[pid] = 0

        note = f"Priority={eff_prio[pid]} (rem={remaining[pid] - 1})"
        if aged_notes:
            note += f" | Aged: {', '.join(aged_notes)}"

        steps.append(
            StepEvent(
                time=t,
                running=pid,
                ready_queue=[f"{p.pid}(p={eff_prio[p.pid]})" for p in ready if p.pid != pid],
                note=note,
            )
        )

        t += 1
        remaining[pid] -= 1
        last_pid = pid

        if remaining[pid] == 0:
            completion[pid] = t
            ready = [p for p in ready if p.pid != pid]
            current_proc = None

    mode_label = "Preemptive" if preemptive else "Non-Preemptive"
    return build_simulation_result(
        algorithm_name=f"Priority + Aging ({mode_label})",
        owner=OWNER,
        processes=proc_list,
        gantt_segments=gantt,
        steps=steps,
        first_start_times=first_start,
        completion_times=completion,
        context_switches=context_switches,
        context_switch_cost=context_switch_cost,
        parameters={
            "aging_interval": interval,
            "aging_step": aging_step,
            "preemptive": preemptive,
            "context_switch_cost": context_switch_cost,
        },
    )