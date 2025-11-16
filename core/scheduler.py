"""
Simple scheduling algorithms implementation
"""

class Scheduler:
    """Implements basic scheduling algorithms"""
    
    def __init__(self, time_quantum=2):
        self.time_quantum = time_quantum
        self.gantt_chart = []
        
    def schedule_round_robin(self, processes):
        """Round Robin scheduling"""
        if not processes:
            return [], []
            
        # Reset all processes
        for process in processes:
            process.reset()
            
        queue = processes.copy()
        current_time = 0
        completed_processes = []
        self.gantt_chart = []
        
        while queue:
            process = queue.pop(0)
            
            # Process arrives if not started
            if process.start_time == -1 and current_time < process.arrival_time:
                current_time = process.arrival_time
                
            # Execute for time quantum or remaining time
            execution_time = min(self.time_quantum, process.remaining_time)
            
            # Record in Gantt chart
            self.gantt_chart.append({
                'process': process,
                'start_time': current_time,
                'end_time': current_time + execution_time
            })
            
            # Update process state
            process.remaining_time -= execution_time
            current_time += execution_time
            
            # Re-add to queue if not completed
            if process.remaining_time > 0:
                queue.append(process)
            else:
                process.complete_execution(current_time)
                completed_processes.append(process)
                
        return completed_processes, self.gantt_chart
    
    def schedule_fcfs(self, processes):
        """First Come First Serve scheduling"""
        if not processes:
            return [], []
            
        # Reset processes
        for process in processes:
            process.reset()
            
        # Sort by arrival time
        sorted_processes = sorted(processes, key=lambda x: x.arrival_time)
        current_time = 0
        completed_processes = []
        self.gantt_chart = []
        
        for process in sorted_processes:
            if current_time < process.arrival_time:
                current_time = process.arrival_time
                
            # Record execution
            self.gantt_chart.append({
                'process': process,
                'start_time': current_time,
                'end_time': current_time + process.burst_time
            })
            
            # Update process
            process.complete_execution(current_time + process.burst_time)
            current_time += process.burst_time
            completed_processes.append(process)
            
        return completed_processes, self.gantt_chart
    
    def schedule_sjf(self, processes):
        """Shortest Job First scheduling"""
        if not processes:
            return [], []
            
        for process in processes:
            process.reset()
            
        # Sort by burst time
        sorted_processes = sorted(processes, key=lambda x: (x.arrival_time, x.burst_time))
        return self.schedule_fcfs(sorted_processes)  # Use FCFS on sorted list
    
    def schedule_priority(self, processes):
        """Priority Scheduling (lower number = higher priority)"""
        if not processes:
            return [], []
            
        for process in processes:
            process.reset()
            
        # Sort by priority then arrival time
        sorted_processes = sorted(processes, key=lambda x: (x.priority, x.arrival_time))
        return self.schedule_fcfs(sorted_processes)
    
def schedule_round_robin_detailed(self, processes):
    """Round Robin with detailed tracking for visualization"""
    if not processes:
        return [], []
        
    # Reset processes
    for process in processes:
        process.reset()
        
    queue = processes.copy()
    current_time = 0
    completed_processes = []
    gantt_data = []
    queue_history = []  # Track queue state at each step
    
    while queue:
        # Record current queue state
        queue_history.append({
            'time': current_time,
            'queue': queue.copy()
        })
        
        process = queue.pop(0)
        
        # Execute for time quantum
        execution_time = min(self.time_quantum, process.remaining_time)
        
        # Record execution
        gantt_data.append({
            'process': process,
            'start_time': current_time,
            'end_time': current_time + execution_time
        })
        
        # Update process
        process.remaining_time -= execution_time
        current_time += execution_time
        
        # Re-add to queue if not completed
        if process.remaining_time > 0:
            queue.append(process)
        else:
            process.complete_execution(current_time)
            completed_processes.append(process)
            
    return completed_processes, gantt_data, queue_history