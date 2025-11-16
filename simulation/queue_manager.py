"""
Ready queue management for scheduling algorithms
"""

from collections import deque
import heapq
from core.process import Process

class ReadyQueue:
    """Manages the ready queue for different scheduling algorithms"""
    
    def __init__(self, algorithm_type="FCFS"):
        self.algorithm_type = algorithm_type
        self.queue = deque()
        self.priority_queue = []
        self.sjf_queue = []
        self.current_time = 0
        
    def set_algorithm(self, algorithm_type):
        """Set the scheduling algorithm type"""
        self.algorithm_type = algorithm_type
        self.clear()
        
    def add_process(self, process, current_time=0):
        """
        Add process to ready queue based on algorithm
        
        Args:
            process: Process object to add
            current_time: Current simulation time
        """
        self.current_time = current_time
        
        if self.algorithm_type == "FCFS":
            self._add_fcfs(process)
        elif self.algorithm_type == "SJF":
            self._add_sjf(process)
        elif self.algorithm_type == "PRIORITY":
            self._add_priority(process)
        elif self.algorithm_type == "ROUND_ROBIN":
            self._add_rr(process)
        elif self.algorithm_type == "SRTF":
            self._add_srtf(process)
        else:
            self._add_fcfs(process)  # Default
    
    def _add_fcfs(self, process):
        """Add process for FCFS scheduling"""
        self.queue.append(process)
    
    def _add_sjf(self, process):
        """Add process for SJF scheduling (min heap based on burst time)"""
        heapq.heappush(self.sjf_queue, (process.burst_time, process.arrival_time, process.pid, process))
    
    def _add_priority(self, process):
        """Add process for Priority scheduling (min heap based on priority)"""
        heapq.heappush(self.priority_queue, (process.priority, process.arrival_time, process.pid, process))
    
    def _add_rr(self, process):
        """Add process for Round Robin scheduling"""
        self.queue.append(process)
    
    def _add_srtf(self, process):
        """Add process for SRTF scheduling (min heap based on remaining time)"""
        heapq.heappush(self.sjf_queue, (process.remaining_time, process.arrival_time, process.pid, process))
    
    def get_next_process(self):
        """
        Get next process to execute based on algorithm
        
        Returns:
            Process object or None if queue is empty
        """
        if self.algorithm_type == "FCFS":
            return self._get_next_fcfs()
        elif self.algorithm_type == "SJF":
            return self._get_next_sjf()
        elif self.algorithm_type == "PRIORITY":
            return self._get_next_priority()
        elif self.algorithm_type == "ROUND_ROBIN":
            return self._get_next_rr()
        elif self.algorithm_type == "SRTF":
            return self._get_next_srtf()
        else:
            return self._get_next_fcfs()
    
    def _get_next_fcfs(self):
        """Get next process for FCFS"""
        if self.queue:
            return self.queue.popleft()
        return None
    
    def _get_next_sjf(self):
        """Get next process for SJF"""
        if self.sjf_queue:
            _, _, _, process = heapq.heappop(self.sjf_queue)
            return process
        return None
    
    def _get_next_priority(self):
        """Get next process for Priority"""
        if self.priority_queue:
            _, _, _, process = heapq.heappop(self.priority_queue)
            return process
        return None
    
    def _get_next_rr(self):
        """Get next process for Round Robin"""
        if self.queue:
            return self.queue.popleft()
        return None
    
    def _get_next_srtf(self):
        """Get next process for SRTF"""
        if self.sjf_queue:
            _, _, _, process = heapq.heappop(self.sjf_queue)
            return process
        return None
    
    def is_empty(self):
        """Check if queue is empty"""
        if self.algorithm_type == "SJF" or self.algorithm_type == "SRTF":
            return len(self.sjf_queue) == 0
        elif self.algorithm_type == "PRIORITY":
            return len(self.priority_queue) == 0
        else:
            return len(self.queue) == 0
    
    def size(self):
        """Get current queue size"""
        if self.algorithm_type == "SJF" or self.algorithm_type == "SRTF":
            return len(self.sjf_queue)
        elif self.algorithm_type == "PRIORITY":
            return len(self.priority_queue)
        else:
            return len(self.queue)
    
    def get_queue_state(self):
        """
        Get current state of the queue for visualization
        
        Returns:
            list: List of processes in the queue
        """
        if self.algorithm_type == "SJF" or self.algorithm_type == "SRTF":
            return [process for _, _, _, process in self.sjf_queue]
        elif self.algorithm_type == "PRIORITY":
            return [process for _, _, _, process in self.priority_queue]
        else:
            return list(self.queue)
    
    def clear(self):
        """Clear the queue"""
        self.queue.clear()
        self.priority_queue.clear()
        self.sjf_queue.clear()
    
    def update_arrivals(self, processes, current_time):
        """
        Update queue with processes that have arrived
        
        Args:
            processes: List of all processes
            current_time: Current simulation time
            
        Returns:
            list: Processes that were added to queue
        """
        arrived_processes = []
        for process in processes:
            if (process.arrival_time <= current_time and 
                process.status == Process.STATUS_READY and
                not self._is_process_in_queue(process)):
                self.add_process(process, current_time)
                arrived_processes.append(process)
        
        return arrived_processes
    
    def _is_process_in_queue(self, process):
        """Check if process is already in the queue"""
        queue_state = self.get_queue_state()
        return process in queue_state
    
    def get_queue_info(self):
        """Get detailed information about the queue"""
        processes = self.get_queue_state()
        
        info = {
            'algorithm': self.algorithm_type,
            'size': self.size(),
            'processes': []
        }
        
        for process in processes:
            info['processes'].append({
                'pid': process.pid,
                'name': process.process_name,
                'remaining_time': process.remaining_time,
                'priority': process.priority,
                'arrival_time': process.arrival_time
            })
        
        return info
    
    def __str__(self):
        """String representation of the queue"""
        processes = self.get_queue_state()
        if not processes:
            return f"Ready Queue ({self.algorithm_type}): Empty"
        
        queue_str = f"Ready Queue ({self.algorithm_type}): "
        process_strs = []
        
        for process in processes:
            if self.algorithm_type == "SRTF":
                process_strs.append(f"P{process.pid}(rem:{process.remaining_time})")
            elif self.algorithm_type == "SJF":
                process_strs.append(f"P{process.pid}(burst:{process.burst_time})")
            elif self.algorithm_type == "PRIORITY":
                process_strs.append(f"P{process.pid}(prio:{process.priority})")
            else:
                process_strs.append(f"P{process.pid}")
        
        return queue_str + " → ".join(process_strs)


