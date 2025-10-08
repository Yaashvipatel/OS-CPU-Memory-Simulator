import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import threading
import time

# ==========================================================
# CPU Scheduling Algorithms
# ==========================================================
def fcfs_scheduling(processes):
    processes = [dict(p) for p in processes]
    processes.sort(key=lambda x: x['arrival'])
    time_cursor, gantt = 0, []
    for p in processes:
        if time_cursor < p['arrival']:
            time_cursor = p['arrival']
        start, finish = time_cursor, time_cursor + p['burst']
        gantt.append((p['pid'], start, finish))
        time_cursor += p['burst']
        p['waiting'] = start - p['arrival']
        p['turnaround'] = finish - p['arrival']
    return gantt, processes


def sjf_scheduling(processes):
    processes = [dict(p) for p in processes]
    processes.sort(key=lambda x: x['arrival'])
    completed, time_cursor, gantt = [], 0, []
    while len(completed) < len(processes):
        ready = [p for p in processes if p not in completed and p['arrival'] <= time_cursor]
        if not ready:
            time_cursor += 1
            continue
        p = min(ready, key=lambda x: x['burst'])
        start, finish = time_cursor, time_cursor + p['burst']
        gantt.append((p['pid'], start, finish))
        time_cursor = finish
        p['waiting'] = start - p['arrival']
        p['turnaround'] = finish - p['arrival']
        completed.append(p)
    return gantt, processes


def priority_scheduling(processes):
    processes = [dict(p) for p in processes]
    processes.sort(key=lambda x: x['arrival'])
    completed, time_cursor, gantt = [], 0, []
    while len(completed) < len(processes):
        ready = [p for p in processes if p not in completed and p['arrival'] <= time_cursor]
        if not ready:
            time_cursor += 1
            continue
        p = min(ready, key=lambda x: x['priority'])
        start, finish = time_cursor, time_cursor + p['burst']
        gantt.append((p['pid'], start, finish))
        time_cursor = finish
        p['waiting'] = start - p['arrival']
        p['turnaround'] = finish - p['arrival']
        completed.append(p)
    return gantt, processes


def round_robin(processes, quantum):
    # Deep copy processes to avoid modifying original list
    processes = [dict(p) for p in processes]

    # Initialize extra fields
    for p in processes:
        p['remaining_burst'] = p['burst']
        p['waiting'] = 0  # Initialize waiting time
        p['last_run_finish_time'] = p['arrival']

    # Sort processes by arrival time for initial queue
    queue = sorted(processes, key=lambda x: x['arrival'])
    time = 0
    gantt = []
    ready_queue = []

    while queue or ready_queue:
        # Move newly arrived processes to ready_queue
        while queue and queue[0]['arrival'] <= time:
            ready_queue.append(queue.pop(0))

        if not ready_queue:
            # CPU idle, jump to next process arrival
            if queue:
                time = queue[0]['arrival']
            else:
                break
            continue

        p = ready_queue.pop(0)
        start_exec_time = time
        run_time = min(quantum, p['remaining_burst'])

        # Increment waiting time
        p['waiting'] += start_exec_time - p['last_run_finish_time']

        # Execute process
        time += run_time
        p['remaining_burst'] -= run_time

        # Add segment to Gantt chart
        gantt.append((p['pid'], start_exec_time, time))

        # Update last run finish time
        p['last_run_finish_time'] = time

        # Move newly arrived processes during this slice to ready_queue
        while queue and queue[0]['arrival'] <= time:
            ready_queue.append(queue.pop(0))

        # Re-queue if not finished
        if p['remaining_burst'] > 0:
            ready_queue.append(p)
        else:
            # Finished, calculate turnaround time
            p['turnaround'] = time - p['arrival']

    # Cleanup temporary fields
    for p in processes:
        del p['remaining_burst']
        del p['last_run_finish_time']

    return gantt, processes



# ==========================================================
# Memory Management Algorithms
# ==========================================================

def fifo_page_replacement(pages, frames):
    memory, faults, history = [], 0, []
    for page in pages:
        if page not in memory:
            faults += 1
            if len(memory) < frames:
                memory.append(page)
            else:
                memory.pop(0)
                memory.append(page)
        history.append((page, list(memory)))
    return faults, history


def lru_page_replacement(pages, frames):
    memory, faults, history = [], 0, []
    last_used = {}  # Track last usage time of each page

    for time, page in enumerate(pages):
        if page in memory:
            # Page hit: just update last_used
            last_used[page] = time
        else:
            # Page fault
            faults += 1
            if len(memory) < frames:
                memory.append(page)
            else:
                # Find LRU page (smallest last_used value)
                lru_page = min(memory, key=lambda x: last_used[x])
                memory[memory.index(lru_page)] = page
            last_used[page] = time
        history.append((page, list(memory)))
    return faults, history



