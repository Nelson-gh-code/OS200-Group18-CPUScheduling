"""
Interactive Visual CPU Scheduling Simulator (Tkinter GUI)
Project: OS200 CPU Scheduling Simulator (Option 1)
 module1-core-components
Module 1 Owner: Nelson Joseph (ID: 225IT01000181)

Shared Visualization Module - Combines Modules 1, 2, and 3:
  - Module 1: Nelson Joseph (225IT01000181)
  - Module 2: Livingstone Emmanuel (225IT02000181)
  - Module 3: Kusi Paul (225IT02000109)
 main
"""

from __future__ import annotations

import time as pytime
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
from typing import Dict, List, Optional

 module1-core-components
from comparison import SimulationConfig, run_all_algorithms
from input_loader import load_processes
from models import Process, SimulationResult
from module1_fcfs_sjf import VALID_TIE_BREAKS

from comparison import SimulationConfig, run_all_algorithms, run_cs_comparison
from input_loader import load_processes
from models import Process, SimulationResult
 main

PID_PALETTE = [
    "#2563EB",  # blue
    "#059669",  # emerald
    "#D97706",  # amber
    "#7C3AED",  # violet
    "#DB2777",  # pink
    "#0891B2",  # cyan
    "#65A30D",  # lime
    "#EA580C",  # orange
 module1-core-components

    "#4F46E5",  # indigo
    "#0D9488",  # teal
 main
]


