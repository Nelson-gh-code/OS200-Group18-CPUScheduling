"""
Module 3: Multi-Level Feedback Queue (MLFQ) and Context-Switch Cost
Owner: Opoku Paul Kusi (225IT02000109)
Project: OS200 CPU Scheduling Simulator (Option 1)
AI use: written with help from Claude (AI assistant).

Rules:
  1. Every new process joins the top queue (Q0).
  2. The CPU always runs the first process of the highest non-empty queue.
  3. A process that uses its whole turn (quantum) and is not finished moves
     down one queue. The last queue is round robin.
  4. A process arriving in a higher queue interrupts the running one.
  5. Every boost_interval time units, all processes go back to Q0.
  6. Switching to a different process costs context_switch_cost time units.
"""

from __future__ import annotations

from collections import deque
from typing import Callable, Dict, List, Optional, Sequence

from models import (
    GanttSegment,
    Process,
    SimulationResult,
    StepEvent,
    build_simulation_result,
)

MODULE_OWNER = "Opoku Paul Kusi (225IT02000109)"


def mlfq(
    processes: List[Process],
    queue_quanta: Sequence[int] = (2, 4, 8),
    boost_interval: Optional[int] = 20,
    context_switch_cost: int = 0,
) -> SimulationResult:
    """Run MLFQ on the process list and return the shared SimulationResult."""
    if context_switch_cost < 0:
        raise ValueError("context_switch_cost must be >= 0.")
    if not processes:
        raise ValueError("Process list cannot be empty.")
    if not queue_quanta or any(q <= 0 for q in queue_quanta):
        raise ValueError("queue_quanta must be positive integers.")

    quanta = tuple(queue_quanta)
    queues = [deque() for _ in quanta]
    waiting = sorted(processes, key=lambda p: (p.arrival_time, p.pid))
    remaining = {p.pid: p.burst_time for p in processes}
    used = {p.pid: 0 for p in processes}  # time used in the current turn

    gantt: List[GanttSegment] = []
    steps: List[StepEvent] = []
    first_start: Dict[str, int] = {}
    completion: Dict[str, int] = {}

    time = 0
    current: Optional[str] = None
    level = 0
    last_pid: Optional[str] = None
    context_switches = 0
    next_boost = boost_interval if boost_interval else None

    def ready_names() -> List[str]:
        return [pid for q in queues for pid in q]

    while len(completion) < len(processes):
        # new arrivals join the top queue
        while waiting and waiting[0].arrival_time <= time:
            queues[0].append(waiting.pop(0).pid)

        # priority boost: everyone goes back to Q0
        if next_boost is not None and time >= next_boost:
            if current:
                queues[level].appendleft(current)
                current = None
            for q in queues[1:]:
                queues[0].extend(q)
                q.clear()
            used = {pid: 0 for pid in used}
            steps.append(StepEvent(time, "-", ready_names(), "Priority boost: all processes back to Q0."))
            while next_boost <= time:
                next_boost += boost_interval

        # a process in a higher queue interrupts the running one
        if current and any(queues[:level]):
            queues[level].appendleft(current)
            steps.append(StepEvent(time, "-", ready_names(), f"{current} interrupted by a higher queue."))
            current = None

        if current is None:
            if not any(queues):  # CPU is idle until the next arrival
                next_arrival = waiting[0].arrival_time
                gantt.append(GanttSegment("IDLE", time, next_arrival, is_idle=True))
                steps.append(StepEvent(time, "IDLE", [], f"CPU idle until t={next_arrival}."))
                time = next_arrival
                continue
            level = next(i for i, q in enumerate(queues) if q)
            current = queues[level].popleft()
            if last_pid is not None and last_pid != current:
                context_switches += 1
                if context_switch_cost > 0:
                    gantt.append(
                        GanttSegment("CS", time, time + context_switch_cost, is_context_switch=True)
                    )
                    steps.append(
                        StepEvent(time, "CS", ready_names(), f"Context switch {last_pid} -> {current}.")
                    )
                    time += context_switch_cost
            last_pid = current
            first_start.setdefault(current, time)
            steps.append(
                StepEvent(time, current, ready_names(), f"{current} runs from Q{level} (quantum {quanta[level]}).")
            )

        # run for one time unit
        gantt.append(GanttSegment(current, time, time + 1, queue_level=level))
        time += 1
        remaining[current] -= 1
        used[current] += 1

        if remaining[current] == 0:
            completion[current] = time
            used[current] = 0
            steps.append(StepEvent(time, current, ready_names(), f"{current} finished at t={time}."))
            current = None
        elif used[current] == quanta[level]:
            used[current] = 0
            lower = min(level + 1, len(quanta) - 1)
            queues[lower].append(current)
            steps.append(StepEvent(time, current, ready_names(), f"{current} used its turn, moves to Q{lower}."))
            current = None

    return build_simulation_result(
        algorithm_name="MLFQ",
        owner=MODULE_OWNER,
        processes=processes,
        gantt_segments=gantt,
        steps=steps,
        first_start_times=first_start,
        completion_times=completion,
        context_switches=context_switches,
        context_switch_cost=context_switch_cost,
        parameters={
            "queue_quanta": list(quanta),
            "boost_interval": boost_interval,
            "context_switch_cost": context_switch_cost,
        },
    )


