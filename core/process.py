"""
Process class for real system process representation
"""

class Process:
    """Represents a system process for scheduling simulation"""
    
    def __init__(self, pid, name, burst_time=1, priority=1, arrival_time=0, real_pid=None):
        self.pid = pid
        self.name = name  # FIXED: This is the correct attribute name
        self.burst_time = burst_time
        self.remaining_time = burst_time
        self.priority = priority
        self.arrival_time = arrival_time
        self.real_pid = real_pid
        
        # Execution tracking
        self.start_time = -1
        self.completion_time = -1
        self.waiting_time = 0
        self.turnaround_time = 0
        self.response_time = -1
        self.status = "ready"
        
        # Real system metrics
        self.cpu_usage = 0.0
        self.memory_usage = 0.0
        self.real_status = "unknown"
        
    def start_execution(self, current_time):
        """Mark process as starting execution"""
        if self.start_time == -1:
            self.start_time = current_time
            self.response_time = current_time - self.arrival_time
        self.status = "running"
        
    def complete_execution(self, current_time):
        """Mark process as completed"""
        self.status = "completed"
        self.completion_time = current_time
        self.remaining_time = 0
        self.turnaround_time = self.completion_time - self.arrival_time
        self.waiting_time = self.turnaround_time - self.burst_time
        
    def execute_time_unit(self, current_time, time_quantum=1):
        """Execute one time unit"""
        if self.status != "running":
            self.start_execution(current_time)
            
        execution_time = min(self.remaining_time, time_quantum)
        self.remaining_time -= execution_time
        
        if self.remaining_time == 0:
            self.complete_execution(current_time + execution_time)
            return True
        return False
    
    def reset(self):
        """Reset process for new simulation"""
        self.remaining_time = self.burst_time
        self.start_time = -1
        self.completion_time = -1
        self.waiting_time = 0
        self.turnaround_time = 0
        self.response_time = -1
        self.status = "ready"
        
    def __str__(self):
        return f"Process(pid={self.pid}, name='{self.name}', burst={self.burst_time}, priority={self.priority})"
    
    def __repr__(self):
        return self.__str__()