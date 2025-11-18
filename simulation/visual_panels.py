import matplotlib.patches as patches
from matplotlib import colors as mcolors
import numpy as np


def plot_gantt_chart(ax, gantt_data, processes, algorithm_name, time_quantum):
    ax.clear()
    if not gantt_data:
        ax.text(0.5, 0.5, 'No execution data',
                ha='center', va='center', transform=ax.transAxes, fontsize=12)
        ax.set_title('Gantt Chart - No Data', fontsize=14, fontweight='bold')
        return

    colors = list(mcolors.TABLEAU_COLORS.values())
    process_colors = {process.pid: colors[i % len(colors)] for i, process in enumerate(processes)}

    y_positions = {}
    for entry in gantt_data:
        process = entry['process']
        raw_start = entry['start_time']
        raw_end = entry['end_time']
        start = max(0, raw_start)
        end_time = max(start, raw_end)
        duration = end_time - start

        if process.pid not in y_positions:
            y_positions[process.pid] = len(y_positions)

        y_pos = y_positions[process.pid]
        rect = patches.Rectangle(
            (start, y_pos - 0.4),
            duration,
            0.8,
            linewidth=1,
            edgecolor='black',
            facecolor=process_colors[process.pid],
            alpha=0.8,
            clip_on=True,
        )
        ax.add_patch(rect)

        display_name = process.name[:15] + "..." if len(process.name) > 15 else process.name
        short_name = display_name.split()[0] if display_name else f"P{process.pid}"
        label_text = f"P{process.pid}: {short_name}"
        if duration > 0.5:
            ax.text(
                start + duration / 2,
                y_pos,
                label_text,
                ha='center',
                va='center',
                fontweight='bold',
                fontsize=9,
                bbox=dict(boxstyle="round,pad=0.3", facecolor='white', alpha=0.8),
            )

    max_time = max(entry['end_time'] for entry in gantt_data) if gantt_data else 1
    lane_count = len(y_positions) or 1

    ax.set_xlim(0, max_time + 0.5)
    ax.set_ylim(-0.5, lane_count - 0.5)

    if max_time > 0:
        time_step = max(1, int(max_time) // 15 or 1)
        time_marks = range(0, int(max_time) + 2, time_step)
        ax.set_xticks(time_marks)
        ax.set_xticklabels(time_marks, fontsize=9)

    ax.set_xlabel('Time Units', fontsize=11, fontweight='bold')
    ax.set_ylabel('Processes', fontsize=11, fontweight='bold')
    ax.set_yticks(range(lane_count))
    ax.set_yticklabels([f"P{pid}" for pid, _ in sorted(y_positions.items(), key=lambda x: x[1])])
    ax.grid(True, alpha=0.2, axis='x')
    ax.set_title(f'{algorithm_name} Scheduling (Quantum: {time_quantum})', fontsize=14, fontweight='bold', pad=20)

    # Legend removed to keep chart uncluttered


def plot_queue_evolution(ax, gantt_data, processes):
    ax.clear()
    if not gantt_data:
        ax.text(0.5, 0.5, 'No queue data available',
                ha='center', va='center', transform=ax.transAxes,
                fontsize=12)
        ax.set_title('Ready Queue Evolution - No Data', fontsize=14, fontweight='bold')
        return

    queue_history = _reconstruct_queue_history(gantt_data, processes)
    if not queue_history:
        ax.text(0.5, 0.5, 'Unable to reconstruct queue history',
                ha='center', va='center', transform=ax.transAxes,
                fontsize=11)
        ax.set_title('Ready Queue Evolution', fontsize=14, fontweight='bold')
        return

    colors = list(mcolors.TABLEAU_COLORS.values())
    max_queue_size = 1
    for entry in queue_history:
        time_point = entry['time']
        queue = entry['queue']
        max_queue_size = max(max_queue_size, len(queue))

        for queue_position, process in enumerate(queue):
            color = colors[process.pid % len(colors)]
            ax.scatter(time_point, queue_position, color=color, s=100, alpha=0.8, marker='s')
            ax.text(time_point, queue_position, f"P{process.pid}",
                    ha='center', va='center', fontsize=8, fontweight='bold',
                    bbox=dict(boxstyle="round,pad=0.2", facecolor='white', alpha=0.8))

    time_points = [entry['time'] for entry in queue_history]
    max_time = max(time_points) if time_points else 10

    ax.set_xlim(-1, max_time + 1)
    ax.set_ylim(-1, max_queue_size + 1)
    ax.set_xlabel('Time Units', fontsize=11, fontweight='bold')
    ax.set_ylabel('Queue Position (0 = Next)', fontsize=11, fontweight='bold')
    ax.set_title('Ready Queue Evolution', fontsize=14, fontweight='bold', pad=20)
    ax.grid(True, alpha=0.2)

    if max_time > 0:
        time_step = max(1, int(max_time) // 12 or 1)
        time_marks = range(0, int(max_time) + 2, time_step)
        ax.set_xticks(time_marks)
        ax.set_xticklabels(time_marks, fontsize=9)


def plot_performance_metrics(ax, processes):
    ax.clear()
    if not processes:
        ax.text(0.5, 0.5, 'No process data',
                ha='center', va='center', transform=ax.transAxes,
                fontsize=12)
        ax.set_title('Performance Metrics - No Data', fontsize=14, fontweight='bold')
        return

    completed = [p for p in processes if p.status == "completed"]
    if not completed:
        ax.text(0.5, 0.5, 'No completed processes',
                ha='center', va='center', transform=ax.transAxes,
                fontsize=12)
        ax.set_title('Performance Metrics', fontsize=14, fontweight='bold')
        return

    waiting_times = [p.waiting_time for p in completed]
    turnaround_times = [p.turnaround_time for p in completed]
    response_times = [p.response_time for p in completed if p.response_time != -1]

    metrics = ['Avg Wait Time', 'Avg Turnaround Time']
    values = [
        sum(waiting_times) / len(waiting_times),
        sum(turnaround_times) / len(turnaround_times)
    ]

    if response_times:
        metrics.append('Avg Response Time')
        values.append(sum(response_times) / len(response_times))

    total_time = max(p.completion_time for p in completed) if completed else 1
    throughput = len(completed) / total_time if total_time > 0 else 0
    metrics.append('Throughput')
    values.append(throughput)

    busy_time = sum(p.burst_time for p in completed)
    cpu_utilization = (busy_time / total_time) * 100 if total_time > 0 else 0
    metrics.append('CPU Utilization')
    values.append(cpu_utilization)

    colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7']
    y_pos = np.arange(len(metrics))

    bars = ax.barh(y_pos, values, color=colors[:len(metrics)], alpha=0.7, height=0.6)
    for bar, value, metric in zip(bars, values, metrics):
        width = bar.get_width()
        if metric == 'CPU Utilization':
            label = f'{value:.1f}%'
        elif metric == 'Throughput':
            label = f'{value:.3f}'
        else:
            label = f'{value:.2f}'
        ax.text(width + max(values) * 0.01, bar.get_y() + bar.get_height() / 2.,
                label, ha='left', va='center', fontweight='bold', fontsize=10)

    ax.set_yticks(y_pos)
    ax.set_yticklabels(metrics, fontsize=10, fontweight='bold')
    ax.set_xlabel('Value', fontsize=11, fontweight='bold')
    ax.set_title('Performance Metrics', fontsize=14, fontweight='bold', pad=20)
    ax.grid(True, alpha=0.2, axis='x')
    ax.set_xlim(0, max(values) * 1.2 if values else 1)


def _reconstruct_queue_history(gantt_data, processes):
    if not gantt_data:
        return []

    queue_history = []
    time_points = set()
    for entry in gantt_data:
        time_points.add(entry['start_time'])
        time_points.add(entry['end_time'])

    sorted_times = sorted(time_points)
    for time_point in sorted_times:
        new_queue = []
        for process in processes:
            completed = any(entry['end_time'] <= time_point and entry['process'].pid == process.pid
                            for entry in gantt_data)
            executing = any(entry['start_time'] <= time_point < entry['end_time']
                            and entry['process'].pid == process.pid for entry in gantt_data)
            if not completed and not executing and process.arrival_time <= time_point:
                new_queue.append(process)
        queue_history.append({'time': time_point, 'queue': new_queue})

    return queue_history

