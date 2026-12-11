"""
 module1-core-components
Comparison & Reporting Engine
Project: OS200 CPU Scheduling Simulator (Option 1)
Repository Initiator: Nelson Joseph (ID: 225IT01000181)

Runs Module 1 (FCFS, SJF, SRTF) out of the box and automatically discovers
Module 2 and Module 3 once teammates merge their branches via Pull Requests.

Unified Comparison & Reporting Engine
Project: OS200 CPU Scheduling Simulator (Option 1)
Shared Integration Module - Combines Modules 1, 2, and 3:
  - Module 1: Nelson Joseph (225IT01000181)
  - Module 2: Livingstone Emmanuel (225IT02000181)
  - Module 3: Kusi Paul (225IT02000109)
main
"""

from __future__ import annotations

from dataclasses import dataclass
 module1-core-components
from typing import List, Tuple

from models import Process, SimulationResult
from module1_fcfs_sjf import fcfs, sjf, srtf

from typing import Dict, List, Sequence, Tuple

from models import Process, SimulationResult
from module1_fcfs_sjf import fcfs, sjf, srtf
from module2_rr_priority_aging import priority_with_aging, round_robin
from module3_mlfq_context_switch import analyze_context_switch_impact, mlfq
main


@dataclass
class SimulationConfig:
module1-core-components
    """Live-configurable simulation parameters."""

    tie_break: str = "arrival_pid"
    context_switch_cost: int = 0
    # Optional parameters used once Module 2 & Module 3 are merged

    """Live-configurable parameters across all three modules."""

 main
    quantum: int = 2
    aging_interval: int = 3
    aging_step: int = 1
    priority_preemptive: bool = True
    mlfq_quanta: Tuple[int, ...] = (2, 4, 8)
    mlfq_boost_interval: int = 20
 module1-core-components

    context_switch_cost: int = 0
 main


def run_all_algorithms(
    processes: List[Process],
    config: SimulationConfig | None = None,
) -> List[SimulationResult]:
 module1-core-components
    """Run Module 1 algorithms (and Module 2/3 if present in the repo)."""
    cfg = config or SimulationConfig()
    results: List[SimulationResult] = [
        fcfs(processes, tie_break=cfg.tie_break, context_switch_cost=cfg.context_switch_cost),
        sjf(processes, tie_break=cfg.tie_break, context_switch_cost=cfg.context_switch_cost),
        srtf(processes, tie_break=cfg.tie_break, context_switch_cost=cfg.context_switch_cost),
    ]

    # Extension hook for Module 2 (Livingstone Emmanuel)
    try:
        from module2_rr_priority_aging import priority_with_aging, round_robin

        results.append(
            round_robin(
                processes,
                quantum=cfg.quantum,
                context_switch_cost=cfg.context_switch_cost,
            )
        )
        results.append(
            priority_with_aging(
                processes,
                aging_interval=cfg.aging_interval,
                aging_step=cfg.aging_step,
                preemptive=cfg.priority_preemptive,
                context_switch_cost=cfg.context_switch_cost,
            )
        )
    except ImportError:
        pass

    # Extension hook for Module 3 (Kusi Paul)
    try:
        from module3_mlfq_context_switch import mlfq

        results.append(
            mlfq(
                processes,
                queue_quanta=cfg.mlfq_quanta,
                boost_interval=cfg.mlfq_boost_interval,
                context_switch_cost=cfg.context_switch_cost,
            )
        )
    except ImportError:
        pass

    return results

    """Run all 6 algorithms across Modules 1, 2, and 3 on the same input."""
    cfg = config or SimulationConfig()
    cs = cfg.context_switch_cost

    return [
        fcfs(processes, context_switch_cost=cs),
        sjf(processes, context_switch_cost=cs),
        srtf(processes, context_switch_cost=cs),
        round_robin(processes, quantum=cfg.quantum, context_switch_cost=cs),
        priority_with_aging(
            processes,
            aging_interval=cfg.aging_interval,
            aging_step=cfg.aging_step,
            preemptive=cfg.priority_preemptive,
            context_switch_cost=cs,
        ),
        mlfq(
            processes,
            queue_quanta=cfg.mlfq_quanta,
            boost_interval=cfg.mlfq_boost_interval,
            context_switch_cost=cs,
        ),
    ]


def run_cs_comparison(
    processes: List[Process],
    config: SimulationConfig,
    cs_costs: Sequence[int] = (0, 1, 2, 3),
) -> List[Dict[str, object]]:
    """Use Module 3's analyzer to compare context-switch overhead across all algorithms."""
    schedulers = {
        "FCFS": lambda procs, cs: fcfs(procs, context_switch_cost=cs),
        "SJF": lambda procs, cs: sjf(procs, context_switch_cost=cs),
        "SRTF": lambda procs, cs: srtf(procs, context_switch_cost=cs),
        f"RR(Q={config.quantum})": lambda procs, cs: round_robin(
            procs, quantum=config.quantum, context_switch_cost=cs
        ),
        f"Priority+Aging(int={config.aging_interval})": lambda procs, cs: priority_with_aging(
            procs,
            aging_interval=config.aging_interval,
            aging_step=config.aging_step,
            preemptive=config.priority_preemptive,
            context_switch_cost=cs,
        ),
        "MLFQ": lambda procs, cs: mlfq(
            procs,
            queue_quanta=config.mlfq_quanta,
            boost_interval=config.mlfq_boost_interval,
            context_switch_cost=cs,
        ),
    }
    return analyze_context_switch_impact(processes, schedulers, cs_costs=cs_costs)
 main


