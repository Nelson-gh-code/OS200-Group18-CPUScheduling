"""
Main Entry Point for OS200 CPU Scheduling Simulator (Option 1)
Group Members:
  - Nelson Joseph (225IT01000181) - Module 1: FCFS & SJF / SRTF
  - Livingstone Emmanuel (225IT02000181) - Module 2: Round Robin & Priority with Aging
  - Kusi Paul (225IT02000109) - Module 3: MLFQ & Context-Switch Cost
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Optional

from comparison import (
    SimulationConfig,
    format_comparison_table,
    format_gantt_chart,
    format_process_table,
    format_step_trace,
    run_all_algorithms,
    run_cs_comparison,
)
from input_loader import load_processes
from visualizer import launch_gui


def _print_full_report(input_path: Path, config: SimulationConfig) -> None:
    processes, _ = load_processes(input_path)
    results = run_all_algorithms(processes, config)

    print("\n" + "=" * 90)
    print(f"CPU SCHEDULING SIMULATOR REPORT | Input: {input_path.name} ({len(processes)} processes)")
    print(
        f"Parameters: RR Q={config.quantum} | Aging(int={config.aging_interval}, "
        f"step={config.aging_step}, preemptive={config.priority_preemptive}) | "
        f"MLFQ Q={list(config.mlfq_quanta)}, boost={config.mlfq_boost_interval} | "
        f"CS Cost={config.context_switch_cost}"
    )
    print("=" * 90)

    for res in results:
        print(f"\n--- {res.algorithm_name} [Owner: {res.owner}] ---")
        print(format_gantt_chart(res))
        print()
        print(format_process_table(res))

    print("\nUNIFIED COMPARISON TABLE")
    print(format_comparison_table(results))

    cs_rows = run_cs_comparison(processes, config, cs_costs=(0, 1, 2))
    print("\nCONTEXT-SWITCH COST SENSITIVITY (Module 3)")
    print(f"{'Algorithm':<30} {'CS Cost':>8} {'Switches':>9} {'CS Time':>8} {'Makespan':>9} {'Avg WT':>8}")
    print("-" * 78)
    for row in cs_rows:
        print(
            f"{row['algorithm']:<30} {row['cs_cost']:>8} {row['context_switches']:>9} "
            f"{row['cs_overhead_time']:>8} {row['makespan']:>9} {row['avg_waiting_time']:>8.2f}"
        )


def run_cli_session(initial_file: Path, config: SimulationConfig, interactive: bool = True) -> None:
    current_file = initial_file
    _print_full_report(current_file, config)

    if not interactive:
        return

    while True:
        print("\nLive Controls:")
        print("  [1] Change RR Time Quantum")
        print("  [2] Change Priority Aging Interval / Preemption")
        print("  [3] Change MLFQ Quanta / Boost Interval")
        print("  [4] Change Context-Switch Cost")
        print("  [5] View Step-by-Step Trace for an Algorithm")
        print("  [6] Load Another Input File")
        print("  [7] Launch Visual GUI")
        print("  [0] Exit")

        choice = input("Select option: ").strip()
        if choice == "0":
            break
        try:
            if choice == "1":
                config.quantum = int(input(f"New RR quantum (current={config.quantum}): ").strip())
                _print_full_report(current_file, config)
            elif choice == "2":
                config.aging_interval = int(
                    input(f"New aging interval (current={config.aging_interval}): ").strip()
                )
                pre = input(
                    f"Preemptive priority? y/n (current={'y' if config.priority_preemptive else 'n'}): "
                ).strip().lower()
                if pre in {"y", "n"}:
                    config.priority_preemptive = pre == "y"
                _print_full_report(current_file, config)
            elif choice == "3":
                raw_q = input(
                    f"New MLFQ quanta comma-separated (current={','.join(map(str, config.mlfq_quanta))}): "
                ).strip()
                config.mlfq_quanta = tuple(int(x.strip()) for x in raw_q.split(",") if x.strip())
                config.mlfq_boost_interval = int(
                    input(f"New MLFQ boost interval (current={config.mlfq_boost_interval}): ").strip()
                )
                _print_full_report(current_file, config)
            elif choice == "4":
                config.context_switch_cost = int(
                    input(f"New context-switch cost (current={config.context_switch_cost}): ").strip()
                )
                _print_full_report(current_file, config)
            elif choice == "5":
                processes, _ = load_processes(current_file)
                results = run_all_algorithms(processes, config)
                for idx, res in enumerate(results, start=1):
                    print(f"  [{idx}] {res.algorithm_name}")
                sel = int(input("Pick algorithm number: ").strip()) - 1
                if 0 <= sel < len(results):
                    print(f"\nStep-by-Step Trace: {results[sel].algorithm_name}")
                    print(format_step_trace(results[sel]))
            elif choice == "6":
                new_path = Path(input("Enter path to CSV/JSON file: ").strip())
                load_processes(new_path)  # validate before switching
                current_file = new_path
                _print_full_report(current_file, config)
            elif choice == "7":
                launch_gui(current_file)
            else:
                print("Invalid option.")
        except Exception as exc:
            print(f"Error: {exc}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="OS200 CPU Scheduling Simulator")
    parser.add_argument(
        "--cli",
        action="store_true",
        help="Run in terminal CLI mode instead of launching the Tkinter GUI.",
    )
    parser.add_argument(
        "--no-interactive",
        action="store_true",
        help="Print CLI report once and exit without interactive prompt.",
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=Path(__file__).resolve().parent / "inputs" / "basic_processes.csv",
        help="Path to CSV or JSON process workload file.",
    )
    parser.add_argument("--quantum", type=int, default=2, help="Round Robin time quantum.")
    parser.add_argument("--aging-interval", type=int, default=3, help="Priority aging interval.")
    parser.add_argument("--aging-step", type=int, default=1, help="Priority aging step.")
    parser.add_argument(
        "--mlfq-quanta",
        type=str,
        default="2,4,8",
        help="Comma-separated MLFQ queue quanta (e.g. 2,4,8).",
    )
    parser.add_argument("--boost-interval", type=int, default=20, help="MLFQ priority boost interval.")
    parser.add_argument("--cs-cost", type=int, default=0, help="Context-switch cost in time units.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    mlfq_quanta = tuple(int(x.strip()) for x in args.mlfq_quanta.split(",") if x.strip())
    config = SimulationConfig(
        quantum=args.quantum,
        aging_interval=args.aging_interval,
        aging_step=args.aging_step,
        mlfq_quanta=mlfq_quanta,
        mlfq_boost_interval=args.boost_interval,
        context_switch_cost=args.cs_cost,
    )
    initial_file: Optional[Path] = args.input if args.input.exists() else None
    if args.cli:
        if initial_file is None:
            raise FileNotFoundError(f"Input file not found: {args.input}")
        run_cli_session(initial_file, config, interactive=not args.no_interactive)
    else:
        launch_gui(initial_file=initial_file)


if __name__ == "__main__":
    main()
