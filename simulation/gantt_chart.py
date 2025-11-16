"""
Gantt chart generation and visualization using matplotlib
"""

import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib import colors as mcolors
import numpy as np

class GanttChart:
    """Generates and displays Gantt charts for process scheduling"""
    
    def __init__(self):
        self.fig = None
        self.ax = None
        self.colors = list(mcolors.TABLEAU_COLORS.values())
        
    def generate_gantt_chart(self, gantt_data, processes, metrics=None, title="CPU Scheduling Gantt Chart"):
        """
        Generate a Gantt chart from scheduling data
        
        Args:
            gantt_data: List of dicts with 'process', 'start_time', 'end_time'
            processes: List of all processes
            metrics: Performance metrics to display
            title: Chart title
        """
        if not gantt_data:
            print("No data to generate Gantt chart")
            return None
            
        self.fig, (self.ax, self.ax_metrics) = plt.subplots(2, 1, figsize=(12, 8), 
                                                           gridspec_kw={'height_ratios': [3, 1]})
        self.fig.suptitle(title, fontsize=16, fontweight='bold')
        
        # Create mapping from process to color
        process_colors = {}
        for i, process in enumerate(processes):
            process_colors[process.pid] = self.colors[i % len(self.colors)]
        
        # Plot Gantt chart bars
        y_ticks = []
        y_labels = []
        
        for i, entry in enumerate(gantt_data):
            process = entry['process']
            start = entry['start_time']
            duration = entry['end_time'] - entry['start_time']
            
            # Create rectangle for this execution period
            rect = patches.Rectangle((start, i), duration, 0.8, 
                                   linewidth=1, edgecolor='black',
                                   facecolor=process_colors[process.pid],
                                   alpha=0.7)
            self.ax.add_patch(rect)
            
            # Add process label in the middle of the bar
            self.ax.text(start + duration/2, i + 0.4, 
                       f"P{process.pid}", ha='center', va='center', 
                       fontweight='bold', fontsize=9)
            
            # Add time labels
            if i == 0 or gantt_data[i-1]['end_time'] != start:
                self.ax.text(start, i + 1.1, f"{start}", 
                           ha='center', va='bottom', fontsize=8)
            
            # Add end time label
            if i == len(gantt_data) - 1 or gantt_data[i+1]['start_time'] != entry['end_time']:
                self.ax.text(entry['end_time'], i + 1.1, f"{entry['end_time']}", 
                           ha='center', va='bottom', fontsize=8)
            
            # Track y-axis labels
            if f"P{process.pid}" not in y_labels:
                y_ticks.append(i + 0.4)
                y_labels.append(f"P{process.pid} ({process.process_name})")
        
        # Set chart limits and labels
        max_time = max(entry['end_time'] for entry in gantt_data)
        self.ax.set_xlim(0, max_time + 1)
        self.ax.set_ylim(0, len(gantt_data))
        self.ax.set_xlabel('Time Units', fontweight='bold')
        self.ax.set_ylabel('Processes', fontweight='bold')
        self.ax.set_yticks(y_ticks)
        self.ax.set_yticklabels(y_labels)
        self.ax.grid(True, alpha=0.3, axis='x')
        
        # Add legend
        legend_patches = []
        for process in processes:
            patch = patches.Patch(color=process_colors[process.pid], 
                                label=f'P{process.pid}: {process.process_name}')
            legend_patches.append(patch)
        self.ax.legend(handles=legend_patches, loc='upper right', bbox_to_anchor=(1, 1))
        
        # Display metrics if provided
        if metrics:
            self._display_metrics(metrics, max_time)
        
        plt.tight_layout()
        return self.fig
    
    def _display_metrics(self, metrics, total_time):
        """Display performance metrics below the Gantt chart"""
        # Clear metrics axis
        self.ax_metrics.clear()
        self.ax_metrics.axis('off')
        
        # Create metrics text
        metrics_text = (
            f"Performance Metrics:\n"
            f"• Average Turnaround Time: {metrics['turnaround_time']:.2f} units\n"
            f"• Average Waiting Time: {metrics['waiting_time']:.2f} units\n"
            f"• Average Response Time: {metrics['response_time']:.2f} units\n"
            f"• Throughput: {metrics['throughput']:.2f} processes/unit\n"
            f"• CPU Utilization: {metrics['cpu_utilization']:.2f}%\n"
            f"• Context Switches: {metrics['context_switches']}\n"
            f"• Total Simulation Time: {total_time} units"
        )
        
        self.ax_metrics.text(0.02, 0.5, metrics_text, fontsize=10, 
                           verticalalignment='center', fontfamily='monospace',
                           bbox=dict(boxstyle="round,pad=0.3", facecolor="lightblue", alpha=0.7))
    
    def generate_comparison_chart(self, algorithms_data):
        """
        Generate comparison chart for multiple algorithms
        
        Args:
            algorithms_data: Dict with algorithm names as keys and 
                           (gantt_data, processes, metrics) as values
        """
        fig, axes = plt.subplots(len(algorithms_data), 1, figsize=(14, 4 * len(algorithms_data)))
        if len(algorithms_data) == 1:
            axes = [axes]
        
        fig.suptitle('Scheduling Algorithms Comparison', fontsize=16, fontweight='bold')
        
        for idx, (algo_name, (gantt_data, processes, metrics)) in enumerate(algorithms_data.items()):
            ax = axes[idx]
            
            if not gantt_data:
                ax.text(0.5, 0.5, f"No data for {algo_name}", 
                       ha='center', va='center', transform=ax.transAxes)
                continue
            
            # Create mapping from process to color
            process_colors = {}
            for i, process in enumerate(processes):
                process_colors[process.pid] = self.colors[i % len(self.colors)]
            
            # Plot Gantt chart bars
            for i, entry in enumerate(gantt_data):
                process = entry['process']
                start = entry['start_time']
                duration = entry['end_time'] - entry['start_time']
                
                rect = patches.Rectangle((start, i), duration, 0.8, 
                                       linewidth=1, edgecolor='black',
                                       facecolor=process_colors[process.pid],
                                       alpha=0.7)
                ax.add_patch(rect)
                
                # Add process label
                ax.text(start + duration/2, i + 0.4, f"P{process.pid}", 
                       ha='center', va='center', fontweight='bold', fontsize=8)
            
            # Set subplot properties
            max_time = max(entry['end_time'] for entry in gantt_data)
            ax.set_xlim(0, max_time + 1)
            ax.set_ylim(0, len(gantt_data))
            ax.set_title(f'{algo_name} '
                        f'(Avg Wait: {metrics["waiting_time"]:.2f}, '
                        f'Throughput: {metrics["throughput"]:.2f})', 
                        fontweight='bold')
            ax.set_xlabel('Time Units')
            ax.set_ylabel('Processes')
            ax.grid(True, alpha=0.3, axis='x')
        
        plt.tight_layout()
        return fig
    
    def save_chart(self, filename, dpi=300):
        """Save the current chart to file"""
        if self.fig:
            self.fig.savefig(filename, dpi=dpi, bbox_inches='tight')
            print(f"Chart saved as {filename}")
    
    def show_chart(self):
        """Display the chart"""
        if self.fig:
            plt.show()


# Example usage
if __name__ == "__main__":
    # Test Gantt chart generation
    from core.process import Process
    
    # Create sample processes
    processes = [
        Process(1, 0, 5, 2, "Process A"),
        Process(2, 1, 3, 1, "Process B"),
        Process(3, 2, 2, 3, "Process C")
    ]
    
    # Sample Gantt data
    gantt_data = [
        {'process': processes[0], 'start_time': 0, 'end_time': 2},
        {'process': processes[1], 'start_time': 2, 'end_time': 4},
        {'process': processes[0], 'start_time': 4, 'end_time': 7},
        {'process': processes[2], 'start_time': 7, 'end_time': 9},
        {'process': processes[1], 'start_time': 9, 'end_time': 10}
    ]
    
    # Sample metrics
    metrics = {
        'turnaround_time': 8.67,
        'waiting_time': 4.67,
        'response_time': 2.33,
        'throughput': 0.3,
        'cpu_utilization': 90.0,
        'context_switches': 4
    }
    
    # Generate chart
    gantt = GanttChart()
    gantt.generate_gantt_chart(gantt_data, processes, metrics, "Test Scheduling")
    gantt.show_chart()