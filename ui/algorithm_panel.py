"""
Algorithm selection panel for scheduling algorithms
"""

import tkinter as tk
from tkinter import ttk
from core.scheduler import SchedulingAlgorithm

class AlgorithmPanel:
    """Panel for algorithm selection and configuration"""
    
    def __init__(self, root, main_app):
        self.root = root
        self.main_app = main_app
        
        self.create_widgets()
        
    def create_widgets(self):
        """Create algorithm panel widgets"""
        self.frame = ttk.LabelFrame(self.root, text="Scheduling Algorithm", padding="10")
        
        # Algorithm selection
        ttk.Label(self.frame, text="Select Algorithm:", font=('Arial', 10, 'bold')).grid(
            row=0, column=0, sticky='w', pady=(0, 10)
        )
        
        self.algorithm_var = tk.StringVar(value=SchedulingAlgorithm.ROUND_ROBIN.value)
        self.algorithm_combo = ttk.Combobox(
            self.frame,
            textvariable=self.algorithm_var,
            values=[algo.value for algo in SchedulingAlgorithm],
            state='readonly',
            width=25
        )
        self.algorithm_combo.grid(row=1, column=0, sticky='ew', pady=(0, 15))
        self.algorithm_combo.bind('<<ComboboxSelected>>', self.on_algorithm_change)
        
        # Time quantum setting (for RR and Hybrid)
        self.quantum_frame = ttk.Frame(self.frame)
        self.quantum_frame.grid(row=2, column=0, sticky='ew', pady=(0, 15))
        
        ttk.Label(self.quantum_frame, text="Time Quantum:").grid(row=0, column=0, sticky='w')
        
        self.quantum_var = tk.IntVar(value=2)
        self.quantum_spinbox = ttk.Spinbox(
            self.quantum_frame,
            from_=1,
            to=10,
            textvariable=self.quantum_var,
            width=5,
            command=self.on_quantum_change
        )
        self.quantum_spinbox.grid(row=0, column=1, padx=(10, 0))
        self.quantum_spinbox.bind('<Return>', self.on_quantum_change)
        
        # Algorithm description
        self.desc_frame = ttk.LabelFrame(self.frame, text="Algorithm Description", padding="5")
        self.desc_frame.grid(row=3, column=0, sticky='ew', pady=(0, 10))
        
        self.desc_text = tk.Text(
            self.desc_frame,
            height=8,
            width=35,
            wrap='word',
            font=('Arial', 9),
            bg='#f9f9f9',
            relief='flat'
        )
        self.desc_text.grid(row=0, column=0, sticky='nsew')
        
        # Add scrollbar to description
        desc_scrollbar = ttk.Scrollbar(self.desc_frame, orient='vertical', command=self.desc_text.yview)
        desc_scrollbar.grid(row=0, column=1, sticky='ns')
        self.desc_text.configure(yscrollcommand=desc_scrollbar.set)
        
        # Make description read-only
        self.desc_text.config(state='disabled')
        
        # Current configuration display
        self.config_frame = ttk.LabelFrame(self.frame, text="Current Configuration", padding="5")
        self.config_frame.grid(row=4, column=0, sticky='ew')
        
        self.config_var = tk.StringVar()
        self.config_label = ttk.Label(
            self.config_frame,
            textvariable=self.config_var,
            background='#e8f4fd',
            relief='solid',
            padding=(5, 5)
        )
        self.config_label.grid(row=0, column=0, sticky='ew')
        
        # Configure grid weights
        self.frame.grid_columnconfigure(0, weight=1)
        self.desc_frame.grid_columnconfigure(0, weight=1)
        self.desc_frame.grid_rowconfigure(0, weight=1)
        self.config_frame.grid_columnconfigure(0, weight=1)
        
        # Initialize descriptions
        self.update_algorithm_description()
        self.update_config_display()
        
    def on_algorithm_change(self, event=None):
        """Handle algorithm selection change"""
        algorithm = self.algorithm_var.get()
        self.main_app.on_algorithm_change(algorithm)
        self.update_algorithm_description()
        self.update_config_display()
        
    def on_quantum_change(self, event=None):
        """Handle time quantum change"""
        try:
            quantum = int(self.quantum_var.get())
            if quantum < 1:
                quantum = 1
                self.quantum_var.set(1)
            self.main_app.on_time_quantum_change(quantum)
            self.update_config_display()
        except ValueError:
            self.quantum_var.set(2)
            
    def update_algorithm_description(self):
        """Update algorithm description text"""
        algorithm = self.algorithm_var.get()
        descriptions = {
            SchedulingAlgorithm.FCFS.value: (
                "First Come First Serve (FCFS)\n\n"
                "• Non-preemptive scheduling\n"
                "• Processes executed in arrival order\n"
                "• Simple but can cause convoy effect\n"
                "• Poor for time-sharing systems\n\n"
                "Use Case: Batch processing systems"
            ),
            SchedulingAlgorithm.SJF.value: (
                "Shortest Job First (SJF)\n\n"
                "• Non-preemptive scheduling\n"
                "• Process with smallest burst time runs first\n"
                "• Optimal for minimizing waiting time\n"
                "• Requires knowing burst times in advance\n\n"
                "Use Case: Batch systems where run times are known"
            ),
            SchedulingAlgorithm.SRTF.value: (
                "Shortest Remaining Time First (SRTF)\n\n"
                "• Preemptive version of SJF\n"
                "• Always runs process with smallest remaining time\n"
                "• Better response than SJF\n"
                "• Can cause starvation\n\n"
                "Use Case: Interactive systems"
            ),
            SchedulingAlgorithm.PRIORITY.value: (
                "Priority Scheduling\n\n"
                "• Processes executed based on priority\n"
                "• Lower number = higher priority\n"
                "• Can be preemptive or non-preemptive\n"
                "• May cause starvation of low-priority processes\n\n"
                "Use Case: Real-time systems"
            ),
            SchedulingAlgorithm.ROUND_ROBIN.value: (
                "Round Robin (RR)\n\n"
                "• Preemptive scheduling\n"
                "• Each process gets time quantum\n"
                "• Fair allocation of CPU time\n"
                "• Good for time-sharing systems\n"
                "• Performance depends on time quantum size\n\n"
                "Use Case: General purpose, time-sharing systems"
            ),
            SchedulingAlgorithm.HYBRID.value: (
                "Hybrid (RR + Priority)\n\n"
                "• Combines Round Robin and Priority\n"
                "• High-priority processes use Priority scheduling\n"
                "• Normal processes use Round Robin\n"
                "• Balances fairness and priority\n"
                "• Good for mixed workload systems\n\n"
                "Use Case: Modern operating systems"
            )
        }
        
        description = descriptions.get(algorithm, "Select an algorithm to see its description.")
        
        self.desc_text.config(state='normal')
        self.desc_text.delete(1.0, tk.END)
        self.desc_text.insert(1.0, description)
        self.desc_text.config(state='disabled')
        
    def update_config_display(self):
        """Update current configuration display"""
        algorithm = self.algorithm_var.get()
        quantum = self.quantum_var.get()
        
        if algorithm in [SchedulingAlgorithm.ROUND_ROBIN.value, SchedulingAlgorithm.HYBRID.value]:
            config_text = f"Algorithm: {algorithm} | Time Quantum: {quantum}"
        else:
            config_text = f"Algorithm: {algorithm}"
            
        self.config_var.set(config_text)
        
    def get_selected_algorithm(self):
        """Get currently selected algorithm"""
        return self.algorithm_var.get()
        
    def get_time_quantum(self):
        """Get current time quantum"""
        return int(self.quantum_var.get())