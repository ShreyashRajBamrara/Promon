"""
Real System Process Monitoring using psutil
"""

import psutil
import time
from core.process import Process

class RealProcessManager:
    """Manages real system processes and creates simulations"""
    
    def __init__(self):
        self.real_processes = []
        self.simulated_processes = []
        self.system_stats = {}
        self.next_sim_pid = 1
        
    def scan_system_processes(self):
        """Scan and get all running system processes"""
        self.real_processes.clear()
        
        try:
            for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent', 'status']):
                try:
                    process_info = proc.info
                    # Only add processes that we can access
                    self.real_processes.append({
                        'pid': process_info['pid'],
                        'name': process_info['name'],
                        'cpu_percent': process_info['cpu_percent'] or 0,
                        'memory_percent': process_info['memory_percent'] or 0,
                        'status': process_info['status']
                    })
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
                    
            # Update system statistics
            self.update_system_stats()
            
        except Exception as e:
            print(f"Error scanning processes: {e}")
            
        return self.real_processes
    
    def update_system_stats(self):
        """Update system-wide statistics"""
        try:
            self.system_stats = {
                'cpu_percent': psutil.cpu_percent(interval=0.1),
                'memory_percent': psutil.virtual_memory().percent,
                'total_processes': len(self.real_processes),
                'running_processes': len([p for p in self.real_processes if p.get('status') == 'running']),
                'timestamp': time.time()
            }
        except Exception as e:
            print(f"Error updating system stats: {e}")
    
    def create_simulation_processes(self, max_processes=15):
        """Create simulated processes from real system processes"""
        self.simulated_processes.clear()
        
        # Get top CPU-consuming processes for simulation
        active_processes = [p for p in self.real_processes if p['cpu_percent'] > 0]
        sorted_processes = sorted(active_processes, 
                                key=lambda x: x['cpu_percent'], 
                                reverse=True)[:max_processes]
        
        for real_proc in sorted_processes:
            simulated_process = Process(
                pid=self.next_sim_pid,
                name=real_proc['name'],
                burst_time=self.estimate_burst_time(real_proc),
                priority=self.assign_priority(real_proc),
                arrival_time=0,  # All start together for simulation
                real_pid=real_proc['pid']
            )
            
            # Store real system metrics
            simulated_process.cpu_usage = real_proc['cpu_percent']
            simulated_process.memory_usage = real_proc['memory_percent']
            simulated_process.real_status = real_proc['status']
            
            self.simulated_processes.append(simulated_process)
            self.next_sim_pid += 1
            
        return self.simulated_processes
    
    def estimate_burst_time(self, real_process):
        """Estimate CPU burst time based on process characteristics"""
        cpu_usage = real_process['cpu_percent']
        
        if cpu_usage > 20:
            return 10  # CPU-intensive process
        elif cpu_usage > 10:
            return 7   # Medium CPU usage
        elif cpu_usage > 5:
            return 5   # Light CPU usage
        elif cpu_usage > 1:
            return 3   # Background activity
        else:
            return 2   # Mostly idle
    
    def assign_priority(self, real_process):
        """Assign scheduling priority based on process type"""
        name = real_process['name'].lower()
        cpu_usage = real_process['cpu_percent']
        
        # System processes get highest priority
        system_keywords = ['system', 'svchost', 'runtime', 'antimalware', 'security']
        if any(keyword in name for keyword in system_keywords):
            return 1
            
        # High CPU usage gets medium priority
        if cpu_usage > 15:
            return 2
            
        # User applications
        if any(app in name for app in ['chrome', 'firefox', 'edge', 'browser']):
            return 3
            
        # Background processes
        return 4
    
    def get_top_processes(self, by='cpu', count=10):
        """Get top processes by CPU or memory usage"""
        if by == 'cpu':
            return sorted(self.real_processes, 
                         key=lambda x: x['cpu_percent'], 
                         reverse=True)[:count]
        else:  # memory
            return sorted(self.real_processes, 
                         key=lambda x: x['memory_percent'], 
                         reverse=True)[:count]
    
    def get_system_stats(self):
        """Get current system statistics"""
        return self.system_stats
    
    def refresh(self):
        """Refresh all process data"""
        self.scan_system_processes()
        self.create_simulation_processes()
        return self.real_processes, self.simulated_processes