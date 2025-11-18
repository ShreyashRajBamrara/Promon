"""
Simple but functional GUI for ProMon
"""

import tkinter as tk
from tkinter import ttk, messagebox
import subprocess
import sys

from ui.system_tab import SystemMonitorTab
from ui.simulation_tab import SimulationTab
from ui.visual_tab import VisualTab


class MainApp:
    ALGORITHMS = ("ROUND_ROBIN", "FCFS", "SJF", "PRIORITY")

    def __init__(self, root):
        self.root = root
        self.system_tab = None
        self.simulation_tab = None
        self.visual_tab = None
        self.live_mode = False
        self.live_job = None
        self.live_interval_ms = 2000

        self._setup_window()
        self._setup_components()
        self._create_widgets()
        self.start_monitoring()

    def _setup_window(self):
        self.root.title("ProMon - System Process Monitor")
        self.root.geometry("1200x700")

    def _setup_components(self):
        try:
            from simulation.process_manager import RealProcessManager
            from core.scheduler import Scheduler

            self.process_manager = RealProcessManager()
            self.scheduler = Scheduler()
        except ImportError as exc:
            messagebox.showerror("Error", f"Failed to load components: {exc}")
            raise

    def _create_widgets(self):
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)

        self.system_tab = SystemMonitorTab(self.notebook, self)
        self.simulation_tab = SimulationTab(self.notebook, self)
        self.visual_tab = VisualTab(self.notebook, self)

        self.status_var = tk.StringVar(value="Ready")
        ttk.Label(self.root, textvariable=self.status_var, relief='sunken').pack(fill='x', side='bottom')

    # --- System monitor interactions ---
    def start_monitoring(self):
        self.refresh_processes()

    def refresh_processes(self, skip_status=False):
        if not self.process_manager:
            return
        try:
            real_processes, _ = self.process_manager.refresh()
            # show highest memory users first
            real_processes = sorted(
                real_processes,
                key=lambda p: p.get("memory_percent", 0),
                reverse=True,
            )
            stats = self.process_manager.get_system_stats()
            self.system_tab.update_stats(stats)
            self.system_tab.update_processes(real_processes[:50])
            if not skip_status:
                self.update_status(f"Monitoring {len(real_processes)} processes")
        except Exception as exc:
            self.update_status(f"Error: {exc}")

    def show_top(self, sort_by):
        if not self.process_manager:
            return
        top_processes = self.process_manager.get_top_processes(by=sort_by, count=30)
        self.system_tab.update_processes(top_processes)
        self.update_status(f"Showing top 30 processes by {sort_by}")

    # --- Process control from system tab ---
    def pause_process(self, pid: int):
        if self.process_manager.suspend_process(pid):
            self.update_status(f"Paused process {pid}")
            self.refresh_processes(skip_status=True)
        else:
            self.update_status(f"Could not pause process {pid}")

    def resume_process(self, pid: int):
        if self.process_manager.resume_process(pid):
            self.update_status(f"Resumed process {pid}")
            self.refresh_processes(skip_status=True)
        else:
            self.update_status(f"Could not resume process {pid}")

    def terminate_process(self, pid: int):
        if self.process_manager.terminate_process(pid):
            self.update_status(f"Terminated process {pid}")
            self.refresh_processes(skip_status=True)
        else:
            self.update_status(f"Could not terminate process {pid}")


    # --- Simulation tab interactions ---
    def run_simulation(self):
        self._run_simulation_once(live=False)

    # --- Visual tab interactions ---
    def run_visual_simulation(self):
        self._run_visual_once(live=False)

    def clear_visualization(self):
        self.visual_tab.clear_visualization()

    def take_screenshot(self):
        self.visual_tab.save_visualization()

    # --- Shared helpers ---
    def execute_algorithm(self, processes, algorithm, time_quantum):
        if not processes:
            return [], []
        if algorithm not in self.ALGORITHMS:
            algorithm = "ROUND_ROBIN"

        self.scheduler.time_quantum = time_quantum
        strategy_map = {
            "ROUND_ROBIN": self.scheduler.schedule_round_robin,
            "FCFS": self.scheduler.schedule_fcfs,
            "SJF": self.scheduler.schedule_sjf,
            "PRIORITY": self.scheduler.schedule_priority,
        }
        return strategy_map[algorithm](processes)

    def update_status(self, message):
        self.status_var.set(message)

    # --- CLI launcher ---
    def open_cli(self):
        """Launch the ProMon CLI in a separate console."""
        try:
            subprocess.Popen(
                [sys.executable, "cli.py"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            self.update_status("CLI opened in a separate console (if supported).")
        except Exception as exc:
            messagebox.showerror("Error", f"Failed to open CLI: {exc}")

    # --- Live mode support ---
    def toggle_live_mode(self, enabled: bool):
        if enabled == self.live_mode:
            return
        self.live_mode = enabled
        if not enabled:
            self._cancel_live_job()
            self.update_status("Live analysis stopped")
        else:
            self.update_status("Live analysis running...")
            self._run_live_cycle()
        self.simulation_tab.set_live_mode(enabled)

    def _run_live_cycle(self):
        self.refresh_processes(skip_status=True)
        self._run_simulation_once(live=True)
        self._run_visual_once(live=True)
        if self.live_mode:
            self.live_job = self.root.after(self.live_interval_ms, self._run_live_cycle)

    def _cancel_live_job(self):
        if self.live_job:
            self.root.after_cancel(self.live_job)
            self.live_job = None

    def _run_simulation_once(self, live: bool):
        if not self.process_manager or not self.process_manager.simulated_processes:
            if not live:
                self.simulation_tab.warn_no_processes()
            return False
        try:
            algorithm = self.simulation_tab.get_algorithm()
            quantum = self.simulation_tab.get_quantum()
            completed, gantt_data = self.execute_algorithm(self.process_manager.simulated_processes, algorithm, quantum)
            self.simulation_tab.display_results(completed, gantt_data, algorithm, quantum)
            if not live:
                self.update_status(f"{algorithm} simulation completed!")
            return True
        except Exception as exc:
            if not live:
                messagebox.showerror("Error", f"Simulation failed: {exc}")
            return False

    def _run_visual_once(self, live: bool):
        if not self.process_manager or not self.process_manager.simulated_processes:
            if not live:
                messagebox.showwarning("Warning", "No processes available for simulation!\nPlease scan system processes first.")
            return False
        try:
            algorithm = self.visual_tab.get_algorithm()
            quantum = self.visual_tab.get_quantum()
            completed, gantt_data = self.execute_algorithm(self.process_manager.simulated_processes, algorithm, quantum)
            self.visual_tab.visualize(gantt_data, completed, algorithm, quantum)
            if not live:
                self.update_status(f"Visual {algorithm} simulation completed!")
            return True
        except Exception as exc:
            if not live:
                messagebox.showerror("Error", f"Visual simulation failed: {exc}")
            return False