def analyze_context_switch_impact(
    processes: List[Process],
    schedulers: Dict[str, Callable[[List[Process], int], SimulationResult]],
    cs_costs: Sequence[int] = (0, 1, 2, 3),
) -> List[Dict[str, object]]:
    """Run every scheduler at every context-switch cost and collect the overhead."""
    rows: List[Dict[str, object]] = []
    for name, run in schedulers.items():
        for cost in cs_costs:
            res = run(processes, cost)
            rows.append(
                {
                    "algorithm": name,
                    "cs_cost": cost,
                    "context_switches": res.context_switches,
                    "cs_overhead_time": res.context_switch_time,
                    "makespan": res.makespan,
                    "avg_waiting_time": res.avg_waiting_time,
                }
            )
    return rows

def _print_report(processes, quanta, boost, cs_cost) -> None:
    res = mlfq(processes, quanta, boost, cs_cost)
    print(f"\nMLFQ | quanta={list(quanta)} boost={boost} context-switch cost={cs_cost}")
    print("Gantt: " + " | ".join(
        f"{s.label}[{s.start_time}-{s.end_time}]" + (f"(Q{s.queue_level})" if s.queue_level is not None else "")
        for s in res.gantt_chart))
    print(f"{'PID':<5}{'AT':>4}{'BT':>4}{'CT':>5}{'TAT':>5}{'WT':>5}{'RT':>5}")
    for r in res.process_results:
        print(f"{r.pid:<5}{r.arrival_time:>4}{r.burst_time:>4}{r.completion_time:>5}"
              f"{r.turnaround_time:>5}{r.waiting_time:>5}{r.response_time:>5}")
    print(f"Avg WT={res.avg_waiting_time:.2f}  Avg TAT={res.avg_turnaround_time:.2f}  "
          f"Avg RT={res.avg_response_time:.2f}  CPU={res.cpu_utilization:.1f}%  "
          f"switches={res.context_switches}  switch time={res.context_switch_time}  end={res.makespan}")


def main() -> None:
    import argparse
    from pathlib import Path

    from input_loader import load_processes

    parser = argparse.ArgumentParser(description="Module 3: MLFQ and context-switch cost")
    parser.add_argument("--input", type=Path,
                        default=Path(__file__).resolve().parent / "inputs" / "basic_processes.csv")
    parser.add_argument("--quanta", default="2,4,8", help="turn length of each queue, e.g. 2,4,8")
    parser.add_argument("--boost", type=int, default=20, help="priority boost interval (0 = off)")
    parser.add_argument("--cs-cost", type=int, default=0, help="context-switch cost")
    args = parser.parse_args()

    processes, _ = load_processes(args.input)
    quanta = tuple(int(x) for x in args.quanta.split(",") if x.strip())
    _print_report(processes, quanta, args.boost or None, args.cs_cost)

    print("\nContext-switch cost sensitivity")
    print(f"{'cost':>5}{'switches':>10}{'switch time':>13}{'end':>6}{'Avg WT':>9}")
    rows = analyze_context_switch_impact(
        processes, {"MLFQ": lambda p, c: mlfq(p, quanta, args.boost or None, c)}, (0, 1, 2, 3))
    for r in rows:
        print(f"{r['cs_cost']:>5}{r['context_switches']:>10}{r['cs_overhead_time']:>13}"
              f"{r['makespan']:>6}{r['avg_waiting_time']:>9.2f}")


if __name__ == "__main__":
    main()