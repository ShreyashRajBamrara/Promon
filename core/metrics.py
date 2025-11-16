"""
Performance metrics calculation for scheduling algorithms
"""

class MetricsCalculator:
    """Calculate and analyze scheduling performance metrics"""
    
    @staticmethod
    def calculate_all_metrics(processes, gantt_chart, total_time):
        """Calculate all performance metrics"""
        return {
            'turnaround_time': MetricsCalculator.avg_turnaround_time(processes),
            'waiting_time': MetricsCalculator.avg_waiting_time(processes),
            'response_time': MetricsCalculator.avg_response_time(processes),
            'throughput': MetricsCalculator.calculate_throughput(processes, total_time),
            'cpu_utilization': MetricsCalculator.calculate_cpu_utilization(gantt_chart, total_time),
            'context_switches': MetricsCalculator.count_context_switches(gantt_chart)
        }
    
    @staticmethod
    def avg_turnaround_time(processes):
        """Calculate average turnaround time"""
        if not processes:
            return 0
        return sum(p.turnaround_time for p in processes) / len(processes)
    
    @staticmethod
    def avg_waiting_time(processes):
        """Calculate average waiting time"""
        if not processes:
            return 0
        return sum(p.waiting_time for p in processes) / len(processes)
    
    @staticmethod
    def avg_response_time(processes):
        """Calculate average response time"""
        if not processes:
            return 0
        return sum(p.response_time for p in processes if p.response_time != -1) / len(processes)
    
    @staticmethod
    def calculate_throughput(processes, total_time):
        """Calculate throughput (processes per time unit)"""
        if total_time == 0:
            return 0
        return len(processes) / total_time
    
    @staticmethod
    def calculate_cpu_utilization(gantt_chart, total_time):
        """Calculate CPU utilization percentage"""
        if total_time == 0:
            return 0
        
        busy_time = sum(entry['end_time'] - entry['start_time'] for entry in gantt_chart)
        return (busy_time / total_time) * 100
    
    @staticmethod
    def count_context_switches(gantt_chart):
        """Count number of context switches"""
        if len(gantt_chart) <= 1:
            return 0
        
        switches = 0
        for i in range(1, len(gantt_chart)):
            if gantt_chart[i]['process'] != gantt_chart[i-1]['process']:
                switches += 1
        
        return switches
    
    @staticmethod
    def generate_comparison_report(algorithms_metrics):
        """Generate comparison report for multiple algorithms"""
        report = "=== Scheduling Algorithms Comparison ===\n\n"
        
        for algo_name, metrics in algorithms_metrics.items():
            report += f"Algorithm: {algo_name}\n"
            report += f"  Average Turnaround Time: {metrics['turnaround_time']:.2f}\n"
            report += f"  Average Waiting Time: {metrics['waiting_time']:.2f}\n"
            report += f"  Average Response Time: {metrics['response_time']:.2f}\n"
            report += f"  Throughput: {metrics['throughput']:.2f} processes/time unit\n"
            report += f"  CPU Utilization: {metrics['cpu_utilization']:.2f}%\n"
            report += f"  Context Switches: {metrics['context_switches']}\n"
            report += "\n"
        
        return report