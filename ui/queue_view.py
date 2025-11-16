"""
Ready queue visualization panel
"""

import tkinter as tk
from tkinter import ttk
import tkinter.font as tkFont

class QueueView:
    """Visualization panel for ready queue and process states"""
    
    def __init__(self, root, main_app):
        self.root = root
        self.main_app = main_app
        
        self.create_widgets()
        
    def create_widgets(self):
        """Create queue view widgets"""
        self.frame = ttk.LabelFrame(self.root, text="Process Queues", padding="10")
        
        # Create notebook for different views
        self.notebook = ttk.Notebook(self.frame)
        self.notebook.grid(row=0, column=0, sticky='nsew')
        
        # Ready Queue tab
        self.ready_frame = ttk.Frame(self.notebook, padding="5")
        self.notebook.add(self.ready_frame, text="Ready Queue")
        
        # Running Process tab
        self.running_frame = ttk.Frame(self.notebook, padding="5")
        self.notebook.add(self.running_frame, text="Running Process")
        
        # Completed Processes tab
        self.completed_frame = ttk.Frame(self.notebook, padding="5")
        self.notebook.add(self.completed_frame, text="Completed")
        
        # Statistics tab
        self.stats_frame = ttk.Frame(self.notebook, padding="5")
        self.notebook.add(self.stats_frame, text="Statistics")
        
        # Setup each tab
        self.setup_ready_queue_tab()
        self.setup_running_tab()
        self.setup_completed_tab()
        self.setup_statistics_tab()
        
        # Configure grid weights
        self.frame.grid_rowconfigure(0, weight=1)
        self.frame.grid_columnconfigure(0, weight=1)
        
    def setup_ready_queue_tab(self):
        """Setup ready queue visualization"""
        # Title
        ttk.Label(self.ready_frame, text="Ready Processes Queue", 
                 font=('Arial', 11, 'bold')).grid(row=0, column=0, sticky='w', pady=(0, 10))
        
        # Queue visualization canvas
        self.queue_canvas = tk.Canvas(
            self.ready_frame, 
            bg='white',
            relief='solid',
            borderwidth=1,
            height=150
        )
        self.queue_canvas.grid(row=1, column=0, sticky='ew', pady=(0, 10))
        
        # Ready processes list
        ttk.Label(self.ready_frame, text="Process Details:", 
                 font=('Arial', 10, 'bold')).grid(row=2, column=0, sticky='w', pady=(0, 5))
        
        # Treeview for ready processes
        columns = ('PID', 'Name', 'Arrival', 'Burst', 'Remaining', 'Priority')
        self.ready_tree = ttk.Treeview(self.ready_frame, columns=columns, show='headings', height=6)
        
        for col in columns:
            self.ready_tree.heading(col, text=col)
            self.ready_tree.column(col, width=70)
        
        self.ready_tree.column('Name', width=90)
        
        self.ready_tree.grid(row=3, column=0, sticky='nsew')
        
        # Add scrollbar
        ready_scrollbar = ttk.Scrollbar(self.ready_frame, orient='vertical', command=self.ready_tree.yview)
        self.ready_tree.configure(yscrollcommand=ready_scrollbar.set)
        ready_scrollbar.grid(row=3, column=1, sticky='ns')
        
        # Configure grid weights
        self.ready_frame.grid_rowconfigure(3, weight=1)
        self.ready_frame.grid_columnconfigure(0, weight=1)
        
    def setup_running_tab(self):
        """Setup running process visualization"""
        # Current running process display
        ttk.Label(self.running_frame, text="Currently Running Process", 
                 font=('Arial', 11, 'bold')).grid(row=0, column=0, sticky='w', pady=(0, 10))
        
        # Running process box
        self.running_canvas = tk.Canvas(
            self.running_frame,
            bg='#e8f5e8',
            relief='solid',
            borderwidth=2,
            height=120
        )
        self.running_canvas.grid(row=1, column=0, sticky='ew', pady=(0, 10))
        
        # No process running text
        self.running_canvas.create_text(200, 60, text="No process running", 
                                      fill='gray', font=('Arial', 12, 'italic'))
        
        # Running process details
        self.running_details = tk.Text(
            self.running_frame,
            height=8,
            wrap='word',
            font=('Arial', 9),
            bg='#f9f9f9',
            relief='solid'
        )
        self.running_details.grid(row=2, column=0, sticky='nsew')
        self.running_details.insert(1.0, "No process currently running.")
        self.running_details.config(state='disabled')
        
        # Configure grid weights
        self.running_frame.grid_rowconfigure(2, weight=1)
        self.running_frame.grid_columnconfigure(0, weight=1)
        
    def setup_completed_tab(self):
        """Setup completed processes display"""
        ttk.Label(self.completed_frame, text="Completed Processes", 
                 font=('Arial', 11, 'bold')).grid(row=0, column=0, sticky='w', pady=(0, 10))
        
        # Treeview for completed processes
        columns = ('PID', 'Name', 'Arrival', 'Burst', 'Completion', 'Turnaround', 'Waiting')
        self.completed_tree = ttk.Treeview(self.completed_frame, columns=columns, show='headings', height=12)
        
        for col in columns:
            self.completed_tree.heading(col, text=col)
            self.completed_tree.column(col, width=75)
        
        self.completed_tree.column('Name', width=90)
        self.completed_tree.column('Turnaround', width=85)
        self.completed_tree.column('Waiting', width=75)
        
        self.completed_tree.grid(row=1, column=0, sticky='nsew')
        
        # Add scrollbar
        completed_scrollbar = ttk.Scrollbar(self.completed_frame, orient='vertical', command=self.completed_tree.yview)
        self.completed_tree.configure(yscrollcommand=completed_scrollbar.set)
        completed_scrollbar.grid(row=1, column=1, sticky='ns')
        
        # Configure grid weights
        self.completed_frame.grid_rowconfigure(1, weight=1)
        self.completed_frame.grid_columnconfigure(0, weight=1)
        
    def setup_statistics_tab(self):
        """Setup statistics display"""
        ttk.Label(self.stats_frame, text="Queue Statistics", 
                 font=('Arial', 11, 'bold')).grid(row=0, column=0, sticky='w', pady=(0, 10))
        
        # Statistics display
        self.stats_text = tk.Text(
            self.stats_frame,
            height=15,
            wrap='word',
            font=('Arial', 10),
            bg='#f0f8ff',
            relief='solid'
        )
        self.stats_text.grid(row=1, column=0, sticky='nsew')
        self.stats_text.insert(1.0, "No simulation data available.\nRun a simulation to see statistics.")
        self.stats_text.config(state='disabled')
        
        # Configure grid weights
        self.stats_frame.grid_rowconfigure(1, weight=1)
        self.stats_frame.grid_columnconfigure(0, weight=1)
        
    def update_display(self):
        """Update all queue displays"""
        self.update_ready_queue()
        self.update_running_process()
        self.update_completed_processes()
        self.update_statistics()
        
    def update_ready_queue(self):
        """Update ready queue visualization"""
        # Clear canvas
        self.queue_canvas.delete("all")
        
        # Get ready processes
        ready_processes = self.main_app.get_ready_processes()
        
        if not ready_processes:
            self.queue_canvas.create_text(200, 75, text="Ready Queue is Empty", 
                                        fill='gray', font=('Arial', 12, 'italic'))
            # Clear treeview
            for item in self.ready_tree.get_children():
                self.ready_tree.delete(item)
            return
        
        # Draw queue visualization
        x = 20
        y = 75
        box_width = 80
        box_height = 60
        
        for i, process in enumerate(ready_processes):
            # Draw process box
            color = self.get_process_color(process.priority)
            self.queue_canvas.create_rectangle(
                x, y - box_height//2, x + box_width, y + box_height//2,
                fill=color, outline='black', width=2
            )
            
            # Add process info
            self.queue_canvas.create_text(x + box_width//2, y - 15, 
                                        text=f"P{process.pid}", font=('Arial', 10, 'bold'))
            self.queue_canvas.create_text(x + box_width//2, y, 
                                        text=process.process_name, font=('Arial', 8))
            self.queue_canvas.create_text(x + box_width//2, y + 15, 
                                        text=f"Rem: {process.remaining_time}", font=('Arial', 8))
            
            # Draw arrow if not last
            if i < len(ready_processes) - 1:
                self.queue_canvas.create_line(x + box_width, y, x + box_width + 20, y, 
                                           arrow=tk.LAST, width=2)
            
            x += box_width + 30
        
        # Update treeview
        for item in self.ready_tree.get_children():
            self.ready_tree.delete(item)
            
        for process in ready_processes:
            self.ready_tree.insert('', 'end', values=(
                process.pid,
                process.process_name,
                process.arrival_time,
                process.burst_time,
                process.remaining_time,
                process.priority
            ))
            
    def update_running_process(self):
        """Update running process display"""
        # Clear canvas
        self.running_canvas.delete("all")
        
        # Get running processes
        running_processes = self.main_app.get_running_processes()
        
        if not running_processes:
            self.running_canvas.create_text(200, 60, text="No process running", 
                                          fill='gray', font=('Arial', 12, 'italic'))
            
            self.running_details.config(state='normal')
            self.running_details.delete(1.0, tk.END)
            self.running_details.insert(1.0, "No process currently running.")
            self.running_details.config(state='disabled')
            return
        
        # For simplicity, show first running process
        process = running_processes[0]
        
        # Draw running process
        color = self.get_process_color(process.priority)
        self.running_canvas.create_rectangle(50, 30, 350, 90, fill=color, outline='black', width=2)
        
        # Add process info
        self.running_canvas.create_text(200, 45, text=f"Process P{process.pid}", 
                                      font=('Arial', 12, 'bold'))
        self.running_canvas.create_text(200, 60, text=process.process_name, 
                                      font=('Arial', 10))
        self.running_canvas.create_text(200, 75, text="⚡ RUNNING ⚡", 
                                      font=('Arial', 10, 'bold'), fill='red')
        
        # Update details
        details = (
            f"Process Details:\n"
            f"• PID: {process.pid}\n"
            f"• Name: {process.process_name}\n"
            f"• Arrival Time: {process.arrival_time}\n"
            f"• Burst Time: {process.burst_time}\n"
            f"• Remaining Time: {process.remaining_time}\n"
            f"• Priority: {process.priority}\n"
            f"• Status: {process.status.upper()}\n"
            f"• Start Time: {process.start_time if process.start_time != -1 else 'Not started'}"
        )
        
        self.running_details.config(state='normal')
        self.running_details.delete(1.0, tk.END)
        self.running_details.insert(1.0, details)
        self.running_details.config(state='disabled')
        
    def update_completed_processes(self):
        """Update completed processes display"""
        completed_processes = self.main_app.get_completed_processes()
        
        # Clear treeview
        for item in self.completed_tree.get_children():
            self.completed_tree.delete(item)
            
        # Add completed processes
        for process in completed_processes:
            self.completed_tree.insert('', 'end', values=(
                process.pid,
                process.process_name,
                process.arrival_time,
                process.burst_time,
                process.completion_time,
                process.turnaround_time,
                process.waiting_time
            ))
            
    def update_statistics(self):
        """Update statistics display"""
        processes = self.main_app.get_processes()
        ready_processes = self.main_app.get_ready_processes()
        running_processes = self.main_app.get_running_processes()
        completed_processes = self.main_app.get_completed_processes()
        
        stats_text = (
            f"Process Statistics:\n"
            f"• Total Processes: {len(processes)}\n"
            f"• Ready Processes: {len(ready_processes)}\n"
            f"• Running Processes: {len(running_processes)}\n"
            f"• Completed Processes: {len(completed_processes)}\n\n"
        )
        
        if completed_processes:
            avg_turnaround = sum(p.turnaround_time for p in completed_processes) / len(completed_processes)
            avg_waiting = sum(p.waiting_time for p in completed_processes) / len(completed_processes)
            
            stats_text += (
                f"Performance Metrics:\n"
                f"• Average Turnaround Time: {avg_turnaround:.2f}\n"
                f"• Average Waiting Time: {avg_waiting:.2f}\n"
                f"• Throughput: {len(completed_processes)} processes\n\n"
            )
            
        if ready_processes:
            stats_text += (
                f"Ready Queue Info:\n"
                f"• Queue Size: {len(ready_processes)}\n"
                f"• Next Process: P{ready_processes[0].pid if ready_processes else 'None'}\n"
            )
            
        self.stats_text.config(state='normal')
        self.stats_text.delete(1.0, tk.END)
        self.stats_text.insert(1.0, stats_text)
        self.stats_text.config(state='disabled')
        
    def get_process_color(self, priority):
        """Get color based on process priority"""
        colors = {
            1: '#ff6b6b',  # High priority - red
            2: '#ffa500',  # Orange
            3: '#ffd93d',  # Yellow
            4: '#6bcf7f',  # Green
            5: '#4d96ff',  # Blue
        }
        return colors.get(priority, '#c0c0c0')  # Default gray