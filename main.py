#!/usr/bin/env python3
"""
ProMon - Real System Process Monitor & Scheduling Analyzer
"""

import tkinter as tk
from tkinter import ttk
import sys
import os

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

class ProMonApp:
    def __init__(self, root):
        self.root = root
        self.setup_window()
        self.create_widgets()
        
    def setup_window(self):
        self.root.title("ProMon - System Process Monitor")
        self.root.geometry("1200x800")
        self.root.configure(bg='#f5f5f5')
        
    def create_widgets(self):
        # Main title
        title_label = ttk.Label(
            self.root,
            text="ProMon - System Process Monitor & Scheduling Analyzer",
            font=('Arial', 16, 'bold'),
            background='#f5f5f5'
        )
        title_label.pack(pady=20)
        
        # Info frame
        info_frame = ttk.Frame(self.root)
        info_frame.pack(pady=10, padx=20, fill='x')
        
        info_text = """
ProMon is starting...
        
This application will:
• Monitor your real system processes
• Analyze CPU and memory usage  
• Simulate different scheduling algorithms
• Show performance comparisons
        
Please wait while we initialize the system monitor...
        """
        
        info_label = ttk.Label(
            info_frame,
            text=info_text,
            font=('Arial', 11),
            background='#f5f5f5',
            justify='left'
        )
        info_label.pack()
        
        # Progress bar
        self.progress = ttk.Progressbar(
            self.root, 
            orient='horizontal', 
            length=400, 
            mode='indeterminate'
        )
        self.progress.pack(pady=20)
        self.progress.start()
        
        # Status
        self.status_var = tk.StringVar(value="Initializing ProMon...")
        status_label = ttk.Label(
            self.root,
            textvariable=self.status_var,
            font=('Arial', 10),
            background='#f5f5f5'
        )
        status_label.pack(pady=10)
        
        # Start loading main app after a delay
        self.root.after(2000, self.load_main_application)
        
    def load_main_application(self):
        """Load the main application after splash screen"""
        self.progress.stop()
        self.status_var.set("Loading main interface...")
        
        # Clear current widgets
        for widget in self.root.winfo_children():
            widget.destroy()
            
        # Import and create main application
        try:
            from ui.gui_main import MainApp
            self.main_app = MainApp(self.root)
            self.status_var.set("Ready!")
        except Exception as e:
            # Show error and fallback to simple interface
            error_label = ttk.Label(
                self.root,
                text=f"Error loading main interface: {e}\n\nPlease check the console for details.",
                font=('Arial', 11),
                foreground='red',
                background='#f5f5f5'
            )
            error_label.pack(pady=50)
            self.status_var.set("Error occurred")
    
def main():
    """Launch the application"""
    try:
        root = tk.Tk()
        app = ProMonApp(root)
        root.mainloop()
    except Exception as e:
        print(f"Fatal error: {e}")
        import traceback
        traceback.print_exc()
        input("Press Enter to exit...")


if __name__ == "__main__":
    main()  

