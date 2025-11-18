import tkinter as tk
from tkinter import ttk, filedialog, messagebox

from simulation.visual_scheduler import ScrollableVisualScheduler


class VisualTab:
    """Wraps the visual scheduling controls and canvases."""

    def __init__(self, notebook, main_app):
        self.main_app = main_app
        self.frame = ttk.Frame(notebook)
        notebook.add(self.frame, text="Visual Scheduling")

        self.visual_algo_var = tk.StringVar(value="ROUND_ROBIN")
        self.visual_quantum_var = tk.IntVar(value=3)
        self.visual_scheduler = None

        self._build_controls()
        self._build_visualizer()

    def _build_controls(self):
        control_frame = ttk.LabelFrame(self.frame, text="Simulation Controls", padding="6")
        control_frame.pack(fill='x', padx=6, pady=3)

        row1_frame = ttk.Frame(control_frame)
        row1_frame.pack(fill='x', pady=2)

        ttk.Label(row1_frame, text="Algorithm:", font=('Arial', 9, 'bold')).pack(side='left', padx=5)
        algo_combo = ttk.Combobox(
            row1_frame,
            textvariable=self.visual_algo_var,
            values=self.main_app.ALGORITHMS,
            state='readonly',
            width=12,
            font=('Arial', 9)
        )
        algo_combo.pack(side='left', padx=5)

        ttk.Label(row1_frame, text="Time Quantum:", font=('Arial', 9, 'bold')).pack(side='left', padx=10)
        ttk.Spinbox(row1_frame, from_=1, to=10, textvariable=self.visual_quantum_var,
                    width=4, font=('Arial', 9)).pack(side='left', padx=5)

        row2_frame = ttk.Frame(control_frame)
        row2_frame.pack(fill='x', pady=2)

        ttk.Button(row2_frame, text="Run Visual Simulation",
                   command=self.main_app.run_visual_simulation).pack(side='left', padx=3)
        ttk.Button(row2_frame, text="Clear All",
                   command=self.clear_visualization).pack(side='left', padx=3)
        ttk.Button(row2_frame, text="Screenshot",
                   command=self.save_visualization).pack(side='left', padx=3)

    def _build_visualizer(self):
        try:
            self.visual_scheduler = ScrollableVisualScheduler(self.frame)
        except ImportError as e:
            error_label = ttk.Label(
                self.frame,
                text=f"Visual scheduler not available: {e}",
                foreground='red',
                font=('Arial', 10)
            )
            error_label.pack(pady=20)

    def get_algorithm(self):
        return self.visual_algo_var.get()

    def get_quantum(self):
        return self.visual_quantum_var.get()

    def visualize(self, gantt_data, completed, algorithm, quantum):
        if self.visual_scheduler:
            self.visual_scheduler.visualize_scheduling(gantt_data, completed, algorithm, quantum)

    def clear_visualization(self):
        if self.visual_scheduler:
            self.visual_scheduler.clear_visualization()
            self.main_app.update_status("Visualization cleared")

    def save_visualization(self):
        if not self.visual_scheduler:
            messagebox.showerror("Error", "Visual scheduler not initialized")
            return

        filename = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG files", "*.png"), ("All files", "*.*")],
            title="Save Visualization"
        )
        if filename:
            try:
                self.visual_scheduler.fig.savefig(filename, dpi=300, bbox_inches='tight')
                self.main_app.update_status(f"Visualization saved as {filename}")
            except Exception as exc:
                messagebox.showerror("Error", f"Failed to save screenshot: {exc}")

