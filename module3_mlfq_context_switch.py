"""
Module 3: Multi-Level Feedback Queue (MLFQ) and Context-Switch Cost
Owner: Opoku Paul Kusi (225IT02000109)
AI use: written with help from Claude (AI assistant).
"""

from collections import deque

QUANTA = (2, 4, 8)  # turn length for Q0, Q1, Q2


def simple_mlfq(bursts, quanta=QUANTA, cs_cost=0):
    """
    First version: all processes arrive at time 0.
    bursts is a dictionary such as {"P1": 9, "P2": 3}.
    Returns a list of (pid, start, end, queue_level).
    """
    queues = [deque() for _ in quanta]
    for pid in bursts:
        queues[0].append(pid)  # everyone starts in the top queue

    remaining = dict(bursts)
    timeline = []
    time = 0
    last_pid = None

    while any(queues):
        # pick the highest queue that has a process waiting
        level = next(i for i, q in enumerate(queues) if q)
        pid = queues[level].popleft()
        if last_pid is not None and last_pid != pid:
            time += cs_cost
        last_pid = pid

        run = min(quanta[level], remaining[pid])
        timeline.append((pid, time, time + run, level))
        time += run
        remaining[pid] -= run

        if remaining[pid] > 0:
            # used the whole turn and not finished: move down one queue
            lower = min(level + 1, len(quanta) - 1)
            queues[lower].append(pid)

    return timeline


if __name__ == "__main__":
    for pid, start, end, level in simple_mlfq({"P1": 9, "P2": 3}, cs_cost=1):
        print(f"{start:>2} to {end:<2}  {pid}  (Q{level})")