import tkinter as tk
from tkinter import ttk, messagebox


class SimulationTab:
    """Handles scheduling simulations and textual results."""

    def __init__(self, notebook, main_app):
        self.main_app = main_app
        self.frame = ttk.Frame(notebook)
        notebook.add(self.frame, text="Scheduling Algorithms")

        self.algo_var = tk.StringVar(value="ROUND_ROBIN")
        self.quantum_var = tk.IntVar(value=2)

        self._build_controls()
        self._build_results_area()

    def _build_controls(self):
        control_frame = ttk.LabelFrame(self.frame, text="Simulation Controls", padding="10")
        control_frame.pack(fill='x', padx=10, pady=5)

        ttk.Label(control_frame, text="Algorithm:").grid(row=0, column=0, sticky='w')
        algo_combo = ttk.Combobox(
            control_frame,
            textvariable=self.algo_var,
            values=self.main_app.ALGORITHMS,
            state='readonly'
        )
        algo_combo.grid(row=0, column=1, sticky='w', padx=5)

        ttk.Label(control_frame, text="Time Quantum:").grid(row=0, column=2, sticky='w', padx=20)
        ttk.Spinbox(control_frame, from_=1, to=10, textvariable=self.quantum_var, width=5).grid(row=0, column=3, sticky='w')

        ttk.Button(control_frame, text=" Run ", command=self.main_app.run_simulation).grid(row=0, column=4, padx=20)

        self._live_mode_var = tk.BooleanVar(value=False)
        self._suppress_live_toggle = False
        ttk.Checkbutton(
            control_frame,
            text="Live analysis",
            variable=self._live_mode_var,
            command=self._on_live_toggle
        ).grid(row=0, column=5, padx=10)

    def _build_results_area(self):
        results_frame = ttk.LabelFrame(self.frame, text="Simulation Results", padding="10")
        results_frame.pack(fill='both', expand=True, padx=10, pady=5)

        self.results_text = tk.Text(results_frame, height=20, wrap='word', font=('Consolas', 9))
        self.results_text.pack(fill='both', expand=True)

        scrollbar = ttk.Scrollbar(results_frame, orient='vertical', command=self.results_text.yview)
        scrollbar.pack(side='right', fill='y')
        self.results_text.configure(yscrollcommand=scrollbar.set)

    def get_algorithm(self):
        return self.algo_var.get()

    def get_quantum(self):
        return self.quantum_var.get()

    def display_results(self, completed, gantt_data, algorithm, quantum):
        self.results_text.delete(1.0, tk.END)
        self.results_text.insert(tk.END, "SCHEDULING SIMULATION RESULTS\n")
        self.results_text.insert(tk.END, "="*50 + "\n\n")
        self.results_text.insert(tk.END, f"Algorithm: {algorithm}\n")
        self.results_text.insert(tk.END, f"Time Quantum: {quantum}\n")
        self.results_text.insert(tk.END, f"Processes Simulated: {len(completed)}\n\n")

        self.results_text.insert(tk.END, "EXECUTION TIMELINE:\n")
        self.results_text.insert(tk.END, "-"*40 + "\n")

        current_time = 0
        for entry in gantt_data:
            process = entry['process']
            start = entry['start_time']
            end = entry['end_time']

            if start > current_time:
                self.results_text.insert(tk.END, f"Time {current_time}-{start}: IDLE\n")

            self.results_text.insert(tk.END, f"Time {start}-{end}: {process.name} (PID {process.pid})\n")
            current_time = end

        if completed:
            avg_wait = sum(p.waiting_time for p in completed) / len(completed)
            avg_turnaround = sum(p.turnaround_time for p in completed) / len(completed)

            self.results_text.insert(tk.END, "\nPERFORMANCE METRICS:\n")
            self.results_text.insert(tk.END, "-"*40 + "\n")
            self.results_text.insert(tk.END, f"Average Waiting Time: {avg_wait:.2f} units\n")
            self.results_text.insert(tk.END, f"Average Turnaround Time: {avg_turnaround:.2f} units\n")
            self.results_text.insert(tk.END, f"Total Simulation Time: {current_time} units\n")

    def warn_no_processes(self):
        messagebox.showwarning("Warning", "No processes available for simulation!")

    def set_live_mode(self, enabled: bool):
        if self._live_mode_var.get() == enabled:
            return
        self._suppress_live_toggle = True
        self._live_mode_var.set(enabled)
        self._suppress_live_toggle = False

    def _on_live_toggle(self):
        if self._suppress_live_toggle:
            return
        self.main_app.toggle_live_mode(self._live_mode_var.get())