def format_gantt_chart(result: SimulationResult) -> str:
    """Format a readable ASCII Gantt chart with time markers."""
    blocks: List[str] = []
    markers: List[str] = []
    for seg in result.gantt_chart:
        tag = (
            f"{seg.label}(Q{seg.queue_level})"
            if seg.queue_level is not None
            else seg.label
        )
        width = max(len(tag) + 2, 5)
        blocks.append(f"|{tag.center(width)}")
        markers.append(f"{str(seg.start_time):<{width + 1}}")
    if not blocks:
        return "(empty)"
    bar = "".join(blocks) + "|"
    timeline = "".join(markers) + str(result.gantt_chart[-1].end_time)
    return f"{bar}\n{timeline}"


def format_process_table(result: SimulationResult) -> str:
    """Format per-process metrics for a single SimulationResult."""
    header = (
        f"{'PID':<6} {'AT':>4} {'BT':>4} {'PR':>4} {'ST':>4} "
        f"{'CT':>4} {'TAT':>5} {'WT':>5} {'RT':>5}"
    )
    lines = [header, "-" * len(header)]
    for r in result.process_results:
        lines.append(
            f"{r.pid:<6} {r.arrival_time:>4} {r.burst_time:>4} {r.priority:>4} "
            f"{r.start_time:>4} {r.completion_time:>4} {r.turnaround_time:>5} "
            f"{r.waiting_time:>5} {r.response_time:>5}"
        )
    return "\n".join(lines)


def format_step_trace(result: SimulationResult, max_steps: int | None = None) -> str:
    """Format step-by-step execution events for a single SimulationResult."""
    steps = result.steps if max_steps is None else result.steps[:max_steps]
    lines = [f"{'Time':>5} | {'CPU':<8} | {'Ready Queue':<28} | Note", "-" * 85]
    for ev in steps:
        rq = ", ".join(ev.ready_queue) if ev.ready_queue else "-"
        if len(rq) > 28:
            rq = rq[:25] + "..."
        lines.append(f"{ev.time:>5} | {ev.running:<8} | {rq:<28} | {ev.note}")
    if max_steps is not None and len(result.steps) > max_steps:
        lines.append(f"... ({len(result.steps) - max_steps} more steps)")
    return "\n".join(lines)


def format_comparison_table(results: List[SimulationResult]) -> str:
 module1-core-components
    """Format one unified comparison table for all active algorithms."""
    header = (
        f"{'Algorithm':<26} {'Avg WT':>8} {'Avg TAT':>8} {'Avg RT':>8} "

    """Format one unified comparison table for all algorithms."""
    header = (
        f"{'Algorithm':<38} {'Avg WT':>8} {'Avg TAT':>8} {'Avg RT':>8} "
 main
        f"{'CPU %':>7} {'Thru':>7} {'Span':>6} {'CS':>4} {'CST':>5}"
    )
    sep = "=" * len(header)
    lines = [sep, header, "-" * len(header)]
    for res in results:
        lines.append(
 module1-core-components
            f"{res.algorithm_name:<26} "

            f"{res.algorithm_name:<38} "
 main
            f"{res.avg_waiting_time:>8.2f} "
            f"{res.avg_turnaround_time:>8.2f} "
            f"{res.avg_response_time:>8.2f} "
            f"{res.cpu_utilization:>6.1f}% "
            f"{res.throughput:>7.3f} "
            f"{res.makespan:>6} "
            f"{res.context_switches:>4} "
            f"{res.context_switch_time:>5}"
        )
    lines.append(sep)

    if results:
        best_wt = min(results, key=lambda r: r.avg_waiting_time)
        best_tat = min(results, key=lambda r: r.avg_turnaround_time)
        best_rt = min(results, key=lambda r: r.avg_response_time)
module1-core-components
        lines.append(
            f"Best: Lowest Avg WT = {best_wt.algorithm_name} ({best_wt.avg_waiting_time:.2f}) | "
            f"Lowest Avg TAT = {best_tat.algorithm_name} ({best_tat.avg_turnaround_time:.2f}) | "
            f"Lowest Avg RT = {best_rt.algorithm_name} ({best_rt.avg_response_time:.2f})"

        fewest_cs = min(results, key=lambda r: r.context_switches)
        lines.append(
            f"Highlights: Lowest Avg WT = {best_wt.algorithm_name} ({best_wt.avg_waiting_time:.2f}) | "
            f"Lowest Avg TAT = {best_tat.algorithm_name} ({best_tat.avg_turnaround_time:.2f})"
        )
        lines.append(
            f"            Lowest Avg RT = {best_rt.algorithm_name} ({best_rt.avg_response_time:.2f}) | "
            f"Fewest CS = {fewest_cs.algorithm_name} ({fewest_cs.context_switches})"
 main
        )
    return "\n".join(lines)
