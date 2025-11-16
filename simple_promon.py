#!/usr/bin/env python3
"""
Simple ProMon that definitely works
"""

import tkinter as tk
from tkinter import ttk
import psutil
import sys
import os

class SimpleProMon:
    def __init__(self, root):
        self.root = root
        self.setup_window()
        self.create_widgets()
        self.update_processes()
        
    def setup_window(self):
        self.root.title("ProMon - Simple System Monitor")
        self.root.geometry("800x500")
        
    def create_widgets(self):
        # Title
        title = ttk.Label(self.root, text="🖥️ Simple ProMon - System Monitor", 
                         font=('Arial', 14, 'bold'))
        title.pack(pady=10)
        
        # Stats
        stats_frame = ttk.Frame(self.root)
        stats_frame.pack(fill='x', padx=20, pady=5)
        
        self.cpu_label = ttk.Label(stats_frame, text="CPU: --%", font=('Arial', 10))
        self.cpu_label.pack(side='left', padx=10)
        
        self.memory_label = ttk.Label(stats_frame, text="Memory: --%", font=('Arial', 10))
        self.memory_label.pack(side='left', padx=10)
        
        # Process list
        tree_frame = ttk.LabelFrame(self.root, text="Top Processes", padding="10")
        tree_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        columns = ('PID', 'Name', 'CPU%')
        self.tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15)
        
        for col in columns:
            self.tree.heading(col, text=col)
        self.tree.column('Name', width=200)
        
        self.tree.pack(fill='both', expand=True)
        
        # Refresh button
        ttk.Button(self.root, text="Refresh", command=self.update_processes).pack(pady=10)
        
    def update_processes(self):
        try:
            # Get CPU and memory
            cpu = psutil.cpu_percent(interval=0.1)
            memory = psutil.virtual_memory().percent
            
            self.cpu_label.config(text=f"CPU: {cpu:.1f}%")
            self.memory_label.config(text=f"Memory: {memory:.1f}%")
            
            # Get processes
            processes = []
            for proc in psutil.process_iter(['pid', 'name', 'cpu_percent']):
                try:
                    processes.append(proc.info)
                except:
                    continue
            
            # Show top 20 by CPU
            top_processes = sorted(processes, key=lambda x: x['cpu_percent'], reverse=True)[:20]
            
            # Update tree
            for item in self.tree.get_children():
                self.tree.delete(item)
                
            for proc in top_processes:
                self.tree.insert('', 'end', values=(
                    proc['pid'],
                    proc['name'][:20],
                    f"{proc['cpu_percent']:.1f}%"
                ))
                
            print(f"Updated: {len(top_processes)} processes")
            
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = SimpleProMon(root)
    root.mainloop()