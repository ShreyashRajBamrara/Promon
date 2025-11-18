import tkinter as tk
from tkinter import ttk


class SystemMonitorTab:
    """Encapsulates the system monitor UI."""

    def __init__(self, notebook, main_app):
        self.main_app = main_app
        self.frame = ttk.Frame(notebook)
        notebook.add(self.frame, text="System Monitor")

        self.cpu_var = tk.StringVar(value="CPU: --%")
        self.memory_var = tk.StringVar(value="Memory: --%")
        self.process_var = tk.StringVar(value="Processes: --")

        self._build_layout()

    def _build_layout(self):
        stats_frame = ttk.LabelFrame(self.frame, text="System Statistics", padding="10")
        stats_frame.pack(fill='x', padx=10, pady=5)

        ttk.Label(stats_frame, textvariable=self.cpu_var, font=('Arial', 12)).grid(row=0, column=0, sticky='w')
        ttk.Label(stats_frame, textvariable=self.memory_var, font=('Arial', 12)).grid(row=0, column=1, sticky='w', padx=20)
        ttk.Label(stats_frame, textvariable=self.process_var, font=('Arial', 12)).grid(row=0, column=2, sticky='w')

        btn_frame = ttk.Frame(stats_frame)
        btn_frame.grid(row=1, column=0, columnspan=3, pady=10, sticky='w')

        ttk.Button(btn_frame, text="Refresh", command=self.main_app.refresh_processes).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="Top CPU", command=lambda: self.main_app.show_top('cpu')).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="Top Memory", command=lambda: self.main_app.show_top('memory')).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="Open CLI", command=self.main_app.open_cli).pack(side='left', padx=5)

        tree_frame = ttk.LabelFrame(self.frame, text="Running Processes", padding="10")
        tree_frame.pack(fill='both', expand=True, padx=10, pady=5)

        columns = ('PID', 'Name', 'CPU%', 'Memory%', 'Memory MB', 'Disk MB', 'Status')
        self.tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=20, selectmode='browse')

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100)

        self.tree.column('Name', width=200)
        self.tree.column('Status', width=100)

        self.tree.pack(fill='both', expand=True)

        # process control buttons
        control_frame = ttk.Frame(self.frame)
        control_frame.pack(fill='x', padx=10, pady=(0, 8))

        ttk.Button(control_frame, text="Pause", command=self._pause_selected).pack(side='left', padx=4)
        ttk.Button(control_frame, text="Resume", command=self._resume_selected).pack(side='left', padx=4)
        ttk.Button(control_frame, text="Terminate", command=self._terminate_selected).pack(side='left', padx=4)

    def update_stats(self, stats):
        self.cpu_var.set(f"CPU: {stats.get('cpu_percent', 0):.1f}%")
        self.memory_var.set(f"Memory: {stats.get('memory_percent', 0):.1f}%")
        self.process_var.set(f"Processes: {stats.get('total_processes', 0)}")

    def update_processes(self, processes):
        for item in self.tree.get_children():
            self.tree.delete(item)

        for proc in processes:
            self.tree.insert('', 'end', values=(
                proc['pid'],
                proc['name'][:30],
                f"{proc['cpu_percent']:.1f}%",
                f"{proc['memory_percent']:.1f}%",
                f"{proc.get('memory_mb', 0):.1f}",
                f"{proc.get('disk_mb', 0):.1f}",
                proc['status']
            ))

    # ---- selection helpers ----
    def _get_selected_pid(self):
        selection = self.tree.selection()
        if not selection:
            return None
        item_id = selection[0]
        values = self.tree.item(item_id, "values")
        if not values:
            return None
        try:
            return int(values[0])
        except (ValueError, TypeError):
            return None

    def _pause_selected(self):
        pid = self._get_selected_pid()
        if pid is not None:
            self.main_app.pause_process(pid)

    def _resume_selected(self):
        pid = self._get_selected_pid()
        if pid is not None:
            self.main_app.resume_process(pid)

    def _terminate_selected(self):
        pid = self._get_selected_pid()
        if pid is not None:
            self.main_app.terminate_process(pid)


