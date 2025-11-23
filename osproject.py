import tkinter as tk
import threading
import time
import random

class Fork:
    def __init__(self, id):
        self.id = id
        self.is_available = True
        self.lock = threading.Lock()

class Traffic:
    def __init__(self, id, left_fork, right_fork):
        self.id = id
        self.left_fork = left_fork
        self.right_fork = right_fork
        self.amount_eaten = 0
        self.is_eating = False
        self.is_snoozing = False
        self.is_finished = False

    def run(self):
        while self.amount_eaten < 50:
            self.check_if_left_fork_available()
            if self.is_eating:
                self.check_if_right_fork_available()

            if self.is_eating:
                self.start_eating()
            else:
                time.sleep(0.5)

        self.is_finished = True

    def check_if_left_fork_available(self):
        with self.left_fork.lock:
            if self.left_fork.is_available:
                self.left_fork.is_available = False
                self.is_eating = True
            else:
                self.is_eating = False

    def check_if_right_fork_available(self):
        with self.right_fork.lock:
            if self.right_fork.is_available:
                self.right_fork.is_available = False
                self.is_eating = True
            else:
                self.left_fork.is_available = True
                self.is_eating = False

    def start_eating(self):
        for _ in range(10):
            self.amount_eaten += 1
            time.sleep(0.5)

        self.left_fork.is_available = True
        self.right_fork.is_available = True
        self.is_eating = False

        self.is_snoozing = True
        time.sleep(5)
        self.is_snoozing = False

class TrafficControlApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Traffic Intersection Control")

        self.traffic_labels = []
        self.progress_bars = []
        self.zzz_labels = []
        self.finished_labels = []

        self.forks = [Fork(i) for i in range(5)]
        self.traffics = [
            Traffic(i + 1, self.forks[i], self.forks[(i + 1) % 5]) for i in range(5)
        ]

        self.setup_ui()
        self.start_simulation()

    def setup_ui(self):
        for i in range(5):
            label = tk.Label(
                self.root, text=f"Traffic {i + 1}", bg="black", fg="white", width=20, height=2
            )
            label.grid(row=i, column=0, padx=10, pady=10)
            self.traffic_labels.append(label)

            progress = tk.IntVar()
            progress_bar = tk.Scale(
                self.root, from_=0, to=50, orient="horizontal", variable=progress, length=200
            )
            progress_bar.grid(row=i, column=1, padx=10, pady=10)
            self.progress_bars.append(progress)

            zzz_label = tk.Label(
                self.root, text="Stop", fg="red", font=("Arial", 10), width=10
            )
            zzz_label.grid(row=i, column=2)
            zzz_label.grid_remove()
            self.zzz_labels.append(zzz_label)

            finished_label = tk.Label(
                self.root, text="Flow Complete", fg="green", font=("Arial", 10), width=15
            )
            finished_label.grid(row=i, column=3)
            finished_label.grid_remove()
            self.finished_labels.append(finished_label)

    def start_simulation(self):
        threads = []
        for i, traffic in enumerate(self.traffics):
            thread = threading.Thread(target=self.run_traffic, args=(traffic, i))
            thread.start()
            threads.append(thread)

        self.root.after(100, self.update_gui)
        self.root.mainloop()

        for thread in threads:
            thread.join()

    def run_traffic(self, traffic, index):
        traffic.run()

    def update_gui(self):
        for i, traffic in enumerate(self.traffics):
            self.progress_bars[i].set(traffic.amount_eaten)

            if traffic.is_finished:
                self.traffic_labels[i].config(bg="green")
                self.finished_labels[i].grid()
            elif traffic.is_snoozing:
                self.traffic_labels[i].config(bg="yellow")
                self.zzz_labels[i].grid()
            else:
                self.traffic_labels[i].config(bg="black")
                self.zzz_labels[i].grid_remove()

        self.root.after(100, self.update_gui)

if __name__ == "__main__":
    TrafficControlApp()