def optimal_page_replacement(pages, frames):
    memory, faults, history = [], 0, []
    for i, page in enumerate(pages):
        if page not in memory:
            faults += 1
            if len(memory) < frames:
                memory.append(page)
            else:
                future = pages[i+1:]
                indices = [future.index(m) if m in future else float('inf') for m in memory]
                victim = indices.index(max(indices))
                memory[victim] = page
        history.append((page, list(memory)))
    return faults, history

# ==========================================================
# Enhanced GUI with dynamic visualization
# ==========================================================
class OSSimulator:
    def __init__(self, root):
        self.root = root
        self.root.title("🎮  OS Simulator - Enhanced")
        self.root.geometry("1200x780")
        self.root.configure(bg="#0b0f12")

        # Style
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TLabel", background="#0b0f12", foreground="#00ffea", font=("Arial", 11))
        style.configure("TButton", font=("Arial", 10, "bold"), background="#050e10", foreground="white")
        style.configure("TCombobox", fieldbackground="#111111", background="#050e10", foreground="#00ffea")
        style.configure("Black.TFrame", background="#0b0f12")

        # Layout: Left control panel, Right visualization
        main = ttk.Frame(root, style="Black.TFrame")
        main.pack(fill='both', expand=True, padx=8, pady=8)

        left = ttk.Frame(main, width=380, style="Black.TFrame")
        left.pack(side='left', fill='y', padx=(0,8))

        right = ttk.Frame(main, style="Black.TFrame")
        right.pack(side='left', fill='both', expand=True)

        # --- Left: Controls ---
        self.build_controls(left)

        # --- Right: Visualization ---
        self.vis_frame = ttk.Frame(right, style="Black.TFrame")
        self.vis_frame.pack(fill='both', expand=True)

        # Top: matplotlib canvas area
        self.figure = plt.Figure(figsize=(7,4), dpi=100)
        self.canvas = FigureCanvasTkAgg(self.figure, master=self.vis_frame)
        self.canvas.get_tk_widget().pack(fill='both', expand=True)

        # Bottom: metrics and memory visualization
        bottom = ttk.Frame(self.vis_frame, style="Black.TFrame")
        bottom.pack(fill='x')
        self.metrics_text = tk.Text(bottom, height=6, bg="#071014", fg="#7fffd4", font=("Courier New",10))
        self.metrics_text.pack(side='left', fill='x', expand=True, padx=6, pady=6)

        mem_vis = ttk.Frame(bottom, width=300, style="Black.TFrame")
        mem_vis.pack(side='right', padx=6, pady=6)
        ttk.Label(mem_vis, text="Memory Frames:").pack(anchor='w')
        self.mem_canvas = tk.Canvas(mem_vis, width=260, height=120, bg="#020305", highlightthickness=0)
        self.mem_canvas.pack()

    def build_controls(self, parent):
        pad = {'padx':6, 'pady':6}
        ttk.Label(parent, text="Processes (PID Arrival Burst Priority):").pack(anchor='w', **pad)
        self.process_text = tk.Text(parent, height=8, width=44, bg="#010203", fg="#88ffcc", insertbackground="#88ffcc", font=("Courier New",10))
        self.process_text.pack(**pad)

        ttk.Label(parent, text="Select Scheduling Algorithm:").pack(anchor='w', **pad)
        self.cpu_algo = ttk.Combobox(parent, values=["FCFS", "SJF", "Priority", "Round Robin"], state="readonly")
        self.cpu_algo.set("FCFS")
        self.cpu_algo.pack(**pad)

        ttk.Label(parent, text="Time Quantum (RR):").pack(anchor='w', **pad)
        self.quantum_entry = tk.Entry(parent, width=8, bg="#010203", fg="#88ffcc", insertbackground="#88ffcc")
        self.quantum_entry.insert(0, "2")
        self.quantum_entry.pack(**pad)

        ttk.Label(parent, text="Visualization Mode:").pack(anchor='w', **pad)
        self.mode_combo = ttk.Combobox(parent, values=["Instant", "Live (step-by-step)"], state="readonly")
        self.mode_combo.set("Live (step-by-step)")
        self.mode_combo.pack(**pad)

        ttk.Label(parent, text="Run Options:").pack(anchor='w', **pad)
        ttk.Button(parent, text="▶ Run Selected", command=self.run_selected).pack(fill='x', **pad)
        ttk.Button(parent, text="▶ Run & Compare All", command=self.run_compare_all).pack(fill='x', **pad)

        ttk.Separator(parent, orient='horizontal').pack(fill='x', pady=8)
        ttk.Label(parent, text="Memory Simulation (reference string comma-separated):").pack(anchor='w', **pad)
        self.ref_entry = tk.Entry(parent, width=40, bg="#010203", fg="#88ffcc", insertbackground="#88ffcc")
        self.ref_entry.pack(**pad)
        ttk.Label(parent, text="Frames:").pack(anchor='w', **pad)
        self.frame_entry = tk.Entry(parent, width=8, bg="#010203", fg="#88ffcc", insertbackground="#88ffcc")
        self.frame_entry.insert(0, "3")
        self.frame_entry.pack(**pad)
        ttk.Label(parent, text="Replacement Algorithm:").pack(anchor='w', **pad)
        self.mem_algo = ttk.Combobox(parent, values=["FIFO", "LRU", "Optimal"], state="readonly")
        self.mem_algo.set("FIFO")
        self.mem_algo.pack(**pad)
        ttk.Button(parent, text="▶ Run Memory (Live)", command=self.run_memory_live).pack(fill='x', **pad)

    # ----------------- CPU: Helpers -----------------
    def parse_processes(self):
        text = self.process_text.get("1.0", "end-1c").strip().splitlines()
        if not text:
            raise ValueError("Enter at least one process line.")
        processes = []
        for line in text:
            parts = line.split()
            if len(parts) < 3:
                raise ValueError("Each line must: PID Arrival Burst [Priority]")
            pid, arr, burst = parts[0], int(parts[1]), int(parts[2])
            priority = int(parts[3]) if len(parts) > 3 else 1
            processes.append({'pid': pid, 'arrival': arr, 'burst': burst, 'orig_burst': burst, 'priority': priority})
        return processes

    def run_selected(self):
        try:
            processes = self.parse_processes()
            algo = self.cpu_algo.get()
            quantum = int(self.quantum_entry.get()) if self.quantum_entry.get() else 2
            mode = self.mode_combo.get()
            if mode.startswith("Live"):
                # animate selected algorithm
                thread = threading.Thread(target=self.animate_cpu, args=(processes, algo, quantum))
                thread.start()
            else:
                # instant
                if algo == "FCFS": gantt, procs = fcfs_scheduling(processes)
                elif algo == "SJF": gantt, procs = sjf_scheduling(processes)
                elif algo == "Priority": gantt, procs = priority_scheduling(processes)
                else: gantt, procs = round_robin(processes, quantum)
                self.display_cpu_results(gantt, procs, algo)
                self.plot_gantt_single(gantt, algo)
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def run_compare_all(self):
        try:
            processes = self.parse_processes()
            quantum = int(self.quantum_entry.get()) if self.quantum_entry.get() else 2
            algos = ["FCFS", "SJF", "Priority", "Round Robin"]
            results = {}
            for a in algos:
                if a == "FCFS": gantt, procs = fcfs_scheduling(processes)
                elif a == "SJF": gantt, procs = sjf_scheduling(processes)
                elif a == "Priority": gantt, procs = priority_scheduling(processes)
                else: gantt, procs = round_robin(processes, quantum)
                results[a] = (gantt, procs)
            self.display_comparative_metrics(results)
            self.plot_gantt_compare(results)
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def animate_cpu(self, processes, algo, quantum):
        # step through time, updating gantt as we progress
        try:
            procs = [dict(p) for p in processes]
            # compute full gantt first to know timeline, then animate segments
            if algo == "FCFS": full_gantt, full_procs = fcfs_scheduling(procs)
            elif algo == "SJF": full_gantt, full_procs = sjf_scheduling(procs)
            elif algo == "Priority": full_gantt, full_procs = priority_scheduling(procs)
            else: full_gantt, full_procs = round_robin(procs, quantum)

            # animate by revealing segments
            current_gantt = []
            max_time = max(end for _, _, end in full_gantt) if full_gantt else 0
            self.figure.clf()
            ax = self.figure.add_subplot(111)
            ax.set_facecolor('#0b0f12')
            colors = ['#ff0066', '#2200ff', '#00c8ff', '#00ff15', '#eeff33', '#ff4733']
            for t in range(0, max_time + 1):
                # reveal segments whose end <= t
                current_gantt = [(pid, s, e) for (pid, s, e) in full_gantt if e <= t]
                ax.clear()
                for i, (pid, start, end) in enumerate(current_gantt):
                    ax.barh(pid, end - start, left=start, color=colors[i % len(colors)])
                    ax.text(start + (end - start)/2, i, pid, ha='center', va='center', color='white', fontweight='bold')
                ax.set_xlim(0, max_time + 1)
                ax.set_xlabel('Time')
                ax.set_title(f'Live Gantt - {algo}')
                ax.set_facecolor('#0b0f12')
                self.canvas.draw()
                time.sleep(0.6)  # pace of animation

            # final display and metrics
            self.display_cpu_results(full_gantt, full_procs, algo)
            self.plot_gantt_single(full_gantt, algo)
        except Exception as e:
            messagebox.showerror('Error', str(e))

    def display_cpu_results(self, gantt, procs, algo):
        self.metrics_text.delete('1.0', tk.END)
        total_wait = sum(p['waiting'] for p in procs)
        total_turn = sum(p['turnaround'] for p in procs)
        avg_wait = total_wait / len(procs)
        avg_turn = total_turn / len(procs)
        lines = [f"Algorithm: {algo}", f"Avg Waiting Time: {avg_wait:.2f}", f"Avg Turnaround Time: {avg_turn:.2f}", "\nProcesses:"]
        for p in procs:
            lines.append(f"{p['pid']}: Wait={p['waiting']}, Turn={p['turnaround']}")
        self.metrics_text.insert(tk.END, "\n".join(lines))

    def plot_gantt_single(self, gantt, algo):
        self.figure.clf()
        ax = self.figure.add_subplot(111)
        colors = ['#ff0066', '#2200ff', '#00c8ff', '#00ff15', '#eeff33', '#ff4733']
        y_positions = {pid: i for i, (pid, _, _) in enumerate(gantt)}
        for i, (pid, start, end) in enumerate(gantt):
            ax.barh(pid, end - start, left=start, color=colors[i % len(colors)])
            ax.text(start + (end - start)/2, i, pid, ha='center', va='center', color='white', fontweight='bold')
        ax.set_xlabel('Time')
        ax.set_title(f'Gantt Chart - {algo}')
        ax.set_facecolor('#0b0f12')
        self.canvas.draw()

    def plot_gantt_compare(self, results):
        # results: {algo: (gantt, procs)}
        self.figure.clf()
        n = len(results)
        cols = 1
        rows = n
        for idx, (algo, (gantt, procs)) in enumerate(results.items(), start=1):
            ax = self.figure.add_subplot(rows, cols, idx)
            colors = ['#ff0066', '#2200ff', '#00c8ff', '#00ff15', '#eeff33', '#ff4733']
            for i, (pid, start, end) in enumerate(gantt):
                ax.barh(pid, end - start, left=start, color=colors[i % len(colors)])
                ax.text(start + (end - start)/2, i, pid, ha='center', va='center', color='white', fontweight='bold')
            ax.set_ylabel(algo)
            ax.set_facecolor('#0b0f12')
        self.figure.suptitle('Comparative Gantt Charts')
        self.canvas.draw()

    def display_comparative_metrics(self, results):
        # show a small table-like text comparing avg wait and turnaround
        lines = ["Comparative Metrics:\n"]
        lines.append(f"Algo\tAvgWait\tAvgTurn")
        for algo, (gantt, procs) in results.items():
            total_wait = sum(p['waiting'] for p in procs)
            total_turn = sum(p['turnaround'] for p in procs)
            avg_wait = total_wait / len(procs)
            avg_turn = total_turn / len(procs)
            lines.append(f"{algo}\t{avg_wait:.2f}\t{avg_turn:.2f}")
        self.metrics_text.delete('1.0', tk.END)
        self.metrics_text.insert(tk.END, "\n".join(lines))

    # ----------------- Memory: Live visualization -----------------
    def run_memory_live(self):
        try:
            pages = list(map(int, self.ref_entry.get().split(',')))
            frames = int(self.frame_entry.get())
            algo = self.mem_algo.get()
            if algo == "FIFO": faults, history = fifo_page_replacement(pages, frames)
            elif algo == "LRU": faults, history = lru_page_replacement(pages, frames)
            else: faults, history = optimal_page_replacement(pages, frames)
            # animate history
            thread = threading.Thread(target=self.animate_memory_history, args=(history, faults, algo, frames))
            thread.start()
        except Exception as e:
            messagebox.showerror('Error', str(e))

    def animate_memory_history(self, history, faults, algo, frames):
        self.mem_canvas.delete('all')
        box_w, box_h = 220, 28
        x0, y0 = 20, 10
        for step, (page, state) in enumerate(history, start=1):
            # draw frames empty
            self.mem_canvas.delete('all')
            self.mem_canvas.create_text(110, 8, text=f"Step {step}: Page {page}", fill="#aaffff")
            for i in range(frames):
                y = y0 + i*(box_h+6)
                self.mem_canvas.create_rectangle(x0, y, x0+box_w, y+box_h, outline='#4488ff')
                if i < len(state):
                    self.mem_canvas.create_text(x0+box_w/2, y+box_h/2, text=str(state[i]), fill='#fff')
            self.canvas.draw()
            time.sleep(0.8)
        # final metrics
        self.memory_result_popup(faults, algo)

    def memory_result_popup(self, faults, algo):
        message = f"Algorithm: {algo}\nTotal Page Faults: {faults}"
        messagebox.showinfo('Memory Simulation Result', message)

# ==========================================================
# MAIN
# ==========================================================
if __name__ == "__main__":
    root = tk.Tk()
    app = OSSimulator(root)
    root.mainloop()