class CPUSchedulerGUI:
 module1-core-components
    """Interactive Tkinter GUI with animated Gantt charts and live parameter controls."""

    def __init__(self, initial_file: Optional[Path] = None) -> None:
        self.root = tk.Tk()
        self.root.title("OS200 CPU Scheduling Simulator — Module 1 (Nelson Joseph)")
        self.root.geometry("1220x780")
        self.root.minsize(980, 660)

    """Interactive Tkinter GUI with animated Gantt charts and live parameter tuning."""

    def __init__(self, initial_file: Optional[Path] = None) -> None:
        self.root = tk.Tk()
        self.root.title("OS200 CPU Scheduling Simulator — Group Project (Option 1)")
        self.root.geometry("1280x820")
        self.root.minsize(1040, 700)
 main

        self.inputs_dir = Path(__file__).resolve().parent / "inputs"
        self.processes: List[Process] = []
        self.results: List[SimulationResult] = []
        self.pid_colors: Dict[str, str] = {}
 module1-core-components

        self.current_file: Optional[Path] = None
 main

        self.anim_time: int = 0
        self.max_makespan: int = 0
        self.is_playing: bool = False
        self.anim_job: Optional[str] = None

        self._build_variables()
        self._build_ui()
        self._tick_clock()

        default_path = initial_file or self._find_default_input()
        if default_path is not None:
            self._load_file(default_path)

    def _find_default_input(self) -> Optional[Path]:
        if self.inputs_dir.exists():
            files = sorted(
                [p for p in self.inputs_dir.iterdir() if p.suffix.lower() in {".csv", ".json"}]
            )
            if files:
                return files[0]
        return None

    def _build_variables(self) -> None:
        self.file_var = tk.StringVar(value="")
        self.summary_var = tk.StringVar(value="No workload loaded.")
        self.clock_var = tk.StringVar(value="")
 module1-core-components
        self.tie_break_var = tk.StringVar(value="arrival_pid")
        self.cs_cost_var = tk.StringVar(value="0")


        self.quantum_var = tk.StringVar(value="2")
        self.aging_interval_var = tk.StringVar(value="3")
        self.aging_step_var = tk.StringVar(value="1")
        self.preemptive_var = tk.BooleanVar(value=True)
        self.mlfq_quanta_var = tk.StringVar(value="2,4,8")
        self.boost_interval_var = tk.StringVar(value="20")
        self.cs_cost_var = tk.StringVar(value="0")

 main
        self.speed_var = tk.IntVar(value=350)
        self.anim_status_var = tk.StringVar(value="t = 0 / 0")
        self.trace_algo_var = tk.StringVar(value="")

    def _build_ui(self) -> None:
        style = ttk.Style()
        if "clam" in style.theme_names():
            style.theme_use("clam")

 module1-core-components

        # Header Banner
 main
        header = tk.Frame(self.root, bg="#0F172A", padx=14, pady=10)
        header.pack(fill="x")

        title_frame = tk.Frame(header, bg="#0F172A")
        title_frame.pack(side="left", fill="x", expand=True)
        tk.Label(
            title_frame,
 module1-core-components
            text="OS200 CPU Scheduling Simulator — Module 1 (FCFS, SJF, SRTF)",
            font=("Segoe UI", 14, "bold"),

            text="OS200 CPU Scheduling Simulator",
            font=("Segoe UI", 15, "bold"),
 main
            fg="#F8FAFC",
            bg="#0F172A",
        ).pack(anchor="w")
        tk.Label(
            title_frame,
 module1-core-components
            text="Owner: Nelson Joseph (ID: 225IT01000181)  |  Group Option #1 Repository",

            text=(
                "M1 (FCFS/SJF/SRTF): Nelson Joseph [225IT01000181]  |  "
                "M2 (RR/Priority+Aging): Livingstone Emmanuel [225IT02000181]  |  "
                "M3 (MLFQ/CS Cost): Kusi Paul [225IT02000109]"
            ),
 main
            font=("Segoe UI", 9),
            fg="#94A3B8",
            bg="#0F172A",
        ).pack(anchor="w")

        tk.Label(
            header,
            textvariable=self.clock_var,
            font=("Consolas", 13, "bold"),
            fg="#38BDF8",
            bg="#0F172A",
        ).pack(side="right", padx=8)

 module1-core-components

        # Input File Bar
 main
        input_bar = ttk.LabelFrame(self.root, text="Workload Input (CSV / JSON)", padding=8)
        input_bar.pack(fill="x", padx=10, pady=(8, 4))

        preset_files = []
        if self.inputs_dir.exists():
            preset_files = [
 module1-core-components
                p.name

                str(p.name)
 main
                for p in sorted(self.inputs_dir.iterdir())
                if p.suffix.lower() in {".csv", ".json"}
            ]

        self.file_combo = ttk.Combobox(
            input_bar,
            textvariable=self.file_var,
            values=preset_files,
            width=36,
            state="readonly" if preset_files else "normal",
        )
        self.file_combo.pack(side="left", padx=(0, 6))
        self.file_combo.bind("<<ComboboxSelected>>", self._on_preset_selected)

        ttk.Button(input_bar, text="Browse File...", command=self._browse_file).pack(
            side="left", padx=4
        )
        ttk.Label(input_bar, textvariable=self.summary_var, foreground="#334155").pack(
            side="left", padx=12
        )

 module1-core-components
        param_bar = ttk.LabelFrame(
            self.root, text="Live Simulation Parameters (Change & Apply)", padding=8
        )
        param_bar.pack(fill="x", padx=10, pady=4)

        ttk.Label(param_bar, text="Tie-Break Rule:").pack(side="left", padx=(4, 4))
        tie_combo = ttk.Combobox(
            param_bar,
            textvariable=self.tie_break_var,
            values=list(VALID_TIE_BREAKS),
            state="readonly",
            width=16,
        )
        tie_combo.pack(side="left", padx=(0, 12))
        tie_combo.bind("<<ComboboxSelected>>", lambda _e: self.apply_and_run())

        ttk.Label(param_bar, text="Context-Switch Cost (units):").pack(side="left", padx=(4, 4))
        cs_entry = ttk.Entry(param_bar, textvariable=self.cs_cost_var, width=6)
        cs_entry.pack(side="left", padx=(0, 12))
        cs_entry.bind("<Return>", lambda _e: self.apply_and_run())

        ttk.Button(param_bar, text="Apply & Run All", command=self.apply_and_run).pack(
            side="right", padx=6
        )


        # Live Parameters Bar
        param_bar = ttk.LabelFrame(
            self.root, text="Live Simulation Parameters (Adjust & Apply)", padding=8
        )
        param_bar.pack(fill="x", padx=10, pady=4)

        fields = [
            ("RR Quantum:", self.quantum_var, 6),
            ("Aging Interval:", self.aging_interval_var, 6),
            ("Aging Step:", self.aging_step_var, 5),
            ("MLFQ Quanta:", self.mlfq_quanta_var, 10),
            ("MLFQ Boost:", self.boost_interval_var, 6),
            ("CS Cost:", self.cs_cost_var, 5),
        ]
        for label_text, var, width in fields:
            ttk.Label(param_bar, text=label_text).pack(side="left", padx=(6, 2))
            entry = ttk.Entry(param_bar, textvariable=var, width=width)
            entry.pack(side="left", padx=(0, 6))
            entry.bind("<Return>", lambda _e: self.apply_and_run())

        ttk.Checkbutton(
            param_bar,
            text="Preemptive Priority",
            variable=self.preemptive_var,
            command=self.apply_and_run,
        ).pack(side="left", padx=8)

        ttk.Button(
            param_bar,
            text="Apply & Run All",
            command=self.apply_and_run,
        ).pack(side="right", padx=6)

        # Main Notebook Tabs
 main
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=(4, 10))

        self.tab_gantt = ttk.Frame(self.notebook)
        self.tab_compare = ttk.Frame(self.notebook)
        self.tab_trace = ttk.Frame(self.notebook)
 module1-core-components

        self.tab_cs = ttk.Frame(self.notebook)
 main

        self.notebook.add(self.tab_gantt, text="Animated Gantt Charts")
        self.notebook.add(self.tab_compare, text="Comparison Table & Bar Charts")
        self.notebook.add(self.tab_trace, text="Step-by-Step Trace & Process Metrics")
 module1-core-components

        self.notebook.add(self.tab_cs, text="Context-Switch Cost Impact (Module 3)")
 main

        self._build_gantt_tab()
        self._build_compare_tab()
        self._build_trace_tab()
 module1-core-components

        self._build_cs_tab()
 main

    def _build_gantt_tab(self) -> None:
        ctrl = ttk.Frame(self.tab_gantt, padding=8)
        ctrl.pack(fill="x")

        ttk.Button(ctrl, text="Play", command=self._play_animation).pack(side="left", padx=3)
        ttk.Button(ctrl, text="Pause", command=self._pause_animation).pack(side="left", padx=3)
        ttk.Button(ctrl, text="Step +1", command=self._step_animation).pack(side="left", padx=3)
        ttk.Button(ctrl, text="Reset (t=0)", command=self._reset_animation).pack(side="left", padx=3)
        ttk.Button(ctrl, text="Show Full", command=self._show_full_animation).pack(side="left", padx=3)

        ttk.Label(ctrl, text="Speed (ms/tick):").pack(side="left", padx=(16, 4))
        ttk.Scale(
 module1-core-components
            ctrl, from_=80, to=800, orient="horizontal", variable=self.speed_var, length=140
        ).pack(side="left", padx=4)

        ttk.Label(
            ctrl, textvariable=self.anim_status_var, font=("Consolas", 10, "bold")

            ctrl,
            from_=80,
            to=800,
            orient="horizontal",
            variable=self.speed_var,
            length=140,
        ).pack(side="left", padx=4)

        ttk.Label(
            ctrl,
            textvariable=self.anim_status_var,
            font=("Consolas", 10, "bold"),
 main
        ).pack(side="right", padx=10)

        self.legend_frame = ttk.Frame(self.tab_gantt, padding=(10, 2))
        self.legend_frame.pack(fill="x")

        canvas_container = ttk.Frame(self.tab_gantt)
        canvas_container.pack(fill="both", expand=True, padx=8, pady=6)

 module1-core-components
        self.gantt_canvas = tk.Canvas(
            canvas_container, bg="#FFFFFF", highlightthickness=1, highlightbackground="#CBD5E1"
        )

        self.gantt_canvas = tk.Canvas(canvas_container, bg="#FFFFFF", highlightthickness=1, highlightbackground="#CBD5E1")
 main
        v_scroll = ttk.Scrollbar(canvas_container, orient="vertical", command=self.gantt_canvas.yview)
        self.gantt_canvas.configure(yscrollcommand=v_scroll.set)

        v_scroll.pack(side="right", fill="y")
        self.gantt_canvas.pack(side="left", fill="both", expand=True)
        self.gantt_canvas.bind("<Configure>", lambda _e: self._draw_gantt())

    def _build_compare_tab(self) -> None:
        cols = (
            "algorithm",
            "owner",
            "avg_wt",
            "avg_tat",
            "avg_rt",
            "cpu_util",
            "throughput",
            "makespan",
            "cs",
            "cs_time",
        )
        table_frame = ttk.Frame(self.tab_compare, padding=8)
        table_frame.pack(fill="x")

 module1-core-components
        self.compare_tree = ttk.Treeview(table_frame, columns=cols, show="headings", height=6)
        headings = {
            "algorithm": ("Algorithm", 190),
            "owner": ("Module Owner", 210),
            "avg_wt": ("Avg WT", 80),
            "avg_tat": ("Avg TAT", 80),
            "avg_rt": ("Avg RT", 80),
            "cpu_util": ("CPU %", 80),

        self.compare_tree = ttk.Treeview(table_frame, columns=cols, show="headings", height=7)
        headings = {
            "algorithm": ("Algorithm", 220),
            "owner": ("Module Owner", 210),
            "avg_wt": ("Avg WT", 75),
            "avg_tat": ("Avg TAT", 75),
            "avg_rt": ("Avg RT", 75),
            "cpu_util": ("CPU %", 75),
 main
            "throughput": ("Throughput", 85),
            "makespan": ("Makespan", 80),
            "cs": ("CS", 55),
            "cs_time": ("CS Time", 70),
        }
        for col, (title, width) in headings.items():
            self.compare_tree.heading(col, text=title)
            anchor = "w" if col in {"algorithm", "owner"} else "center"
            self.compare_tree.column(col, width=width, anchor=anchor)
        self.compare_tree.pack(fill="x")

        self.chart_canvas = tk.Canvas(
 module1-core-components
            self.tab_compare, bg="#FFFFFF", highlightthickness=1, highlightbackground="#CBD5E1"

            self.tab_compare,
            bg="#FFFFFF",
            highlightthickness=1,
            highlightbackground="#CBD5E1",
 main
        )
        self.chart_canvas.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        self.chart_canvas.bind("<Configure>", lambda _e: self._draw_comparison_charts())

    def _build_trace_tab(self) -> None:
        top = ttk.Frame(self.tab_trace, padding=8)
        top.pack(fill="x")
        ttk.Label(top, text="Select Algorithm:").pack(side="left", padx=(0, 8))
        self.trace_combo = ttk.Combobox(
 module1-core-components
            top, textvariable=self.trace_algo_var, state="readonly", width=36

            top, textvariable=self.trace_algo_var, state="readonly", width=42
 main
        )
        self.trace_combo.pack(side="left")
        self.trace_combo.bind("<<ComboboxSelected>>", lambda _e: self._populate_trace_tab())

        paned = ttk.PanedWindow(self.tab_trace, orient="horizontal")
        paned.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        left_frame = ttk.LabelFrame(paned, text="Per-Process Metrics", padding=6)
        right_frame = ttk.LabelFrame(paned, text="Step-by-Step Execution Log", padding=6)
        paned.add(left_frame, weight=1)
        paned.add(right_frame, weight=2)

        p_cols = ("pid", "at", "bt", "pr", "st", "ct", "tat", "wt", "rt")
        self.proc_tree = ttk.Treeview(left_frame, columns=p_cols, show="headings")
        for col in p_cols:
            self.proc_tree.heading(col, text=col.upper())
            self.proc_tree.column(col, width=48, anchor="center")
        self.proc_tree.pack(fill="both", expand=True)

        t_cols = ("time", "running", "ready", "note")
        self.step_tree = ttk.Treeview(right_frame, columns=t_cols, show="headings")
        self.step_tree.heading("time", text="Time")
        self.step_tree.heading("running", text="CPU")
        self.step_tree.heading("ready", text="Ready Queue")
        self.step_tree.heading("note", text="Event / Explanation")
        self.step_tree.column("time", width=55, anchor="center")
 module1-core-components
        self.step_tree.column("running", width=75, anchor="center")
        self.step_tree.column("ready", width=165, anchor="w")

        self.step_tree.column("running", width=80, anchor="center")
        self.step_tree.column("ready", width=180, anchor="w")
 main
        self.step_tree.column("note", width=360, anchor="w")

        step_scroll = ttk.Scrollbar(right_frame, orient="vertical", command=self.step_tree.yview)
        self.step_tree.configure(yscrollcommand=step_scroll.set)
        step_scroll.pack(side="right", fill="y")
        self.step_tree.pack(side="left", fill="both", expand=True)

 module1-core-components

    def _build_cs_tab(self) -> None:
        info = ttk.Label(
            self.tab_cs,
            text=(
                "Evaluates how increasing context-switch cost (0, 1, 2, 3 units) impacts "
                "Makespan, CPU Utilization, and Average Waiting Time across all algorithms."
            ),
            padding=8,
        )
        info.pack(anchor="w")

        cols = ("algorithm", "cs_cost", "switches", "cs_time", "makespan", "avg_wt", "cpu_util")
        self.cs_tree = ttk.Treeview(self.tab_cs, columns=cols, show="headings", height=14)
        for col, title, width in (
            ("algorithm", "Algorithm", 210),
            ("cs_cost", "CS Cost", 75),
            ("switches", "Switches", 85),
            ("cs_time", "CS Time", 85),
            ("makespan", "Makespan", 90),
            ("avg_wt", "Avg WT", 90),
            ("cpu_util", "CPU Util %", 95),
        ):
            self.cs_tree.heading(col, text=title)
            self.cs_tree.column(col, width=width, anchor="w" if col == "algorithm" else "center")

        scroll = ttk.Scrollbar(self.tab_cs, orient="vertical", command=self.cs_tree.yview)
        self.cs_tree.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y", padx=(0, 8), pady=(0, 8))
        self.cs_tree.pack(fill="both", expand=True, padx=(8, 0), pady=(0, 8))

 main
    def _tick_clock(self) -> None:
        self.clock_var.set(pytime.strftime("%Y-%m-%d  %H:%M:%S"))
        self.root.after(1000, self._tick_clock)

    def _on_preset_selected(self, _event: object) -> None:
        name = self.file_var.get()
 module1-core-components
        if name:
            candidate = self.inputs_dir / name
            if candidate.exists():
                self._load_file(candidate)

        if not name:
            return
        candidate = self.inputs_dir / name
        if candidate.exists():
            self._load_file(candidate)
 main

    def _browse_file(self) -> None:
        chosen = filedialog.askopenfilename(
            title="Select Process Workload (CSV or JSON)",
            filetypes=[("Process Files", "*.csv *.json"), ("All Files", "*.*")],
        )
        if chosen:
            self._load_file(Path(chosen))

    def _load_file(self, path: Path) -> None:
        try:
            processes, metadata = load_processes(path)
        except Exception as exc:
            messagebox.showerror("Input Load Error", str(exc))
            return

 module1-core-components

        self.current_file = path
 main
        self.processes = processes
        self.file_var.set(path.name)
        total_bt = sum(p.burst_time for p in processes)
        self.summary_var.set(
            f"Loaded {path.name}: {len(processes)} processes | Total Burst = {total_bt}u"
        )
 module1-core-components


        # Apply optional workload defaults if supplied in JSON metadata
        if "quantum" in metadata:
            self.quantum_var.set(str(metadata["quantum"]))
        if "aging_interval" in metadata:
            self.aging_interval_var.set(str(metadata["aging_interval"]))
        if "mlfq_quanta" in metadata and isinstance(metadata["mlfq_quanta"], list):
            self.mlfq_quanta_var.set(",".join(str(x) for x in metadata["mlfq_quanta"]))
        if "boost_interval" in metadata:
            self.boost_interval_var.set(str(metadata["boost_interval"]))
 main
        if "context_switch_cost" in metadata:
            self.cs_cost_var.set(str(metadata["context_switch_cost"]))

        self.pid_colors = {
            p.pid: PID_PALETTE[idx % len(PID_PALETTE)] for idx, p in enumerate(processes)
        }
        self._rebuild_legend()
        self.apply_and_run()

    def _rebuild_legend(self) -> None:
        for child in self.legend_frame.winfo_children():
            child.destroy()
        ttk.Label(self.legend_frame, text="Legend:", font=("Segoe UI", 9, "bold")).pack(
            side="left", padx=(0, 8)
        )
        for pid, color in self.pid_colors.items():
 module1-core-components
            tk.Label(

            swatch = tk.Label(
 main
                self.legend_frame,
                text=f" {pid} ",
                bg=color,
                fg="#FFFFFF",
                font=("Segoe UI", 8, "bold"),
                padx=4,
                pady=1,
 module1-core-components
            ).pack(side="left", padx=3)

            )
            swatch.pack(side="left", padx=3)
 main
        tk.Label(
            self.legend_frame,
            text=" IDLE ",
            bg="#CBD5E1",
            fg="#1E293B",
            font=("Segoe UI", 8, "bold"),
            padx=4,
            pady=1,
        ).pack(side="left", padx=6)
        tk.Label(
            self.legend_frame,
            text=" CS ",
            bg="#DC2626",
            fg="#FFFFFF",
            font=("Segoe UI", 8, "bold"),
            padx=4,
            pady=1,
        ).pack(side="left", padx=3)

 module1-core-components

    def _parse_config(self) -> SimulationConfig:
        quantum = int(self.quantum_var.get().strip())
        aging_interval = int(self.aging_interval_var.get().strip())
        aging_step = int(self.aging_step_var.get().strip())
        mlfq_quanta = tuple(
            int(part.strip())
            for part in self.mlfq_quanta_var.get().split(",")
            if part.strip()
        )
        boost_interval = int(self.boost_interval_var.get().strip())
        cs_cost = int(self.cs_cost_var.get().strip())
        return SimulationConfig(
            quantum=quantum,
            aging_interval=aging_interval,
            aging_step=aging_step,
            priority_preemptive=self.preemptive_var.get(),
            mlfq_quanta=mlfq_quanta,
            mlfq_boost_interval=boost_interval,
            context_switch_cost=cs_cost,
        )

 main
    def apply_and_run(self) -> None:
        if not self.processes:
            return
        self._pause_animation()
        try:
 module1-core-components
            config = SimulationConfig(
                tie_break=self.tie_break_var.get().strip(),
                context_switch_cost=int(self.cs_cost_var.get().strip()),
            )
            self.results = run_all_algorithms(self.processes, config)

            config = self._parse_config()
            self.results = run_all_algorithms(self.processes, config)
            cs_rows = run_cs_comparison(self.processes, config, cs_costs=(0, 1, 2, 3))
 main
        except Exception as exc:
            messagebox.showerror("Parameter / Simulation Error", str(exc))
            return

        self.max_makespan = max((r.makespan for r in self.results), default=1)
        self.anim_time = self.max_makespan
        self.anim_status_var.set(f"t = {self.anim_time} / {self.max_makespan}")

        self._populate_compare_tab()
 module1-core-components

        self._populate_cs_tab(cs_rows)

 main
        algo_names = [r.algorithm_name for r in self.results]
        self.trace_combo["values"] = algo_names
        if algo_names:
            if self.trace_algo_var.get() not in algo_names:
                self.trace_algo_var.set(algo_names[0])
            self._populate_trace_tab()

        self._draw_gantt()
        self._draw_comparison_charts()

    def _draw_gantt(self) -> None:
        canvas = self.gantt_canvas
        canvas.delete("all")
        if not self.results:
            return

 module1-core-components
        width = max(canvas.winfo_width(), 860)
        left_margin = 210
        right_margin = 35
        row_height = 74
        top_margin = 26
        bar_height = 36

        width = max(canvas.winfo_width(), 900)
        left_margin = 230
        right_margin = 35
        row_height = 68
        top_margin = 24
        bar_height = 34
 main
        plot_width = max(width - left_margin - right_margin, 300)
        scale = plot_width / max(self.max_makespan, 1)

        total_height = top_margin + len(self.results) * row_height + 40
        canvas.configure(scrollregion=(0, 0, width, total_height))

 module1-core-components

        # Time axis ticks at top
 main
        tick_step = max(1, self.max_makespan // 15)
        for t in range(0, self.max_makespan + 1, tick_step):
            x = left_margin + t * scale
            canvas.create_line(x, top_margin, x, total_height - 25, fill="#E2E8F0", dash=(2, 3))
            canvas.create_text(x, top_margin - 10, text=str(t), fill="#475569", font=("Consolas", 8))

        for idx, res in enumerate(self.results):
            y_top = top_margin + idx * row_height + 8
            canvas.create_text(
                12,
                y_top + bar_height / 2,
                text=res.algorithm_name,
                anchor="w",
 module1-core-components
                font=("Segoe UI", 10, "bold"),

                font=("Segoe UI", 9, "bold"),
 main
                fill="#0F172A",
            )
            canvas.create_text(
                12,
 module1-core-components
                y_top + bar_height + 11,

                y_top + bar_height + 10,
 main
                text=f"Avg WT: {res.avg_waiting_time:.2f} | Avg TAT: {res.avg_turnaround_time:.2f} | CS: {res.context_switches}",
                anchor="w",
                font=("Segoe UI", 8),
                fill="#64748B",
            )

            for seg in res.gantt_chart:
                if seg.start_time >= self.anim_time:
                    continue
                clipped_end = min(seg.end_time, self.anim_time)
                x1 = left_margin + seg.start_time * scale
                x2 = left_margin + clipped_end * scale
                if seg.is_idle:
 module1-core-components
                    fill, text_color = "#CBD5E1", "#1E293B"
                elif seg.is_context_switch:
                    fill, text_color = "#DC2626", "#FFFFFF"

                    fill = "#CBD5E1"
                    text_color = "#1E293B"
                elif seg.is_context_switch:
                    fill = "#DC2626"
                    text_color = "#FFFFFF"
 main
                else:
                    fill = self.pid_colors.get(seg.label, "#2563EB")
                    text_color = "#FFFFFF"

                canvas.create_rectangle(
                    x1, y_top, x2, y_top + bar_height, fill=fill, outline="#0F172A", width=1
                )
 module1-core-components

                label = (
                    f"{seg.label}(Q{seg.queue_level})"
                    if seg.queue_level is not None
                    else seg.label
                )
 main
                if (x2 - x1) >= 22:
                    canvas.create_text(
                        (x1 + x2) / 2,
                        y_top + bar_height / 2,
 module1-core-components
                        text=seg.label,

                        text=label,
 main
                        fill=text_color,
                        font=("Segoe UI", 8, "bold"),
                    )

 module1-core-components

        # Playhead vertical cursor
 main
        play_x = left_margin + self.anim_time * scale
        canvas.create_line(play_x, top_margin - 4, play_x, total_height - 20, fill="#EF4444", width=2)

    def _populate_compare_tab(self) -> None:
        for row in self.compare_tree.get_children():
            self.compare_tree.delete(row)
        for res in self.results:
            self.compare_tree.insert(
                "",
                "end",
                values=(
                    res.algorithm_name,
                    res.owner,
                    f"{res.avg_waiting_time:.2f}",
                    f"{res.avg_turnaround_time:.2f}",
                    f"{res.avg_response_time:.2f}",
                    f"{res.cpu_utilization:.1f}%",
                    f"{res.throughput:.3f}",
                    res.makespan,
                    res.context_switches,
                    res.context_switch_time,
                ),
            )

    def _draw_comparison_charts(self) -> None:
        canvas = self.chart_canvas
        canvas.delete("all")
        if not self.results:
            return

 module1-core-components
        w = max(canvas.winfo_width(), 860)
        h = max(canvas.winfo_height(), 320)
        pad_left, pad_right, pad_top, pad_bottom = 65, 30, 40, 65

        w = max(canvas.winfo_width(), 900)
        h = max(canvas.winfo_height(), 320)
        pad_left, pad_right, pad_top, pad_bottom = 65, 30, 40, 70
 main
        chart_w = max(w - pad_left - pad_right, 200)
        chart_h = max(h - pad_top - pad_bottom, 120)

        max_val = max(
            max(r.avg_waiting_time, r.avg_turnaround_time, r.avg_response_time)
            for r in self.results
        )
        max_val = max(max_val, 1.0)

 module1-core-components

        # Title and legend
 main
        canvas.create_text(
            pad_left, 16, text="Average Time Metrics Comparison (Lower is Better)",
            anchor="w", font=("Segoe UI", 10, "bold"), fill="#0F172A"
        )
 module1-core-components
        lx = w - 420
        for label, color in (
            ("Avg Waiting Time", "#2563EB"),
            ("Avg Turnaround Time", "#059669"),
            ("Avg Response Time", "#D97706"),
        ):

        legend_items = [
            ("Avg Waiting Time", "#2563EB"),
            ("Avg Turnaround Time", "#059669"),
            ("Avg Response Time", "#D97706"),
        ]
        lx = w - 420
        for label, color in legend_items:
 main
            canvas.create_rectangle(lx, 10, lx + 12, 22, fill=color, outline="")
            canvas.create_text(lx + 16, 16, text=label, anchor="w", font=("Segoe UI", 8), fill="#334155")
            lx += 135

 module1-core-components

        # Axes
 main
        y_base = pad_top + chart_h
        canvas.create_line(pad_left, pad_top, pad_left, y_base, fill="#475569")
        canvas.create_line(pad_left, y_base, pad_left + chart_w, y_base, fill="#475569")

        for step in range(5):
            val = max_val * step / 4.0
            y = y_base - (chart_h * step / 4.0)
            canvas.create_line(pad_left, y, pad_left + chart_w, y, fill="#E2E8F0", dash=(2, 2))
            canvas.create_text(pad_left - 8, y, text=f"{val:.1f}", anchor="e", font=("Consolas", 8), fill="#475569")

        group_w = chart_w / len(self.results)
 module1-core-components
        bar_w = min(36, (group_w * 0.65) / 3.0)

        bar_w = min(28, (group_w * 0.72) / 3.0)
 main

        for idx, res in enumerate(self.results):
            cx = pad_left + group_w * (idx + 0.5)
            vals = [
                (res.avg_waiting_time, "#2563EB"),
                (res.avg_turnaround_time, "#059669"),
                (res.avg_response_time, "#D97706"),
            ]
            start_x = cx - (1.5 * bar_w)
            for b_idx, (val, color) in enumerate(vals):
                bx1 = start_x + b_idx * bar_w
 module1-core-components
                bx2 = bx1 + bar_w - 3

                bx2 = bx1 + bar_w - 2
 main
                bh = (val / max_val) * chart_h
                by1 = y_base - bh
                canvas.create_rectangle(bx1, by1, bx2, y_base, fill=color, outline="")
                canvas.create_text(
 module1-core-components
                    (bx1 + bx2) / 2, by1 - 8, text=f"{val:.2f}", font=("Consolas", 8), fill="#1E293B"
                )
            canvas.create_text(
                cx, y_base + 18, text=res.algorithm_name, font=("Segoe UI", 9, "bold"), fill="#0F172A"

                    (bx1 + bx2) / 2,
                    by1 - 7,
                    text=f"{val:.1f}",
                    font=("Consolas", 7),
                    fill="#1E293B",
                )

            short_name = res.algorithm_name.split("(")[0].strip()
            canvas.create_text(
                cx,
                y_base + 18,
                text=short_name,
                font=("Segoe UI", 8, "bold"),
                fill="#0F172A",
 main
            )

    def _populate_trace_tab(self) -> None:
        selected = self.trace_algo_var.get()
        match = next((r for r in self.results if r.algorithm_name == selected), None)
        if match is None:
            return

        for row in self.proc_tree.get_children():
            self.proc_tree.delete(row)
        for pr in match.process_results:
            self.proc_tree.insert(
                "",
                "end",
                values=(
                    pr.pid,
                    pr.arrival_time,
                    pr.burst_time,
                    pr.priority,
                    pr.start_time,
                    pr.completion_time,
                    pr.turnaround_time,
                    pr.waiting_time,
                    pr.response_time,
                ),
            )

        for row in self.step_tree.get_children():
            self.step_tree.delete(row)
        for ev in match.steps:
            rq = ", ".join(ev.ready_queue) if ev.ready_queue else "-"
            self.step_tree.insert("", "end", values=(ev.time, ev.running, rq, ev.note))

 module1-core-components

    def _populate_cs_tab(self, rows: List[Dict[str, object]]) -> None:
        for row in self.cs_tree.get_children():
            self.cs_tree.delete(row)
        for item in rows:
            self.cs_tree.insert(
                "",
                "end",
                values=(
                    item["algorithm"],
                    item["cs_cost"],
                    item["context_switches"],
                    item["cs_overhead_time"],
                    item["makespan"],
                    f"{item['avg_waiting_time']:.2f}",
                    f"{item['cpu_utilization']:.1f}%",
                ),
            )

 main
    def _play_animation(self) -> None:
        if not self.results:
            return
        if self.anim_time >= self.max_makespan:
            self.anim_time = 0
        self.is_playing = True
        self._advance_animation()

    def _advance_animation(self) -> None:
        if not self.is_playing:
            return
        if self.anim_time < self.max_makespan:
            self.anim_time += 1
            self.anim_status_var.set(f"t = {self.anim_time} / {self.max_makespan}")
            self._draw_gantt()
            self.anim_job = self.root.after(int(self.speed_var.get()), self._advance_animation)
        else:
            self.is_playing = False

    def _pause_animation(self) -> None:
        self.is_playing = False
        if self.anim_job is not None:
            self.root.after_cancel(self.anim_job)
            self.anim_job = None

    def _step_animation(self) -> None:
        self._pause_animation()
        if self.anim_time < self.max_makespan:
            self.anim_time += 1
            self.anim_status_var.set(f"t = {self.anim_time} / {self.max_makespan}")
            self._draw_gantt()

    def _reset_animation(self) -> None:
        self._pause_animation()
        self.anim_time = 0
        self.anim_status_var.set(f"t = 0 / {self.max_makespan}")
        self._draw_gantt()

    def _show_full_animation(self) -> None:
        self._pause_animation()
        self.anim_time = self.max_makespan
        self.anim_status_var.set(f"t = {self.anim_time} / {self.max_makespan}")
        self._draw_gantt()

    def run(self) -> None:
        self.root.mainloop()


def launch_gui(initial_file: Optional[Path] = None) -> None:
    app = CPUSchedulerGUI(initial_file=initial_file)
    app.run()


if __name__ == "__main__":
    launch_gui()
