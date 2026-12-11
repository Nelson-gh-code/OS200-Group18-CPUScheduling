# Module 2: Round Robin & Preemptive Priority Scheduling with Aging
# Owner: Livingstone Emmanuel (225IT02000181) - Module 2 (Round Robin with configurable quantum)
from collections import deque


def round_robin(processes, quantum=2):
    """
    processes: list of dicts or objects with pid, arrival, burst
               Example: [{"pid": "P1", "arrival": 0, "burst": 5}, ...]
    quantum: time slice (int > 0)
    Returns: (timeline, metrics)
    """
    if quantum <= 0:
        raise ValueError("Quantum must be greater than 0")

    # Sort by arrival time so processes enter in arrival order
    ordered = sorted(
        processes,
        key=lambda p: (
            p["arrival"] if isinstance(p, dict) else p.arrival,
            p["pid"] if isinstance(p, dict) else p.pid,
        ),
    )

    def get_pid(p):
        return p["pid"] if isinstance(p, dict) else p.pid

    def get_arrival(p):
        return p["arrival"] if isinstance(p, dict) else p.arrival

    def get_burst(p):
        return p["burst"] if isinstance(p, dict) else p.burst

    remaining = {get_pid(p): get_burst(p) for p in ordered}
    first_run = {}
    finish = {}
    timeline = []
    ready = deque()

    time = 0
    idx = 0
    n = len(ordered)

    def admit_arrivals():
        nonlocal idx
        while idx < n and get_arrival(ordered[idx]) <= time:
            ready.append(ordered[idx])
            idx += 1

    admit_arrivals()

    while len(finish) < n:
        if not ready:
            next_t = get_arrival(ordered[idx])
            timeline.append(("IDLE", time, next_t))
            time = next_t
            admit_arrivals()
            continue

        proc = ready.popleft()
        pid = get_pid(proc)

        if pid not in first_run:
            first_run[pid] = time

        run_for = min(quantum, remaining[pid])
        start = time
        end = time + run_for

        # Merge with previous slice if same PID continues immediately
        if timeline and timeline[-1][0] == pid and timeline[-1][2] == start:
            timeline[-1] = (pid, timeline[-1][1], end)
        else:
            timeline.append((pid, start, end))

        time = end
        remaining[pid] -= run_for

        # Admit newly arrived processes before re-queueing preempted one
        admit_arrivals()

        if remaining[pid] > 0:
            ready.append(proc)
        else:
            finish[pid] = time

    results = []
    for p in ordered:
        pid = get_pid(p)
        arrival = get_arrival(p)
        burst = get_burst(p)
        tat = finish[pid] - arrival
        wt = tat - burst
        rt = first_run[pid] - arrival
        results.append({
            "pid": pid,
            "arrival": arrival,
            "burst": burst,
            "finish": finish[pid],
            "turnaround": tat,
            "waiting": wt,
            "response": rt,
        })

    return timeline, results


def priority_aging(processes, quantum=1, age_every=3):
    """
    Preemptive priority scheduling with aging (lower priority number = higher priority).
    Every `age_every` ticks a ready process waits without running, its priority improves by 1 (min 0).
    Returns: (timeline, metrics)
    """
    if quantum <= 0 or age_every <= 0:
        raise ValueError("quantum and age_every must be greater than 0")

    def get_pid(p):
        return p["pid"] if isinstance(p, dict) else p.pid

    def get_arrival(p):
        return p["arrival"] if isinstance(p, dict) else p.arrival

    def get_burst(p):
        return p["burst"] if isinstance(p, dict) else p.burst

    def get_priority(p):
        return p["priority"] if isinstance(p, dict) else p.get("priority", 0)

    ordered = sorted(processes, key=lambda p: (get_arrival(p), get_pid(p)))
    n = len(ordered)
    remaining = {get_pid(p): get_burst(p) for p in ordered}
    eff_prio = {get_pid(p): get_priority(p) for p in ordered}
    wait_streak = {get_pid(p): 0 for p in ordered}
    first_run = {}
    finish = {}
    timeline = []
    ready = []

    time = 0
    idx = 0

    while len(finish) < n:
        while idx < n and get_arrival(ordered[idx]) <= time:
            ready.append(ordered[idx])
            idx += 1

        if not ready:
            next_t = get_arrival(ordered[idx])
            timeline.append(("IDLE", time, next_t))
            time = next_t
            continue

        current = min(
            ready,
            key=lambda p: (eff_prio[get_pid(p)], get_arrival(p), get_pid(p)),
        )
        pid = get_pid(current)

        if pid not in first_run:
            first_run[pid] = time

        run_for = min(quantum, remaining[pid])
        start = time
        end = time + run_for

        if timeline and timeline[-1][0] == pid and timeline[-1][2] == start:
            timeline[-1] = (pid, timeline[-1][1], end)
        else:
            timeline.append((pid, start, end))

        remaining[pid] -= run_for
        wait_streak[pid] = 0

        for p in ready:
            other_pid = get_pid(p)
            if other_pid != pid:
                wait_streak[other_pid] += run_for
                while wait_streak[other_pid] >= age_every:
                    eff_prio[other_pid] = max(0, eff_prio[other_pid] - 1)
                    wait_streak[other_pid] -= age_every

        time = end

        if remaining[pid] == 0:
            finish[pid] = time
            ready = [p for p in ready if get_pid(p) != pid]

    results = []
    for p in ordered:
        pid = get_pid(p)
        arrival = get_arrival(p)
        burst = get_burst(p)
        tat = finish[pid] - arrival
        wt = tat - burst
        rt = first_run[pid] - arrival
        results.append({
            "pid": pid,
            "arrival": arrival,
            "burst": burst,
            "priority": get_priority(p),
            "effective_priority": eff_prio[pid],
            "finish": finish[pid],
            "turnaround": tat,
            "waiting": wt,
            "response": rt,
        })

    return timeline, results


if __name__ == "__main__":
    sample = [
        {"pid": "P1", "arrival": 0, "burst": 5, "priority": 3},
        {"pid": "P2", "arrival": 1, "burst": 3, "priority": 1},
        {"pid": "P3", "arrival": 2, "burst": 1, "priority": 4},
    ]
    rr_tl, rr_rows = round_robin(sample, quantum=2)
    print("RR Gantt:", rr_tl)
    for r in rr_rows:
        print("RR:", r)

    pa_tl, pa_rows = priority_aging(sample, quantum=1, age_every=2)
    print("Priority+Aging Gantt:", pa_tl)
    for r in pa_rows:
        print("PA:", r)