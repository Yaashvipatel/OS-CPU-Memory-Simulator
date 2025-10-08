# 🧠 CPU Scheduling and Memory Management Simulator  

## 📘 Project Overview  
This project, **CPU Scheduling and Memory Management Simulator**, is an interactive educational tool designed to demonstrate how operating systems manage processes and memory.  
It helps students and learners visualize the working of different **CPU scheduling** and **memory management algorithms** through interactive charts and tables.

Developed as part of the **Operating Systems (OS-V-T056)** project by **Team AlgoVengers**.

---

## 👩‍💻 Team Members  

| Name | Role | Email |
|------|------|--------|
| **Patel, Yaashvi** (Team Lead) | Algorithm Design & GUI | yaashvipatel@gmail.com |
| **Gupta, Adhishree** | Scheduling Module | guptaadhishree07@gmail.com |
| **Khan, Urooj** | Memory Management Module | khnurooj.pvt@gmail.com |
| **Singh, Ishita** | Testing & Documentation | ishitasingh0804@gmail.com |

---

## 🚀 Features  

### 🧩 CPU Scheduling Module
Implements and visualizes:  
- **FCFS (First Come First Serve)**  
- **SJF (Shortest Job First)**  
- **Round Robin**  
- **Priority Scheduling**

Visual Output:  
- Gantt Chart for process execution timeline  
- Average waiting and turnaround time metrics  

### 💾 Memory Management Module
Implements and visualizes:  
- **FIFO (First-In First-Out)**  
- **LRU (Least Recently Used)**  
- **Optimal Page Replacement**

Visual Output:  
- Frame allocation tables  
- Page fault tracking  
- Comparative statistics of algorithms  

---

## 🧱 System Architecture  

The simulator follows a **modular structure**:

├── cpu_scheduling/
│ ├── fcfs.py
│ ├── sjf.py
│ ├── round_robin.py
│ └── priority.py
│
├── memory_management/
│ ├── fifo.py
│ ├── lru.py
│ └── optimal.py
│
├── gui/
│ ├── main_window.py
│ └── visualization.py
│
└── main.py







---

## ⚙️ Technology Stack  

| Component | Technology Used |
|------------|----------------|
| **Programming Language** | Python 3.x |
| **GUI Framework** | Tkinter |
| **Visualization** | Matplotlib / Seaborn |
| **Data Handling** | Pandas (optional) |
| **Version Control** | Git & GitHub |

---

## 🧩 How to Run  

1. Clone the Repository
   ```bash
   git clone https://github.com/<your-username>/<repo-name>.git
   cd <repo-name>
Install Dependencies

bash
Copy code
pip install matplotlib pandas seaborn
Run the Simulator

bash
Copy code
python main.py




📊 Output Preview

🧮 CPU Scheduling Gantt Chart

💾 Memory Frame Table

📈 Algorithm Comparison Graphs

Each algorithm can be executed independently or compared side by side.

🎯 Learning Outcome

This project aims to:

Bridge the gap between theoretical OS concepts and practical visualization.

Enhance student understanding of process scheduling and memory allocation.

Serve as a reusable educational tool for OS labs and demonstrations.

📚 References

Silberschatz, A., Galvin, P. B., & Gagne, G. — Operating System Concepts (10th Edition).

Tanenbaum, A. S., & Bos, H. — Modern Operating Systems (4th Edition).

Stallings, W. — Operating Systems: Internals and Design Principles.

Research papers and open-source simulators like OS-Sim and EduSched.

🏁 Project Status

✅ CPU Scheduling algorithms implemented
✅ Memory Management algorithms integrated
🚧 GUI visualization under testing
📦 Final version packaging and documentation in progress

🪪 License

This project is developed for educational purposes and can be freely used or extended with proper attribution.
