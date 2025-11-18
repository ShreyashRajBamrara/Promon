"""
Visual Scheduling
"""

from tkinter import ttk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from simulation.visual_panels import (
    plot_gantt_chart,
    plot_queue_evolution,
    plot_performance_metrics,
)


class ScrollableVisualScheduler:
    """Visual scheduling simulator with tabbed panels."""

    def __init__(self, parent_frame):
        self.parent = parent_frame
        self._setup_layout()
        self.fig = self.gantt_fig  # expose primary figure for screenshots

    def _setup_layout(self):
        self.main_frame = ttk.Frame(self.parent)
        self.main_frame.pack(fill='both', expand=True)

        self.canvas_frame = ttk.Frame(self.main_frame)
        self.canvas_frame.pack(fill='both', expand=True)

        self._setup_tabs()

    def _setup_tabs(self):
        self.viz_notebook = ttk.Notebook(self.canvas_frame)
        self.viz_notebook.pack(fill='both', expand=True, padx=5, pady=5)

        self.gantt_frame = ttk.Frame(self.viz_notebook)
        self.viz_notebook.add(self.gantt_frame, text="Gantt Chart")
        self._setup_gantt_panel()

        self.queue_frame = ttk.Frame(self.viz_notebook)
        self.viz_notebook.add(self.queue_frame, text="Queue Evolution")
        self._setup_queue_panel()

        self.metrics_frame = ttk.Frame(self.viz_notebook)
        self.viz_notebook.add(self.metrics_frame, text="Performance Metrics")
        self._setup_metrics_panel()

    def _setup_gantt_panel(self):
        self.gantt_fig = plt.figure(figsize=(9, 5), dpi=100)
        self.ax_gantt = self.gantt_fig.add_subplot(111)
        self.gantt_canvas = FigureCanvasTkAgg(self.gantt_fig, master=self.gantt_frame)
        self.gantt_canvas.get_tk_widget().pack(side='top', fill='both', expand=True, padx=5, pady=5)
        self.clear_gantt_panel()

    def _setup_queue_panel(self):
        self.queue_fig = plt.figure(figsize=(8, 4), dpi=100)
        self.ax_queue = self.queue_fig.add_subplot(111)
        self.queue_canvas = FigureCanvasTkAgg(self.queue_fig, master=self.queue_frame)
        self.queue_canvas.get_tk_widget().pack(side='top', fill='both', expand=True, padx=5, pady=5)
        self.clear_queue_panel()

    def _setup_metrics_panel(self):
        self.metrics_fig = plt.figure(figsize=(7, 4), dpi=100)
        self.ax_metrics = self.metrics_fig.add_subplot(111)
        self.metrics_canvas = FigureCanvasTkAgg(self.metrics_fig, master=self.metrics_frame)
        self.metrics_canvas.get_tk_widget().pack(side='top', fill='both', expand=True, padx=5, pady=5)
        self.clear_metrics_panel()

    def clear_visualization(self):
        self.clear_gantt_panel()
        self.clear_queue_panel()
        self.clear_metrics_panel()

    def _reset_axis(self, ax, message, title):
        ax.clear()
        ax.set_xticks([])
        ax.set_yticks([])
        ax.text(
            0.5,
            0.5,
            message,
            ha='center',
            va='center',
            transform=ax.transAxes,
            fontsize=12,
            color='gray',
            style='italic',
        )
        ax.set_facecolor('#f8f9fa')
        ax.set_title(title, fontsize=14, fontweight='bold', pad=20)

    def clear_gantt_panel(self):
        self._reset_axis(self.ax_gantt, 'Run simulation to see Gantt Chart', 'Gantt Chart - Process Execution Timeline')
        self.gantt_canvas.draw()

    def clear_queue_panel(self):
        self._reset_axis(self.ax_queue, 'Run simulation to see Queue Evolution', 'Ready Queue Evolution')
        self.queue_canvas.draw()

    def clear_metrics_panel(self):
        self._reset_axis(self.ax_metrics, 'Run simulation to see Performance Metrics', 'Performance Metrics')
        self.metrics_canvas.draw()

    def visualize_scheduling(self, gantt_data, processes, algorithm_name, time_quantum):
        plot_gantt_chart(self.ax_gantt, gantt_data, processes, algorithm_name, time_quantum)
        self.gantt_canvas.draw()

        plot_queue_evolution(self.ax_queue, gantt_data, processes)
        self.queue_canvas.draw()

        plot_performance_metrics(self.ax_metrics, processes)
        self.metrics_canvas.draw()

