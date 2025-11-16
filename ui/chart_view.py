"""
Gantt chart visualization panel
"""

import tkinter as tk
from tkinter import ttk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import matplotlib.patches as patches
from matplotlib import colors as mcolors

class ChartView:
    """Gantt chart visualization panel"""
    
    def __init__(self, root, main_app):
        self.root = root
        self.main_app = main_app
        self.current_figure = None
        self.canvas = None
        
        self.create_widgets()
        
    def create_widgets(self):
        """Create chart view widgets"""
        self.frame = ttk.LabelFrame(self.root, text="Gantt Chart & Metrics", padding="10")
        
        # Control buttons frame
        control_frame = ttk.Frame(self.frame)
        control_frame.grid(row=0, column=0, sticky='ew', pady=(0, 10))
        
        self.save_btn = ttk.Button(
            control_frame,
            text="💾 Save Chart",
            command=self.save_chart
        )
        self.save_btn.grid(row=0, column=0, padx=(0, 5))
        
        self.clear_btn = ttk.Button(
            control_frame,
            text="Clear Chart",
            command=self.clear_chart
        )
        self.clear_btn.grid(row=0, column=1, padx=5)
        
        self.compare_btn = ttk.Button(
            control_frame,
            text="Compare Algorithms",
            command=self.compare_algorithms
        )
        self.compare_btn.grid(row=0, column=2, padx=5)
        
        # Matplotlib figure
        self.figure = Figure(figsize=(8, 6), dpi=100)
        self.canvas = FigureCanvasTkAgg(self.figure, master=self.frame)
        self.canvas.get_tk_widget().grid(row=1, column=0, sticky='nsew')
        
        # Initial empty chart
        self.show_empty_chart()
        
        # Metrics display
        self.metrics_text = tk.Text(
            self.frame,
            height=8,
            wrap='word',
            font=('Arial', 9),
            bg='#f9f9f9',
            relief='solid'
        )
        self.metrics_text.grid(row=2, column=0, sticky='ew', pady=(10, 0))
        self.metrics_text.insert(1.0, "No simulation data available.\nRun a simulation to see metrics.")
        self.metrics_text.config(state='disabled')
        
        # Configure grid weights
        self.frame.grid_rowconfigure(1, weight=1)
        self.frame.grid_columnconfigure(0, weight=1)
        control_frame.grid_columnconfigure(0, weight=1)
        control_frame.grid_columnconfigure(1, weight=1)
        control_frame.grid_columnconfigure(2, weight=1)
        
    def show_empty_chart(self):
        """Show empty chart with instructions"""
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        ax.text(0.5, 0.5, 'No Gantt Chart Available\n\nRun a simulation to generate\na Gantt chart visualization', 
               horizontalalignment='center', verticalalignment='center',
               transform=ax.transAxes, fontsize=14, color='gray')
        ax.set_facecolor('#f8f9fa')
        ax.set_xticks([])
        ax.set_yticks([])
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['bottom'].set_visible(False)
        ax.spines['left'].set_visible(False)
        self.figure.suptitle('Gantt Chart - Process Scheduling', fontsize=16, fontweight='bold')
        self.canvas.draw()
        
    def show_gantt_chart(self, gantt_data, processes, metrics):
        """Display Gantt chart with the provided data"""
        if not gantt_data:
            self.show_empty_chart()
            return
            
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        
        # Create color mapping
        colors = list(mcolors.TABLEAU_COLORS.values())
        process_colors = {}
        for i, process in enumerate(processes):
            process_colors[process.pid] = colors[i % len(colors)]
        
        # Plot Gantt chart
        y_ticks = []
        y_labels = []
        process_bars = {}
        
        for i, entry in enumerate(gantt_data):
            process = entry['process']
            start = entry['start_time']
            duration = entry['end_time'] - entry['start_time']
            
            # Create bar
            bar = patches.Rectangle(
                (start, i), duration, 0.8,
                linewidth=1, edgecolor='black',
                facecolor=process_colors[process.pid],
                alpha=0.7
            )
            ax.add_patch(bar)
            
            # Add process label
            ax.text(start + duration/2, i + 0.4, f"P{process.pid}", 
                   ha='center', va='center', fontweight='bold', fontsize=8)
            
            # Track process bars for legend
            if process.pid not in process_bars:
                process_bars[process.pid] = bar
            
            # Track y-axis labels
            if f"P{process.pid}" not in y_labels:
                y_ticks.append(i + 0.4)
                y_labels.append(f"P{process.pid} ({process.process_name})")
        
        # Set chart properties
        max_time = max(entry['end_time'] for entry in gantt_data)
        ax.set_xlim(0, max_time + 1)
        ax.set_ylim(0, len(gantt_data))
        ax.set_xlabel('Time Units', fontweight='bold')
        ax.set_ylabel('Processes', fontweight='bold')
        ax.set_yticks(y_ticks)
        ax.set_yticklabels(y_labels)
        ax.grid(True, alpha=0.3, axis='x')
        
        # Add legend
        legend_patches = []
        for pid, bar in process_bars.items():
            process = next(p for p in processes if p.pid == pid)
            legend_patches.append(patches.Patch(
                color=bar.get_facecolor(),
                label=f'P{pid}: {process.process_name}'
            ))
        ax.legend(handles=legend_patches, loc='upper right', bbox_to_anchor=(1, 1))
        
        # Set title with algorithm info
        algorithm = self.main_app.selected_algorithm
        ax.set_title(f'Gantt Chart - {algorithm}\n'
                    f'Avg Wait: {metrics["waiting_time"]:.2f} | '
                    f'CPU Util: {metrics["cpu_utilization"]:.2f}%', 
                    fontweight='bold')
        
        self.figure.tight_layout()
        self.canvas.draw()
        
        # Update metrics text
        self.update_metrics_display(metrics, max_time)
        
        self.current_figure = self.figure
        
    def update_metrics_display(self, metrics, total_time):
        """Update metrics display text"""
        metrics_text = (
            f"Performance Metrics:\n\n"
            f"• Average Turnaround Time: {metrics['turnaround_time']:.2f} units\n"
            f"• Average Waiting Time: {metrics['waiting_time']:.2f} units\n"
            f"• Average Response Time: {metrics['response_time']:.2f} units\n"
            f"• Throughput: {metrics['throughput']:.2f} processes/unit\n"
            f"• CPU Utilization: {metrics['cpu_utilization']:.2f}%\n"
            f"• Context Switches: {metrics['context_switches']}\n"
            f"• Total Simulation Time: {total_time} units\n\n"
            f"Algorithm: {self.main_app.selected_algorithm}\n"
            f"Time Quantum: {self.main_app.time_quantum}"
        )
        
        self.metrics_text.config(state='normal')
        self.metrics_text.delete(1.0, tk.END)
        self.metrics_text.insert(1.0, metrics_text)
        self.metrics_text.config(state='disabled')
        
    def save_chart(self):
        """Save the current chart to file"""
        if self.current_figure:
            from tkinter import filedialog
            filename = filedialog.asksaveasfilename(
                defaultextension=".png",
                filetypes=[("PNG files", "*.png"), ("PDF files", "*.pdf"), ("All files", "*.*")],
                title="Save Gantt Chart"
            )
            if filename:
                self.current_figure.savefig(filename, dpi=300, bbox_inches='tight')
                tk.messagebox.showinfo("Success", f"Chart saved as {filename}")
        else:
            tk.messagebox.showwarning("No Chart", "No chart available to save!")
            
    def clear_chart(self):
        """Clear the current chart"""
        self.show_empty_chart()
        self.metrics_text.config(state='normal')
        self.metrics_text.delete(1.0, tk.END)
        self.metrics_text.insert(1.0, "No simulation data available.\nRun a simulation to see metrics.")
        self.metrics_text.config(state='disabled')
        
    def compare_algorithms(self):
        """Show algorithm comparison (simplified version)"""
        if not self.main_app.process_manager.processes:
            tk.messagebox.showwarning("No Processes", "Please create processes first!")
            return
            
        # This would implement multi-algorithm comparison
        # For now, show a message
        tk.messagebox.showinfo(
            "Algorithm Comparison",
            "This feature would run the current processes through multiple algorithms "
            "and show comparative performance metrics.\n\n"
            "Implementation would require running simulations with different algorithms "
            "and generating comparison charts."
        )