class MultiLevelQueue:
    """Implements multi-level queue scheduling"""
    
    def __init__(self):
        self.system_queue = ReadyQueue("PRIORITY")  # High priority system processes
        self.interactive_queue = ReadyQueue("ROUND_ROBIN")  # Interactive processes
        self.batch_queue = ReadyQueue("FCFS")  # Batch processes
        self.time_slice_system = 2
        self.time_slice_interactive = 4
    
    def add_process(self, process, queue_type="interactive"):
        """
        Add process to specific queue
        
        Args:
            process: Process to add
            queue_type: 'system', 'interactive', or 'batch'
        """
        if queue_type == "system":
            self.system_queue.add_process(process)
        elif queue_type == "interactive":
            self.interactive_queue.add_process(process)
        else:  # batch
            self.batch_queue.add_process(process)
    
    def get_next_process(self):
        """Get next process using multi-level queue priority"""
        if not self.system_queue.is_empty():
            return self.system_queue.get_next_process(), self.time_slice_system
        elif not self.interactive_queue.is_empty():
            return self.interactive_queue.get_next_process(), self.time_slice_interactive
        elif not self.batch_queue.is_empty():
            return self.batch_queue.get_next_process(), None  # No time slice for batch
        else:
            return None, None
    
    def get_queue_states(self):
        """Get states of all queues"""
        return {
            'system': self.system_queue.get_queue_info(),
            'interactive': self.interactive_queue.get_queue_info(),
            'batch': self.batch_queue.get_queue_info()
        }


# Example usage and testing
if __name__ == "__main__":
    from core.process import Process
    
    # Test ReadyQueue
    print("Testing ReadyQueue with different algorithms:")
    
    # Create test processes
    processes = [
        Process(1, 0, 5, 2, "Process A"),
        Process(2, 0, 3, 1, "Process B"),
        Process(3, 0, 4, 3, "Process C")
    ]
    
    # Test FCFS
    fcfs_queue = ReadyQueue("FCFS")
    for p in processes:
        fcfs_queue.add_process(p)
    
    print(fcfs_queue)
    print(f"Next process: {fcfs_queue.get_next_process()}")
    
    # Test SJF
    sjf_queue = ReadyQueue("SJF")
    for p in processes:
        sjf_queue.add_process(p)
    
    print(f"\n{sjf_queue}")
    print(f"Next process: {sjf_queue.get_next_process()}")
    
    # Test Priority
    priority_queue = ReadyQueue("PRIORITY")
    for p in processes:
        priority_queue.add_process(p)
    
    print(f"\n{priority_queue}")
    print(f"Next process: {priority_queue.get_next_process()}")