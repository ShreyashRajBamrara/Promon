"""
Process control panel for creating and managing processes
"""

import tkinter as tk
from tkinter import ttk, messagebox
from core.process import Process

class ControlsPanel:
    """Panel for process creation and control"""
    
    def __init__(self, root, main_app):
        self.root = root
        self.main_app = main_app
        self.process_counter = 1
        
        self.create_widgets()
        
    def create_widgets(self):
        """Create control panel widgets"""
        self.frame = ttk.LabelFrame(self.root, text="⚙️ Process Controls", padding="10")
        
        # Process creation section
        create_frame = ttk.LabelFrame(self.frame, text="Create New Process", padding="5")
        create_frame.grid(row=0, column=0, sticky='ew', pady=(0, 10))
        
        # Process name
        ttk.Label(create_frame, text="Process Name:").grid(row=0, column=0, sticky='w', pady=2)
        self.name_var = tk.StringVar(value=f"Process-{self.process_counter}")
        self.name_entry = ttk.Entry(create_frame, textvariable=self.name_var, width=20)
        self.name_entry.grid(row=0, column=1, sticky='ew', padx=(5, 0), pady=2)
        
        # Arrival time
        ttk.Label(create_frame, text="Arrival Time:").grid(row=1, column=0, sticky='w', pady=2)
        self.arrival_var = tk.IntVar(value=0)
        self.arrival_spinbox = ttk.Spinbox(
            create_frame, 
            from_=0, 
            to=100, 
            textvariable=self.arrival_var,
            width=8
        )
        self.arrival_spinbox.grid(row=1, column=1, sticky='w', padx=(5, 0), pady=2)
        
        # Burst time
        ttk.Label(create_frame, text="Burst Time:").grid(row=2, column=0, sticky='w', pady=2)
        self.burst_var = tk.IntVar(value=5)
        self.burst_spinbox = ttk.Spinbox(
            create_frame, 
            from_=1, 
            to=50, 
            textvariable=self.burst_var,
            width=8
        )
        self.burst_spinbox.grid(row=2, column=1, sticky='w', padx=(5, 0), pady=2)
        
        # Priority
        ttk.Label(create_frame, text="Priority:").grid(row=3, column=0, sticky='w', pady=2)
        self.priority_var = tk.IntVar(value=3)
        self.priority_spinbox = ttk.Spinbox(
            create_frame, 
            from_=1, 
            to=10, 
            textvariable=self.priority_var,
            width=8
        )
        self.priority_spinbox.grid(row=3, column=1, sticky='w', padx=(5, 0), pady=2)
        ttk.Label(create_frame, text="(1=Highest)").grid(row=3, column=2, sticky='w', padx=(5, 0), pady=2)
        
        # Create process button
        self.create_btn = ttk.Button(
            create_frame,
            text="➕ Create Process",
            command=self.create_process,
            style='Custom.TButton'
        )
        self.create_btn.grid(row=4, column=0, columnspan=2, pady=(10, 5), sticky='ew')
        
        # Quick add preset processes
        preset_frame = ttk.LabelFrame(self.frame, text="Quick Add Presets", padding="5")
        preset_frame.grid(row=1, column=0, sticky='ew', pady=(0, 10))
        
        preset_buttons_frame = ttk.Frame(preset_frame)
        preset_buttons_frame.grid(row=0, column=0, sticky='ew')
        
        presets = [
            ("Short Task (3 units)", 0, 3, 2),
            ("Medium Task (5 units)", 0, 5, 3),
            ("Long Task (8 units)", 0, 8, 4),
            ("High Priority", 0, 4, 1)
        ]
        
        for i, (name, arrival, burst, priority) in enumerate(presets):
            btn = ttk.Button(
                preset_buttons_frame,
                text=name,
                command=lambda a=arrival, b=burst, p=priority: self.create_preset_process(a, b, p),
                width=15
            )
            btn.grid(row=i//2, column=i%2, padx=2, pady=2, sticky='ew')
        
        # Simulation control section
        sim_frame = ttk.LabelFrame(self.frame, text="Control", padding="5")
        sim_frame.grid(row=2, column=0, sticky='ew', pady=(0, 10))
        
        self.start_btn = ttk.Button(
            sim_frame,
            text="🚀 Execute",
            command=self.start_simulation,
            style='Accent.TButton'
        )
        self.start_btn.grid(row=0, column=0, padx=2, pady=5, sticky='ew')
        
        self.clear_btn = ttk.Button(
            sim_frame,
            text="🗑️ Clear All",
            command=self.clear_all_processes
        )
        self.clear_btn.grid(row=0, column=1, padx=2, pady=5, sticky='ew')
        
        # Process list section
        list_frame = ttk.LabelFrame(self.frame, text="Current Processes", padding="5")
        list_frame.grid(row=3, column=0, sticky='nsew')
        
        # Create treeview for processes
        columns = ('PID', 'Name', 'Arrival', 'Burst', 'Priority', 'Status')
        self.process_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=8)
        
        # Define headings
        for col in columns:
            self.process_tree.heading(col, text=col)
            self.process_tree.column(col, width=60)
        
        self.process_tree.column('Name', width=80)
        self.process_tree.column('Status', width=80)
        
        # Add scrollbar
        tree_scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=self.process_tree.yview)
        self.process_tree.configure(yscrollcommand=tree_scrollbar.set)
        
        # Pack treeview and scrollbar
        self.process_tree.grid(row=0, column=0, sticky='nsew')
        tree_scrollbar.grid(row=0, column=1, sticky='ns')
        
        # Process control buttons
        control_buttons_frame = ttk.Frame(list_frame)
        control_buttons_frame.grid(row=1, column=0, columnspan=2, pady=(5, 0), sticky='ew')
        
        self.pause_btn = ttk.Button(
            control_buttons_frame,
            text="⏸️ Pause",
            command=self.pause_selected_process,
            state='disabled'
        )
        self.pause_btn.grid(row=0, column=0, padx=2, sticky='ew')
        
        self.resume_btn = ttk.Button(
            control_buttons_frame,
            text="▶️ Resume",
            command=self.resume_selected_process,
            state='disabled'
        )
        self.resume_btn.grid(row=0, column=1, padx=2, sticky='ew')
        
        self.terminate_btn = ttk.Button(
            control_buttons_frame,
            text="❌ Terminate",
            command=self.terminate_selected_process,
            state='disabled'
        )
        self.terminate_btn.grid(row=0, column=2, padx=2, sticky='ew')
        
        # Bind treeview selection
        self.process_tree.bind('<<TreeviewSelect>>', self.on_tree_selection)
        
        # Configure grid weights
        self.frame.grid_columnconfigure(0, weight=1)
        create_frame.grid_columnconfigure(1, weight=1)
        preset_buttons_frame.grid_columnconfigure(0, weight=1)
        preset_buttons_frame.grid_columnconfigure(1, weight=1)
        sim_frame.grid_columnconfigure(0, weight=1)
        sim_frame.grid_columnconfigure(1, weight=1)
        list_frame.grid_rowconfigure(0, weight=1)
        list_frame.grid_columnconfigure(0, weight=1)
        control_buttons_frame.grid_columnconfigure(0, weight=1)
        control_buttons_frame.grid_columnconfigure(1, weight=1)
        control_buttons_frame.grid_columnconfigure(2, weight=1)
        
    def create_process(self):
        """Create a new process with specified parameters"""
        try:
            name = self.name_var.get().strip()
            if not name:
                name = f"Process-{self.process_counter}"
            
            arrival = int(self.arrival_var.get())
            burst = int(self.burst_var.get())
            priority = int(self.priority_var.get())
            
            if burst <= 0:
                messagebox.showerror("Error", "Burst time must be positive!")
                return
            
            # Create process
            process = self.main_app.process_manager.create_simulated_process(
                arrival_time=arrival,
                burst_time=burst,
                priority=priority,
                name=name
            )
            
            # Update UI
            self.process_counter += 1
            self.name_var.set(f"Process-{self.process_counter}")
            self.update_process_list()
            self.main_app.on_process_created(process)
            
        except ValueError as e:
            messagebox.showerror("Error", "Please enter valid numeric values!")
            
    def create_preset_process(self, arrival, burst, priority):
        """Create a preset process"""
        name = f"Process-{self.process_counter}"
        process = self.main_app.process_manager.create_simulated_process(
            arrival_time=arrival,
            burst_time=burst,
            priority=priority,
            name=name
        )
        
        self.process_counter += 1
        self.name_var.set(f"Process-{self.process_counter}")
        self.update_process_list()
        self.main_app.on_process_created(process)
        
    def start_simulation(self):
        """Start the scheduling simulation"""
        self.main_app.on_simulation_start()
        
    def clear_all_processes(self):
        """Clear all processes"""
        if self.main_app.process_manager.processes:
            result = messagebox.askyesno(
                "Clear All Processes",
                "Are you sure you want to remove all processes?"
            )
            if result:
                self.main_app.on_process_control("clear_all")
                self.process_counter = 1
                self.name_var.set(f"Process-{self.process_counter}")
                self.update_process_list()
                
    def pause_selected_process(self):
        """Pause the selected process"""
        selected = self.get_selected_process()
        if selected:
            self.main_app.on_process_control("pause", selected)
            self.update_process_list()
            
    def resume_selected_process(self):
        """Resume the selected process"""
        selected = self.get_selected_process()
        if selected:
            self.main_app.on_process_control("resume", selected)
            self.update_process_list()
            
    def terminate_selected_process(self):
        """Terminate the selected process"""
        selected = self.get_selected_process()
        if selected:
            result = messagebox.askyesno(
                "Terminate Process",
                f"Are you sure you want to terminate {selected.process_name}?"
            )
            if result:
                self.main_app.on_process_control("terminate", selected)
                self.update_process_list()
                
    def get_selected_process(self):
        """Get the currently selected process from treeview"""
        selection = self.process_tree.selection()
        if selection:
            item = selection[0]
            pid = int(self.process_tree.item(item, 'values')[0])
            
            # Find process by PID
            for process in self.main_app.process_manager.processes:
                if process.pid == pid:
                    return process
        return None
        
    def on_tree_selection(self, event):
        """Handle treeview selection change"""
        selected = self.get_selected_process()
        if selected:
            self.pause_btn.config(state='normal')
            self.resume_btn.config(state='normal')
            self.terminate_btn.config(state='normal')
        else:
            self.pause_btn.config(state='disabled')
            self.resume_btn.config(state='disabled')
            self.terminate_btn.config(state='disabled')
            
    def update_process_list(self):
        """Update the process list treeview"""
        # Clear current items
        for item in self.process_tree.get_children():
            self.process_tree.delete(item)
            
        # Add processes
        for process in self.main_app.process_manager.processes:
            self.process_tree.insert('', 'end', values=(
                process.pid,
                process.process_name,
                process.arrival_time,
                process.burst_time,
                process.priority,
                process.status
            ))