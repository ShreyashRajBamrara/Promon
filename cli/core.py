import shlex
import sys
import os
from typing import List, Dict, Tuple

from core.process import Process
from core.scheduler import Scheduler
from simulation.process_manager import RealProcessManager
from simulation.visual_panels import plot_gantt_chart

import matplotlib.pyplot as plt


class CliState:
    def __init__(self):
        self.proc_manager = RealProcessManager()
        self.scheduler = Scheduler()

        # processes used for scheduling in CLI (separate from real OS list)
        self.processes: List[Process] = []
        self.mode: str = "ROUND_ROBIN"
        self.quantum: int = 2

        self.last_completed: List[Process] = []
        self.last_gantt: List[Dict] = []

    # --------------------------- helpers --------------------------- #
    def _alloc_pid(self) -> int:
        return (max((p.pid for p in self.processes), default=0) or 0) + 1

    def _mode_label(self) -> str:
        return self.mode


class ProMonCLI:
    INTRO = "ProMon CLI - type 'help' for commands, 'exit' to quit."

    def __init__(self, out_stream=None):
        self.state = CliState()
        self.out = out_stream or sys.stdout

    # --------------------------- REPL --------------------------- #
    def run(self):
        print(self.INTRO, file=self.out)
        while True:
            try:
                line = input("> ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\nExiting.", file=self.out)
                break

            if not line:
                continue

            try:
                if not self.handle_command(line):
                    break
            except Exception as exc:
                print(f"[error] {exc}", file=self.out)

    def handle_command(self, line: str) -> bool:
        parts = shlex.split(line)
        if not parts:
            return True

        cmd, *args = parts
        cmd = cmd.lower()

        if cmd in ("exit", "quit"):
            print("Goodbye.", file=self.out)
            return False
        elif cmd in ("help", "?"):
            self.cmd_help(args)
        elif cmd == "list":
            self.cmd_list(args)
        elif cmd == "create":
            self.cmd_create(args)
        elif cmd == "edit":
            self.cmd_edit(args)
        elif cmd == "terminate":
            self.cmd_terminate(args)
        elif cmd == "pause":
            self.cmd_pause(args)
        elif cmd == "resume":
            self.cmd_resume(args)
        elif cmd == "run":
            self.cmd_run(args)
        elif cmd == "mode":
            self.cmd_mode(args)
        elif cmd == "quantum":
            self.cmd_quantum(args)
        elif cmd == "queue":
            self.cmd_queue(args)
        elif cmd == "current":
            self.cmd_current(args)
        elif cmd == "completed":
            self.cmd_completed(args)
        elif cmd == "gantt":
            self.cmd_gantt(args)
        elif cmd == "metrics":
            self.cmd_metrics(args)
        elif cmd == "clear":
            self.cmd_clear(args)
        else:
            print(f"Unknown command: {cmd}. Type 'help' to see commands.", file=self.out)
        return True

    # --------------------------- commands --------------------------- #
    def cmd_help(self, args: List[str]):
        text = """
Available commands:
  create [burst priority arrival name...]   Create a simulated process.
  list                                      List simulated processes.
  edit <pid> <attribute> <value>            Edit process (burst_time, priority, arrival_time, name).

  terminate <pid>                           Terminate a real OS process.
  pause <pid>                               Suspend a real OS process.
  resume <pid>                              Resume a suspended OS process.

  run                                       Run scheduling on current CLI processes (or sampled OS processes).
  mode <rr/priority/hybrid>                 Set scheduling mode.
  quantum <time>                            Set time quantum for Round Robin.

  queue                                     Show processes currently configured for scheduling.
  current                                   Show the last process to run in the last simulation.
  completed                                 List completed processes from last simulation.

  gantt                                     Show Gantt chart for last simulation.
  gantt save <file>                         Save Gantt chart as an image.

  metrics                                   Show overall metrics for last simulation.
  metrics <pid>                             Show metrics for a single process.

  help                                      Show this help text.
  clear                                     Clear the screen.
  exit                                      Exit the CLI.
"""
        print(text.strip(), file=self.out)

    def cmd_list(self, args: List[str]):
        procs = self.state.processes
        if not procs:
            print("No simulated processes. Use 'create' or 'run' to populate.", file=self.out)
            return
        print("PID  Name           Arrival  Burst  Priority  Status", file=self.out)
        for p in procs:
            print(f"{p.pid:<4} {p.name[:12]:<12} {p.arrival_time:<7} {p.burst_time:<5} {p.priority:<8} {p.status}", file=self.out)

    def cmd_create(self, args: List[str]):
        # create [burst priority arrival name...]
        burst = 5
        priority = 3
        arrival = 0
        name = f"p{self.state._alloc_pid()}"
        if len(args) >= 1:
            burst = int(args[0])
        if len(args) >= 2:
            priority = int(args[1])
        if len(args) >= 3:
            arrival = int(args[2])
        if len(args) >= 4:
            name = " ".join(args[3:])
        pid = self.state._alloc_pid()
        p = Process(pid=pid, name=name, burst_time=burst, priority=priority, arrival_time=arrival)
        self.state.processes.append(p)
        print(f"Created process {pid} ({name})", file=self.out)

    def cmd_edit(self, args: List[str]):
        if len(args) < 3:
            print("Usage: edit <pid> <attribute> <value>", file=self.out)
            return
        pid = int(args[0])
        attr = args[1]
        value = " ".join(args[2:])
        p = next((p for p in self.state.processes if p.pid == pid), None)
        if not p:
            print(f"No simulated process with pid {pid}", file=self.out)
            return
        if attr in ("burst", "burst_time"):
            p.burst_time = int(value)
        elif attr in ("priority",):
            p.priority = int(value)
        elif attr in ("arrival", "arrival_time"):
            p.arrival_time = int(value)
        elif attr in ("name",):
            p.name = value
        else:
            print(f"Unknown attribute: {attr}", file=self.out)
            return
        print(f"Updated process {pid}: {attr} = {value}", file=self.out)

    def cmd_terminate(self, args: List[str]):
        if not args:
            print("Usage: terminate <pid>", file=self.out)
            return
        pid = int(args[0])
        if self.state.proc_manager.terminate_process(pid):
            print(f"Terminated OS process {pid}", file=self.out)
        else:
            print(f"Could not terminate process {pid}", file=self.out)

    def cmd_pause(self, args: List[str]):
        if not args:
            print("Usage: pause <pid>", file=self.out)
            return
        pid = int(args[0])
        if self.state.proc_manager.suspend_process(pid):
            print(f"Paused OS process {pid}", file=self.out)
        else:
            print(f"Could not pause process {pid}", file=self.out)

    def cmd_resume(self, args: List[str]):
        if not args:
            print("Usage: resume <pid>", file=self.out)
            return
        pid = int(args[0])
        if self.state.proc_manager.resume_process(pid):
            print(f"Resumed OS process {pid}", file=self.out)
        else:
            print(f"Could not resume process {pid}", file=self.out)

    def cmd_run(self, args: List[str]):
        # if user has custom processes, run on those; else sample from OS
        if self.state.processes:
            processes = self.state.processes
            # ensure fresh metrics
            for p in processes:
                p.reset()
        else:
            self.state.proc_manager.refresh()
            processes = list(self.state.proc_manager.simulated_processes)
            if not processes:
                print("No processes available to simulate.", file=self.out)
                return
            self.state.processes = processes

        completed, gantt = self._execute_on_state(processes)
        self.state.last_completed = completed
        self.state.last_gantt = gantt

        print(f"Ran {self.state._mode_label()} on {len(completed)} processes.", file=self.out)

    def cmd_mode(self, args: List[str]):
        if not args:
            print(f"Current mode: {self.state.mode}", file=self.out)
            return
        mode = args[0].lower()
        if mode == "rr":
            self.state.mode = "ROUND_ROBIN"
        elif mode == "priority":
            self.state.mode = "PRIORITY"
        elif mode == "hybrid":
            self.state.mode = "PRIORITY"  # simple mapping for now
        else:
            print("Mode must be one of: rr, priority, hybrid", file=self.out)
            return
        print(f"Mode set to {self.state.mode}", file=self.out)

    def cmd_quantum(self, args: List[str]):
        if not args:
            print(f"Current quantum: {self.state.quantum}", file=self.out)
            return
        self.state.quantum = int(args[0])
        print(f"Time quantum set to {self.state.quantum}", file=self.out)

    def cmd_queue(self, args: List[str]):
        if not self.state.processes:
            print("No processes configured for scheduling.", file=self.out)
            return
        print("Ready queue (by arrival then priority):", file=self.out)
        for p in sorted(self.state.processes, key=lambda x: (x.arrival_time, x.priority)):
            print(f"P{p.pid} {p.name}  arrival={p.arrival_time} burst={p.burst_time} priority={p.priority}", file=self.out)

    def cmd_current(self, args: List[str]):
        if not self.state.last_gantt:
            print("No simulation has been run yet.", file=self.out)
            return
        last = self.state.last_gantt[-1]
        proc = last["process"]
        print(f"Last executed: P{proc.pid} {proc.name}  at {last['start_time']}-{last['end_time']}", file=self.out)

    def cmd_completed(self, args: List[str]):
        if not self.state.last_completed:
            print("No completed processes yet. Run a simulation first.", file=self.out)
            return
        print("Completed processes:", file=self.out)
        for p in self.state.last_completed:
            print(
                f"P{p.pid} {p.name}  start={p.start_time}  completion={p.completion_time}  "
                f"turnaround={p.turnaround_time:.2f}  waiting={p.waiting_time:.2f}",
                file=self.out,
            )

    def cmd_gantt(self, args: List[str]):
        if not self.state.last_gantt:
            print("No simulation data to plot. Run 'run' first.", file=self.out)
            return
        save_path = None
        if args and args[0].lower() == "save":
            if len(args) < 2:
                print("Usage: gantt save <file>", file=self.out)
                return
            save_path = args[1]

        fig, ax = plt.subplots(figsize=(9, 4))
        plot_gantt_chart(ax, self.state.last_gantt, self.state.last_completed, self.state._mode_label(), self.state.quantum)
        fig.tight_layout()

        if save_path:
            fig.savefig(save_path, dpi=150, bbox_inches="tight")
            print(f"Gantt chart saved to {save_path}", file=self.out)
            plt.close(fig)
        else:
            plt.show()

    def cmd_metrics(self, args: List[str]):
        if not self.state.last_completed:
            print("No simulation data. Run 'run' first.", file=self.out)
            return

        if args:
            pid = int(args[0])
            p = next((p for p in self.state.last_completed if p.pid == pid), None)
            if not p:
                print(f"No completed process with pid {pid}", file=self.out)
                return
            print(
                f"P{p.pid} {p.name}: turnaround={p.turnaround_time:.2f}, "
                f"waiting={p.waiting_time:.2f}, response={p.response_time:.2f}",
                file=self.out,
            )
            return

        procs = self.state.last_completed
        avg_wait = sum(p.waiting_time for p in procs) / len(procs)
        avg_turnaround = sum(p.turnaround_time for p in procs) / len(procs)
        responses = [p.response_time for p in procs if p.response_time != -1]
        avg_response = sum(responses) / len(responses) if responses else 0.0

        total_time = max(p.completion_time for p in procs) if procs else 1
        throughput = len(procs) / total_time if total_time > 0 else 0
        busy_time = sum(p.burst_time for p in procs)
        cpu_util = (busy_time / total_time) * 100 if total_time > 0 else 0

        print("Metrics for last run:", file=self.out)
        print(f"  Average waiting time:    {avg_wait:.2f}", file=self.out)
        print(f"  Average turnaround time: {avg_turnaround:.2f}", file=self.out)
        print(f"  Average response time:   {avg_response:.2f}", file=self.out)
        print(f"  Throughput:              {throughput:.3f} processes/unit", file=self.out)
        print(f"  CPU utilization:         {cpu_util:.1f}%", file=self.out)

    def cmd_clear(self, args: List[str]):
        os.system("cls" if os.name == "nt" else "clear")

    # ----------------------- internal scheduling ----------------------- #
    def _execute_on_state(self, processes: List[Process]) -> Tuple[List[Process], List[Dict]]:
        self.state.scheduler.time_quantum = self.state.quantum
        mode = self.state.mode
        if mode == "ROUND_ROBIN":
            return self.state.scheduler.schedule_round_robin(processes)
        elif mode == "PRIORITY":
            return self.state.scheduler.schedule_priority(processes)
        elif mode == "SJF":
            return self.state.scheduler.schedule_sjf(processes)
        else:
            # default
            return self.state.scheduler.schedule_round_robin(processes)


