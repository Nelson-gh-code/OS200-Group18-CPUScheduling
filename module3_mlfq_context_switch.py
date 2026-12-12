"""
Module 3: Multi-Level Feedback Queue (MLFQ) and Context-Switch Cost
Owner: Opoku Paul Kusi (225IT02000109)
AI use: written with help from Claude (AI assistant).
"""

from collections import deque

QUANTA = (2, 4, 8)  # turn length for Q0, Q1, Q2


def simple_mlfq(processes, quanta=QUANTA, cs_cost=0, boost_interval=None):
    """
    processes is a dictionary: {pid: (arrival_time, burst_time)}.
    Returns a list of (pid, start, end, queue_level).
    """
    queues = [deque() for _ in quanta]
    waiting = sorted(processes, key=lambda p: processes[p][0])  # not arrived yet
    remaining = {pid: burst for pid, (_, burst) in processes.items()}
    used = {pid: 0 for pid in processes}  # time used in the current turn
    timeline = []
    time = 0
    current, level, last_pid = None, 0, None
    next_boost = boost_interval

    while any(remaining.values()):
        # new arrivals join the top queue
        while waiting and processes[waiting[0]][0] <= time:
            queues[0].append(waiting.pop(0))

        # priority boost: every boost_interval, everyone goes back to Q0
        if boost_interval and time >= next_boost:
            if current:
                queues[level].appendleft(current)
                current = None
            for q in queues[1:]:
                queues[0].extend(q)
                q.clear()
            used = {pid: 0 for pid in processes}
            next_boost += boost_interval

        # a process in a higher queue interrupts the running one
        if current and any(queues[:level]):
            queues[level].appendleft(current)
            current = None

        if current is None:
            if not any(queues):
                time += 1  # CPU is idle
                continue
            level = next(i for i, q in enumerate(queues) if q)
            current = queues[level].popleft()
            if last_pid is not None and last_pid != current:
                time += cs_cost
            last_pid = current

        # run for one time unit
        last = timeline[-1] if timeline else None
        if last and (last[0], last[2], last[3]) == (current, time, level):
            timeline[-1] = (current, last[1], time + 1, level)
        else:
            timeline.append((current, time, time + 1, level))
        time += 1
        remaining[current] -= 1
        used[current] += 1

        if remaining[current] == 0:
            current = None
        elif used[current] == quanta[level]:
            # used the whole turn: move down one queue
            used[current] = 0
            queues[min(level + 1, len(quanta) - 1)].append(current)
            current = None

    return timeline


if __name__ == "__main__":
    sample = {"P1": (0, 9), "P2": (3, 3)}  # (arrival, burst)
    for pid, start, end, level in simple_mlfq(sample, boost_interval=6):
        print(f"{start:>2} to {end:<2}  {pid}  (Q{level})")