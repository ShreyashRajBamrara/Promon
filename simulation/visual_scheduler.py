"""
Visual Scheduling 
"""

import tkinter as tk
from tkinter import ttk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
import matplotlib.patches as patches
from matplotlib import colors as mcolors
import numpy as np

class ScrollableVisualScheduler:
    """Visual scheduling simulator with scrollable and zoomable panels"""
    
    def __init__(self, parent_frame):
        self.parent = parent_frame
        self.setup_scrollable_visualization()
        
    def setup_scrollable_visualization(self):
        
        # Main frame with scrollbars
        self.main_frame = ttk.Frame(self.parent)
        self.main_frame.pack(fill='both', expand=True)
        
        # Create a canvas with scrollbars
        self.canvas_frame = ttk.Frame(self.main_frame)
        self.canvas_frame.pack(fill='both', expand=True)
        
        # Create separate figures for each panel
        self.setup_individual_panels()
        
    def setup_individual_panels(self):
        """Setup individual scrollable panels for each visualization"""
        # Create notebook for tabbed panels
        self.viz_notebook = ttk.Notebook(self.canvas_frame)
        self.viz_notebook.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Tab 1: Gantt Chart
        self.gantt_frame = ttk.Frame(self.viz_notebook)
        self.viz_notebook.add(self.gantt_frame, text="Gantt Chart")
        self.setup_gantt_panel()
        
        # Tab 2: Queue Evolution
        self.queue_frame = ttk.Frame(self.viz_notebook)
        self.viz_notebook.add(self.queue_frame, text="Queue Evolution")
        self.setup_queue_panel()
        
        # Tab 3: Performance Metrics
        self.metrics_frame = ttk.Frame(self.viz_notebook)
        self.viz_notebook.add(self.metrics_frame, text="Performance Metrics")
        self.setup_metrics_panel()
        
    def setup_gantt_panel(self):
        """Setup scrollable Gantt chart panel"""
        # Create figure with adjustable size
        self.gantt_fig = plt.figure(figsize=(12, 8), dpi=100)
        self.ax_gantt = self.gantt_fig.add_subplot(111)
        
        # Create canvas with toolbar
        self.gantt_canvas = FigureCanvasTkAgg(self.gantt_fig, master=self.gantt_frame)
        self.gantt_canvas.get_tk_widget().pack(fill='both', expand=True, padx=5, pady=5)
        
        # Add navigation toolbar for zoom/pan
        self.gantt_toolbar = NavigationToolbar2Tk(self.gantt_canvas, self.gantt_frame)
        self.gantt_toolbar.update()
        self.gantt_canvas.get_tk_widget().pack(fill='both', expand=True)
        
        self.clear_gantt_panel()
        
    def setup_queue_panel(self):
        """Setup scrollable queue evolution panel"""
        self.queue_fig = plt.figure(figsize=(10, 6), dpi=100)
        self.ax_queue = self.queue_fig.add_subplot(111)
        
        self.queue_canvas = FigureCanvasTkAgg(self.queue_fig, master=self.queue_frame)
        self.queue_canvas.get_tk_widget().pack(fill='both', expand=True, padx=5, pady=5)
        
        self.queue_toolbar = NavigationToolbar2Tk(self.queue_canvas, self.queue_frame)
        self.queue_toolbar.update()
        self.queue_canvas.get_tk_widget().pack(fill='both', expand=True)
        
        self.clear_queue_panel()
        
    def setup_metrics_panel(self):
        """Setup metrics panel"""
        self.metrics_fig = plt.figure(figsize=(8, 5), dpi=100)
        self.ax_metrics = self.metrics_fig.add_subplot(111)
        
        self.metrics_canvas = FigureCanvasTkAgg(self.metrics_fig, master=self.metrics_frame)
        self.metrics_canvas.get_tk_widget().pack(fill='both', expand=True, padx=5, pady=5)
        
        self.metrics_toolbar = NavigationToolbar2Tk(self.metrics_canvas, self.metrics_frame)
        self.metrics_toolbar.update()
        self.metrics_canvas.get_tk_widget().pack(fill='both', expand=True)
        
        self.clear_metrics_panel()
        
    def clear_visualization(self):
        """Clear all visualizations"""
        self.clear_gantt_panel()
        self.clear_queue_panel()
        self.clear_metrics_panel()
        
    def clear_gantt_panel(self):
        """Clear Gantt chart panel"""
        self.ax_gantt.clear()
        self.ax_gantt.set_xticks([])
        self.ax_gantt.set_yticks([])
        self.ax_gantt.text(0.5, 0.5, 'Run simulation to see Gantt Chart', 
                          ha='center', va='center', transform=self.ax_gantt.transAxes,
                          fontsize=12, color='gray', style='italic')
        self.ax_gantt.set_facecolor('#f8f9fa')
        self.ax_gantt.set_title('Gantt Chart - Process Execution Timeline', 
                               fontsize=14, fontweight='bold', pad=20)
        self.gantt_canvas.draw()
        
    def clear_queue_panel(self):
        """Clear queue evolution panel"""
        self.ax_queue.clear()
        self.ax_queue.set_xticks([])
        self.ax_queue.set_yticks([])
        self.ax_queue.text(0.5, 0.5, 'Run simulation to see Queue Evolution', 
                          ha='center', va='center', transform=self.ax_queue.transAxes,
                          fontsize=12, color='gray', style='italic')
        self.ax_queue.set_facecolor('#f8f9fa')
        self.ax_queue.set_title('Ready Queue Evolution', 
                               fontsize=14, fontweight='bold', pad=20)
        self.queue_canvas.draw()
        
    def clear_metrics_panel(self):
        """Clear metrics panel"""
        self.ax_metrics.clear()
        self.ax_metrics.set_xticks([])
        self.ax_metrics.set_yticks([])
        self.ax_metrics.text(0.5, 0.5, 'Run simulation to see Performance Metrics', 
                            ha='center', va='center', transform=self.ax_metrics.transAxes,
                            fontsize=12, color='gray', style='italic')
        self.ax_metrics.set_facecolor('#f8f9fa')
        self.ax_metrics.set_title('Performance Metrics', 
                                 fontsize=14, fontweight='bold', pad=20)
        self.metrics_canvas.draw()
        
    def visualize_scheduling(self, gantt_data, processes, algorithm_name, time_quantum):
        """Visualize the scheduling process in separate scrollable panels"""
        # Update each panel individually
        self.plot_gantt_chart(gantt_data, processes, algorithm_name, time_quantum)
        self.plot_queue_evolution(gantt_data, processes)
        self.plot_performance_metrics(processes)
        
    def plot_gantt_chart(self, gantt_data, processes, algorithm_name, time_quantum):
        """Plot Gantt chart in its own panel"""
        self.ax_gantt.clear()
        
        if not gantt_data:
            self.ax_gantt.text(0.5, 0.5, 'No execution data', 
                              ha='center', va='center', transform=self.ax_gantt.transAxes,
                              fontsize=12)
            self.ax_gantt.set_title('Gantt Chart - No Data', fontsize=14, fontweight='bold')
            self.gantt_canvas.draw()
            return
            
        colors = list(mcolors.TABLEAU_COLORS.values())
        process_colors = {}
        
        # Assign colors to processes
        for i, process in enumerate(processes):
            process_colors[process.pid] = colors[i % len(colors)]
        
        # Plot each execution block
        y_positions = {}
        current_y = 0
        
        for entry in gantt_data:
            process = entry['process']
            start = entry['start_time']
            duration = entry['end_time'] - entry['start_time']
            
            if process.pid not in y_positions:
                y_positions[process.pid] = current_y
                current_y += 1.5
                
            y_pos = y_positions[process.pid]
            
            # Create colored rectangle
            rect = patches.Rectangle(
                (start, y_pos - 0.4), duration, 0.7,
                linewidth=1, edgecolor='black',
                facecolor=process_colors[process.pid],
                alpha=0.8
            )
            self.ax_gantt.add_patch(rect)
            
            # Add process label
            display_name = process.name[:15] + "..." if len(process.name) > 15 else process.name
            label_text = f"P{process.pid}: {display_name}"
            
            if duration > 1:
                self.ax_gantt.text(start + duration/2, y_pos, label_text, 
                                  ha='center', va='center', fontweight='bold', 
                                  fontsize=9, bbox=dict(boxstyle="round,pad=0.3", facecolor='white', alpha=0.8))
        
        # Setup the chart
        max_time = max(entry['end_time'] for entry in gantt_data) if gantt_data else 10
        
        # Let the chart expand naturally
        self.ax_gantt.set_xlim(-1, max_time + 2)
        self.ax_gantt.set_ylim(-1, current_y + 1)
        
        # Add time markers
        if max_time > 0:
            time_step = max(1, max_time // 15)
            time_marks = range(0, max_time + 2, time_step)
            self.ax_gantt.set_xticks(time_marks)
            self.ax_gantt.set_xticklabels(time_marks, fontsize=9)
        
        self.ax_gantt.set_xlabel('Time Units', fontsize=11, fontweight='bold')
        self.ax_gantt.set_ylabel('Processes', fontsize=11, fontweight='bold')
        self.ax_gantt.grid(True, alpha=0.2, axis='x')
        
        title = f'📊 {algorithm_name} Scheduling (Quantum: {time_quantum})'
        self.ax_gantt.set_title(title, fontsize=14, fontweight='bold', pad=20)
        
        # Add legend if not too many processes
        if len(process_colors) <= 15:
            legend_elements = []
            for pid, color in process_colors.items():
                legend_elements.append(patches.Patch(color=color, label=f'P{pid}'))
            self.ax_gantt.legend(handles=legend_elements, loc='upper right', 
                               fontsize=8, framealpha=0.9)
        
        self.gantt_canvas.draw()
        
    def plot_queue_evolution(self, gantt_data, processes):
        """Plot queue evolution in its own panel"""
        self.ax_queue.clear()
        
        if not gantt_data:
            self.ax_queue.text(0.5, 0.5, 'No queue data available', 
                              ha='center', va='center', transform=self.ax_queue.transAxes,
                              fontsize=12)
            self.ax_queue.set_title('Ready Queue Evolution - No Data', fontsize=14, fontweight='bold')
            self.queue_canvas.draw()
            return
        
        # Reconstruct queue history
        queue_history = self.reconstruct_queue_history(gantt_data, processes)
        
        if not queue_history:
            self.ax_queue.text(0.5, 0.5, 'Unable to reconstruct queue history', 
                              ha='center', va='center', transform=self.ax_queue.transAxes,
                              fontsize=11)
            self.ax_queue.set_title('Ready Queue Evolution', fontsize=14, fontweight='bold')
            self.queue_canvas.draw()
            return
        
        colors = list(mcolors.TABLEAU_COLORS.values())
        
        # Plot queue states
        max_queue_size = 1
        for entry in queue_history:
            time_point = entry['time']
            queue = entry['queue']
            max_queue_size = max(max_queue_size, len(queue))
            
            for queue_position, process in enumerate(queue):
                color = colors[process.pid % len(colors)]
                
                # Plot process in queue
                self.ax_queue.scatter(time_point, queue_position, color=color, s=100, alpha=0.8, marker='s')
                self.ax_queue.text(time_point, queue_position, f"P{process.pid}", 
                                 ha='center', va='center', fontsize=8, fontweight='bold',
                                 bbox=dict(boxstyle="round,pad=0.2", facecolor='white', alpha=0.8))
        
        # Setup the plot with natural expansion
        time_points = [entry['time'] for entry in queue_history]
        max_time = max(time_points) if time_points else 10
        
        self.ax_queue.set_xlim(-1, max_time + 1)
        self.ax_queue.set_ylim(-1, max_queue_size + 1)
        self.ax_queue.set_xlabel('Time Units', fontsize=11, fontweight='bold')
        self.ax_queue.set_ylabel('Queue Position (0 = Next)', fontsize=11, fontweight='bold')
        self.ax_queue.set_title('Ready Queue Evolution', fontsize=14, fontweight='bold', pad=20)
        self.ax_queue.grid(True, alpha=0.2)
        
        # Add time markers
        if max_time > 0:
            time_step = max(1, max_time // 12)
            time_marks = range(0, max_time + 2, time_step)
            self.ax_queue.set_xticks(time_marks)
            self.ax_queue.set_xticklabels(time_marks, fontsize=9)
        
        self.queue_canvas.draw()
    
    def reconstruct_queue_history(self, gantt_data, processes):
        """Reconstruct queue history from scheduling data"""
        if not gantt_data:
            return []
        
        queue_history = []
        current_queue = []
        max_time = max(entry['end_time'] for entry in gantt_data)
        
        # Collect all time points where queue changes
        time_points = set()
        for entry in gantt_data:
            time_points.add(entry['start_time'])
            time_points.add(entry['end_time'])
        
        # Sort time points
        sorted_times = sorted(time_points)
        
        for time_point in sorted_times:
            # Update queue based on executions starting/ending
            new_queue = []
            
            # Add processes that should be in queue at this time
            for process in processes:
                # Check if process is completed by this time
                completed = any(entry['end_time'] <= time_point and entry['process'].pid == process.pid 
                              for entry in gantt_data)
                
                # Check if process is currently executing
                executing = any(entry['start_time'] <= time_point < entry['end_time'] 
                              and entry['process'].pid == process.pid for entry in gantt_data)
                
                # Process is in queue if not completed and not executing
                if not completed and not executing and process.arrival_time <= time_point:
                    new_queue.append(process)
            
            queue_history.append({'time': time_point, 'queue': new_queue})
            current_queue = new_queue
        
        return queue_history
        
    def plot_performance_metrics(self, processes):
        """Plot performance metrics in its own panel"""
        self.ax_metrics.clear()
        
        if not processes:
            self.ax_metrics.text(0.5, 0.5, 'No process data', 
                                ha='center', va='center', transform=self.ax_metrics.transAxes,
                                fontsize=12)
            self.ax_metrics.set_title('Performance Metrics - No Data', fontsize=14, fontweight='bold')
            self.metrics_canvas.draw()
            return
            
        completed = [p for p in processes if p.status == "completed"]
        
        if not completed:
            self.ax_metrics.text(0.5, 0.5, 'No completed processes', 
                                ha='center', va='center', transform=self.ax_metrics.transAxes,
                                fontsize=12)
            self.ax_metrics.set_title('Performance Metrics', fontsize=14, fontweight='bold')
            self.metrics_canvas.draw()
            return
            
        # Calculate metrics
        waiting_times = [p.waiting_time for p in completed]
        turnaround_times = [p.turnaround_time for p in completed]
        response_times = [p.response_time for p in completed if p.response_time != -1]
        
        metrics = ['Avg Wait Time', 'Avg Turnaround Time']
        values = [
            sum(waiting_times) / len(waiting_times),
            sum(turnaround_times) / len(turnaround_times)
        ]
        
        if response_times:
            metrics.append('Avg Response Time')
            values.append(sum(response_times) / len(response_times))
        
        # Add throughput
        total_time = max(p.completion_time for p in completed) if completed else 1
        throughput = len(completed) / total_time if total_time > 0 else 0
        metrics.append('Throughput')
        values.append(throughput)
        
        # Add CPU utilization approximation
        busy_time = sum(p.burst_time for p in completed)
        cpu_utilization = (busy_time / total_time) * 100 if total_time > 0 else 0
        metrics.append('CPU Utilization')
        values.append(cpu_utilization)
        
        colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7']
        
        # Create horizontal bar chart
        y_pos = np.arange(len(metrics))
        
        bars = self.ax_metrics.barh(y_pos, values, color=colors[:len(metrics)], alpha=0.7, height=0.6)
        
        # Add value labels with appropriate formatting
        for i, (bar, value, metric) in enumerate(zip(bars, values, metrics)):
            width = bar.get_width()
            if metric == 'CPU Utilization':
                label = f'{value:.1f}%'
            elif metric == 'Throughput':
                label = f'{value:.3f}'
            else:
                label = f'{value:.2f}'
                
            self.ax_metrics.text(width + max(values) * 0.01, bar.get_y() + bar.get_height()/2.,
                                label, ha='left', va='center', fontweight='bold', fontsize=10)
        
        self.ax_metrics.set_yticks(y_pos)
        self.ax_metrics.set_yticklabels(metrics, fontsize=10, fontweight='bold')
        self.ax_metrics.set_xlabel('Value', fontsize=11, fontweight='bold')
        self.ax_metrics.set_title('Performance Metrics', fontsize=14, fontweight='bold', pad=20)
        self.ax_metrics.grid(True, alpha=0.2, axis='x')
        
        # Set x-axis limit with padding
        self.ax_metrics.set_xlim(0, max(values) * 1.2)
        
        self.metrics_canvas.draw()