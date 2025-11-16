"""
Simple but functional GUI for ProMon
"""

import tkinter as tk
from tkinter import ttk, messagebox
import threading
import time

class MainApp:
    def __init__(self, root):
        self.root = root
        self.setup_window()
        
        # Initialize components
        self.process_manager = None
        self.scheduler = None
        self.monitoring = True
        
        self.setup_components()
        self.create_widgets()
        self.start_monitoring()
        
    def setup_window(self):
        self.root.title("ProMon - System Process Monitor")
        self.root.geometry("1200x700")
        
    def setup_components(self):
        """Initialize core components"""
        try:
            from simulation.process_manager import RealProcessManager
            from core.scheduler import Scheduler
            
            self.process_manager = RealProcessManager()
            self.scheduler = Scheduler()
            
        except ImportError as e:
            messagebox.showerror("Error", f"Failed to load components: {e}")
            raise
    
    def create_widgets(self):
        """Create the main interface"""
        # Create notebook for tabs
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # System Monitor Tab
        self.system_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.system_frame, text="System Monitor")
        
        # Scheduling Simulator Tab  
        self.sim_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.sim_frame, text="Scheduling Algorithms")
        
        # Visual Scheduling Tab
        self.setup_visual_scheduling_tab()
        
        self.setup_system_tab()
        self.setup_simulation_tab()
        
        # Status bar
        self.status_var = tk.StringVar(value="Ready")
        status_bar = ttk.Label(self.root, textvariable=self.status_var, relief='sunken')
        status_bar.pack(fill='x', side='bottom')
        
    def setup_system_tab(self):
        """Setup system monitoring tab"""
        # System stats frame
        stats_frame = ttk.LabelFrame(self.system_frame, text="System Statistics", padding="10")
        stats_frame.pack(fill='x', padx=10, pady=5)
        
        self.cpu_var = tk.StringVar(value="CPU: --%")
        self.memory_var = tk.StringVar(value="Memory: --%") 
        self.process_var = tk.StringVar(value="Processes: --")
        
        ttk.Label(stats_frame, textvariable=self.cpu_var, font=('Arial', 12)).grid(row=0, column=0, sticky='w')
        ttk.Label(stats_frame, textvariable=self.memory_var, font=('Arial', 12)).grid(row=0, column=1, sticky='w', padx=20)
        ttk.Label(stats_frame, textvariable=self.process_var, font=('Arial', 12)).grid(row=0, column=2, sticky='w')
        
        # Control buttons
        btn_frame = ttk.Frame(stats_frame)
        btn_frame.grid(row=1, column=0, columnspan=3, pady=10, sticky='w')
        
        ttk.Button(btn_frame, text="Refresh", command=self.refresh_processes).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="Top CPU", command=lambda: self.show_top('cpu')).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="Top Memory", command=lambda: self.show_top('memory')).pack(side='left', padx=5)
        
        # Processes treeview
        tree_frame = ttk.LabelFrame(self.system_frame, text="Running Processes", padding="10")
        tree_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        columns = ('PID', 'Name', 'CPU%', 'Memory%', 'Status')
        self.process_tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=20)
        
        for col in columns:
            self.process_tree.heading(col, text=col)
            self.process_tree.column(col, width=100)
            
        self.process_tree.column('Name', width=200)
        self.process_tree.column('Status', width=100)
        
        self.process_tree.pack(fill='both', expand=True)
        
    def setup_simulation_tab(self):
        """Setup scheduling tab"""
        # Controls frame
        control_frame = ttk.LabelFrame(self.sim_frame, text="Simulation Controls", padding="10")
        control_frame.pack(fill='x', padx=10, pady=5)
        
        # Algorithm selection
        ttk.Label(control_frame, text="Algorithm:").grid(row=0, column=0, sticky='w')
        self.algo_var = tk.StringVar(value="ROUND_ROBIN")
        algo_combo = ttk.Combobox(control_frame, textvariable=self.algo_var, 
                                 values=["ROUND_ROBIN", "FCFS", "SJF", "PRIORITY"])
        algo_combo.grid(row=0, column=1, sticky='w', padx=5)
        
        # Time quantum
        ttk.Label(control_frame, text="Time Quantum:").grid(row=0, column=2, sticky='w', padx=20)
        self.quantum_var = tk.IntVar(value=2)
        ttk.Spinbox(control_frame, from_=1, to=10, textvariable=self.quantum_var, width=5).grid(row=0, column=3, sticky='w')
        
        # Run button
        ttk.Button(control_frame, text=" Run ", command=self.run_simulation).grid(row=0, column=4, padx=20)
        
        # Results area
        results_frame = ttk.LabelFrame(self.sim_frame, text="Simulation Results", padding="10")
        results_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        self.results_text = tk.Text(results_frame, height=20, wrap='word', font=('Consolas', 9))
        self.results_text.pack(fill='both', expand=True)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(results_frame, orient='vertical', command=self.results_text.yview)
        scrollbar.pack(side='right', fill='y')
        self.results_text.configure(yscrollcommand=scrollbar.set)
        
    def setup_visual_scheduling_tab(self):
        """Setup visual scheduling tab with scrollable panels"""
        self.visual_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.visual_frame, text="Visual Scheduling")
    
    # Compact controls
        control_frame = ttk.LabelFrame(self.visual_frame, text="Simulation Controls", padding="6")
        control_frame.pack(fill='x', padx=6, pady=3)
    
    # First row: Algorithm and quantum
        row1_frame = ttk.Frame(control_frame)
        row1_frame.pack(fill='x', pady=2)
    
        ttk.Label(row1_frame, text="Algorithm:", font=('Arial', 9, 'bold')).pack(side='left', padx=5)
        self.visual_algo_var = tk.StringVar(value="ROUND_ROBIN")
        algo_combo = ttk.Combobox(row1_frame, textvariable=self.visual_algo_var,
                             values=["ROUND_ROBIN", "FCFS", "SJF", "PRIORITY"],
                             state='readonly', width=12, font=('Arial', 9))
        algo_combo.pack(side='left', padx=5)
    
        ttk.Label(row1_frame, text="Time Quantum:", font=('Arial', 9, 'bold')).pack(side='left', padx=10)
        self.visual_quantum_var = tk.IntVar(value=3)
        quantum_spin = ttk.Spinbox(row1_frame, from_=1, to=10, textvariable=self.visual_quantum_var, 
                              width=4, font=('Arial', 9))
        quantum_spin.pack(side='left', padx=5)
    
    # Second row: Buttons
        row2_frame = ttk.Frame(control_frame)
        row2_frame.pack(fill='x', pady=2)
    
        ttk.Button(row2_frame, text="Run Visual Simulation", 
               command=self.run_visual_simulation).pack(side='left', padx=3)
        ttk.Button(row2_frame, text="Clear All", 
               command=self.clear_visualization).pack(side='left', padx=3)
        ttk.Button(row2_frame, text="Screenshot", 
               command=self.take_screenshot).pack(side='left', padx=3)
    
    # Initialize scrollable visual scheduler
        try:
            from simulation.visual_scheduler import ScrollableVisualScheduler
            self.visual_scheduler = ScrollableVisualScheduler(self.visual_frame)
        except ImportError as e:
            error_label = ttk.Label(self.visual_frame, 
                               text=f"Visual scheduler not available: {e}", 
                               foreground='red', font=('Arial', 10))
            error_label.pack(pady=20)

    def run_visual_simulation(self):
        """Run visual scheduling simulation"""
        if not hasattr(self, 'process_manager') or not self.process_manager.simulated_processes:
            messagebox.showwarning("Warning", "No processes available for simulation!\nPlease scan system processes first.")
            return
        
        try:
            # Get processes and run simulation
            processes = self.process_manager.simulated_processes.copy()
            algorithm = self.visual_algo_var.get()
            time_quantum = self.visual_quantum_var.get()
            
            self.scheduler.time_quantum = time_quantum
            
            # Run simulation based on selected algorithm
            if algorithm == "ROUND_ROBIN":
                completed, gantt_data = self.scheduler.schedule_round_robin(processes)
            elif algorithm == "FCFS":
                completed, gantt_data = self.scheduler.schedule_fcfs(processes)
            elif algorithm == "SJF":
                completed, gantt_data = self.scheduler.schedule_sjf(processes)
            elif algorithm == "PRIORITY":
                completed, gantt_data = self.scheduler.schedule_priority(processes)
            elif algorithm == "SRTF":
                completed, gantt_data = self.scheduler.schedule_srtf(processes)
            else:
                completed, gantt_data = self.scheduler.schedule_round_robin(processes)
            
            # Visualize the results
            if hasattr(self, 'visual_scheduler'):
                self.visual_scheduler.visualize_scheduling(gantt_data, completed, algorithm, time_quantum)
                self.update_status(f"Visual {algorithm} simulation completed!")
            else:
                messagebox.showerror("Error", "Visual scheduler not initialized")
            
        except Exception as e:
            messagebox.showerror("Error", f"Visual simulation failed: {e}")

    def clear_visualization(self):
        """Clear the visualization"""
        if hasattr(self, 'visual_scheduler'):
            self.visual_scheduler.clear_visualization()
            self.update_status("Visualization cleared")

    def take_screenshot(self):
        """Take screenshot of visualization"""
        if hasattr(self, 'visual_scheduler'):
            try:
                from tkinter import filedialog
                filename = filedialog.asksaveasfilename(
                    defaultextension=".png",
                    filetypes=[("PNG files", "*.png"), ("All files", "*.*")],
                    title="Save Visualization"
                )
                if filename:
                    self.visual_scheduler.fig.savefig(filename, dpi=300, bbox_inches='tight')
                    self.update_status(f"Visualization saved as {filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save screenshot: {e}")
        
    def start_monitoring(self):
        """Start the monitoring thread"""
        self.monitoring = True
        self.refresh_processes()
        
    def refresh_processes(self):
        """Refresh process list"""
        if not self.process_manager:
            return
            
        try:
            real_processes, simulated_processes = self.process_manager.refresh()
            self.update_system_stats()
            self.update_process_tree(real_processes[:50])  # Show top 50
            self.status_var.set(f"Monitoring {len(real_processes)} processes")
            
        except Exception as e:
            self.status_var.set(f"Error: {e}")
            
    def update_system_stats(self):
        """Update system statistics display"""
        stats = self.process_manager.get_system_stats()
        self.cpu_var.set(f"CPU: {stats.get('cpu_percent', 0):.1f}%")
        self.memory_var.set(f"Memory: {stats.get('memory_percent', 0):.1f}%")
        self.process_var.set(f"Processes: {stats.get('total_processes', 0)}")
        
    def update_process_tree(self, processes):
        """Update the process treeview"""
        for item in self.process_tree.get_children():
            self.process_tree.delete(item)
            
        for proc in processes:
            self.process_tree.insert('', 'end', values=(
                proc['pid'],
                proc['name'][:30],
                f"{proc['cpu_percent']:.1f}%",
                f"{proc['memory_percent']:.1f}%",
                proc['status']
            ))
            
    def show_top(self, sort_by):
        """Show top processes by CPU or memory"""
        if not self.process_manager:
            return
            
        top_processes = self.process_manager.get_top_processes(by=sort_by, count=30)
        self.update_process_tree(top_processes)
        self.status_var.set(f"Showing top 30 processes by {sort_by}")
        
    def run_simulation(self):
        """Run scheduling simulation"""
        if not self.process_manager or not self.process_manager.simulated_processes:
            messagebox.showwarning("Warning", "No processes available for simulation!")
            return
            
        try:
            self.scheduler.time_quantum = self.quantum_var.get()
            algorithm = self.algo_var.get()
            
            if algorithm == "ROUND_ROBIN":
                completed, gantt_data = self.scheduler.schedule_round_robin(self.process_manager.simulated_processes)
            elif algorithm == "FCFS":
                completed, gantt_data = self.scheduler.schedule_fcfs(self.process_manager.simulated_processes)
            elif algorithm == "SJF":
                completed, gantt_data = self.scheduler.schedule_sjf(self.process_manager.simulated_processes)
            elif algorithm == "PRIORITY":
                completed, gantt_data = self.scheduler.schedule_priority(self.process_manager.simulated_processes)
            else:
                completed, gantt_data = self.scheduler.schedule_round_robin(self.process_manager.simulated_processes)
                
            self.display_results(completed, gantt_data, algorithm)
            
        except Exception as e:
            messagebox.showerror("Error", f"Simulation failed: {e}")
            
    def display_results(self, completed, gantt_data, algorithm):
        """Display simulation results"""
        self.results_text.delete(1.0, tk.END)
        
        # Header
        self.results_text.insert(tk.END, f"SCHEDULING SIMULATION RESULTS\n")
        self.results_text.insert(tk.END, "="*50 + "\n\n")
        self.results_text.insert(tk.END, f"Algorithm: {algorithm}\n")
        self.results_text.insert(tk.END, f"Time Quantum: {self.quantum_var.get()}\n")
        self.results_text.insert(tk.END, f"Processes Simulated: {len(completed)}\n\n")
        
        # Gantt Chart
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
            
        # Metrics
        if completed:
            avg_wait = sum(p.waiting_time for p in completed) / len(completed)
            avg_turnaround = sum(p.turnaround_time for p in completed) / len(completed)
            
            self.results_text.insert(tk.END, "\nPERFORMANCE METRICS:\n")
            self.results_text.insert(tk.END, "-"*40 + "\n")
            self.results_text.insert(tk.END, f"Average Waiting Time: {avg_wait:.2f} units\n")
            self.results_text.insert(tk.END, f"Average Turnaround Time: {avg_turnaround:.2f} units\n")
            self.results_text.insert(tk.END, f"Total Simulation Time: {current_time} units\n")
            
        self.status_var.set(f"{algorithm} simulation completed!")

    def update_status(self, message):
        """Update status bar"""
        self.status_var.set(message)