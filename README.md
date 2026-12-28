# Disk Scheduling and RAID Simulator

CS307 – Operating Systems  
International University of Sarajevo

## 1. Project Overview

This project is an interactive simulator that demonstrates two important concepts in operating systems:

- Disk scheduling algorithms and disk head movement.
- RAID storage systems, performance, reliability and data recovery.

The application allows users to configure simulations, compare algorithms, visualize results and investigate how different storage techniques respond to disk failures.

The entire project is integrated into a single Streamlit application.

## 2. Technologies

| Technology | Purpose |
| --- | --- |
| Python | Simulation logic and algorithms |
| Streamlit | Interactive graphical interface |
| Matplotlib | Charts and visualizations |
| Altair (installed with Streamlit) | Interactive charts on the comparison page |
| Unittest | Automated testing |
| Git and GitHub | Version control and collaboration |

## 3. Installation and Setup

### Requirements

- Python 3.10 or later
- Git

### Clone the repository

```powershell
git clone https://github.com/Axlda/disk-scheduling-raid-simulator.git
cd disk-scheduling-raid-simulator
```

### Create a virtual environment

```powershell
py -m venv .venv
```

### Activate the virtual environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### Install dependencies

```powershell
python -m pip install -r requirements.txt
```

## 4. Running the Application

Run the following command from the project root:

```powershell
python -m streamlit run app.py
```

Open the local URL displayed in the terminal, normally:

http://localhost:8501

Use the sidebar to navigate between the four application pages.

| Page | Purpose |
| --- | --- |
| University Server Scenario | Start here for The Assignment Deadline |
| Disk Scheduling Simulator | Replay an individual scheduling algorithm |
| Comparisons & Reports | Compare algorithms and export results |
| RAID Simulator | Simulate RAID levels, disk failures and recovery |

Press `Ctrl+C` in the terminal to stop the application.

### The Assignment Deadline

1. **Incoming Requests** generates 6, 12 or 24 requests on a 200-cylinder disk. Every queue includes at least three uploads.
2. **Disk Scheduling** replays each selected algorithm on the unchanged queue. Finish a run to save its results.
3. **Disk Failure** uses the first three or four uploads on a separate three-drive array with four slots per drive. Each assignment occupies one integer block containing its request number. Store the files, fail a drive and attempt retrieval. Replace and rebuild where possible, or try another level with the same files. Scheduling does not control RAID placement.
4. **Final Report** compares completed schedules against the first run and shows each trial with a retrieval attempt, including the latest read and verified or unattempted recovery. Download both tables as CSV.

Changing RAID levels starts a fresh trial and keeps completed trials. Generating a new queue or restarting clears the scenario. The standalone simulators keep independent state.

Scheduling views use Streamlit 1.52 or later for a lightweight browser component. Play, pause, change speed, step in either direction or jump to the end. The standalone graph updates when paused, stepped or finished. Leaving a page pauses playback. Refreshing the browser starts a new session.

## 5. Disk Scheduling Simulator

Disk scheduling determines the order in which disk requests are serviced.

The simulator demonstrates how different scheduling algorithms affect total head movement and average movement per request.

### Implemented algorithms

| Algorithm | Description |
| --- | --- |
| FCFS | First Come First Served |
| SSTF | Shortest Seek Time First |
| SCAN | Services requests while moving toward a disk boundary before reversing |
| C-SCAN | Services requests in one direction and returns to the opposite boundary |
| IFCFS | Improved First Come First Served |
| Elnaas & Sullabi (2024) | Research-based disk scheduling algorithm |
| ODSA | Optimized Disk Scheduling Algorithm |

### Features

- Custom request queues.
- Configurable initial head position.
- Configurable maximum cylinder.
- Initial movement direction.
- Research-based workload presets.
- Disk head movement visualization.
- Service order and head path.
- Individual movement calculations.
- Total and average head movement.

### Scheduling interface

Each scheduling algorithm follows a common function interface.

```python
def schedule(requests, start_head, *, max_track, direction):
    ...
```

The function returns two independent lists:

- `service_order` contains the order in which requests are serviced.
- `head_path` contains the complete movement of the disk head.

Cylinder values are integers between `0` and `max_track`, inclusive.

The direction is either `"up"` or `"down"`.

Algorithms preserve the original request queue and service every request exactly once, including duplicate requests and zero-distance services.

An empty queue returns `([], [start_head])`.

### Scheduling behavior

FCFS follows the original arrival order.

SSTF recalculates distances after every request and resolves equal distances using arrival order.

SCAN and C-SCAN service requests at the current head position first. When requests remain behind the current sweep, SCAN travels to the physical boundary before reversing.

C-SCAN counts the full movement to the opposite boundary and continues in the original direction.

Both algorithms stop after servicing the final request.

### Python example

```python
from disk_scheduling.runner import run

result = run(
    "C-SCAN",
    [2, 7, 3],
    5,
    max_track=10,
    direction="up"
)

print(result.head_path)
print(result.total)
print(result.average)
```

Expected output:

```text
[5, 7, 10, 0, 2, 3]
18
6.0
```

The shared runner validates workloads, provides each scheduler with a fresh queue and returns a result containing the algorithm name, service order, head path, total movement and average movement.

## 6. Comparisons and Reports

Choose a preset or a custom group, a baseline and a queue. Load a research example, generate random requests or copy the current university workload. Editing the copy leaves the scenario intact.

For two or three algorithms, **Start comparison** moves all heads at the same simulated speed. Each track stops at its actual total distance. Manual steps visit the combined movement events, including duplicate services with zero travel. **Show Complete Results** skips playback. For larger groups, **Run Comparison** goes directly to the results.

The report includes movement totals, averages, baseline changes, Matplotlib charts, detailed calculations, all research workloads and CSV export.

**All workloads** runs the selected algorithms on every research workload. Choose which workloads to include, and the table and bar chart both follow. Hover over a bar to see its workload, algorithm and total movement.

**Head position explorer** compares ODSA with Elnaas & Sullabi (2024) on the current queue and direction, whichever algorithms are selected above. Move the slider to try another starting head and see which total is shorter. The line chart shows both totals from every starting head, with a vertical line at the slider position. Disks with 5,000 or more cylinders are sampled at even intervals. The slider leaves the page inputs and the animation unchanged.

### Performance metrics

**Total head movement**

The sum of the absolute distances between consecutive positions in the head path.

```text
Total movement = Σ |current position - previous position|
```

**Average head movement**

```text
Average movement = Total movement / Number of requests
```

An empty request queue produces an average of zero.

**Percentage improvement**

```text
Improvement = ((Baseline - Proposed) / Baseline) × 100
```

A positive value indicates reduced movement. A negative value indicates increased movement.

A zero baseline produces an unavailable percentage.

Movement is measured in cylinders. The simulator does not convert cylinder movement into physical seek time.

## 7. RAID Simulator

The RAID Simulator is integrated into the main Streamlit application.

It contains four tabs:

- RAID 0
- RAID 1
- RAID 5
- Performance & Reliability

### Supported RAID levels

| Feature | RAID 0 | RAID 1 | RAID 5 |
| --- | --- | --- | --- |
| Storage technique | Striping | Mirroring | Distributed parity |
| Minimum disks | 2 | 2 | 3 |
| Redundancy | No | Yes | Yes |
| Single-disk failure tolerance | No | Yes | Yes |
| Data recovery | No | Mirror rebuild | XOR reconstruction |
| Usable capacity | N × C | C | (N - 1) × C |

`N` represents the number of disks and `C` represents the capacity of each equal-sized disk.

Set the drive count and blocks per drive to initialize an empty array. Changing either resets that tab. Enter integer blocks from 0 to 255 and choose **Write data** to append. RAID 1 copies each block to all active mirrors. RAID 5 rotates purple parity blocks and treats empty slots as zero in XOR. Expand the parity calculation to inspect a stripe.

Choose a drive, simulate failure and read a logical block. A degraded read leaves the failed drive offline. On a recoverable array, select the failed drive, replace it and start the rebuild. RAID 0 requires a fresh array or an external backup.

Drive cards replay recorded writes after the model finishes. The replay can be skipped. Verification compares the replacement's physical contents and all logical reads with the expected data. Usable capacity includes occupied blocks. **Storage details** shows unallocated blocks and the optional RAID 5 capacity estimate in GB.

### Performance comparison

The simulator compares RAID levels using simulated disk operations, usable capacity, storage efficiency and availability after failure.

Operation counts represent the work performed by the simulation. They do not represent physical disk speeds or measured execution times.

For detailed explanations, examples and standalone execution commands, see the [RAID documentation](RAID/README.md).

## 8. Research and Verification

The project includes workloads and regression tests based on published disk scheduling examples.

### ODSA research paper

[Bhoi, Panda and Faruk (2012)](https://research.ijcaonline.org/volume40/number11/pxc3877329.pdf)

The following table contains average head movement values in cylinders per request.

| Case | Start | Direction | FCFS | SSTF | SCAN | C-SCAN | ODSA |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 45 | Up | 48 | 35.625 | 38.125 | 42.5 | 24.375 |
| 2 | 66 | Down | 38.875 | 19.5 | 22.75 | 43.875 | 18.75 |
| 3 | 125 | Down | 35.375 | 29.375 | 35.625 | 40.625 | 21.25 |

The classical scheduling tests reproduce the twelve baseline averages.

The proposed scheduling tests independently verify the ODSA averages.

To reproduce the baseline results interactively, use a maximum cylinder of 180 and select the directions shown in the table. For cases 2 and 3, change the preset direction to Down.

The following details are important when interpreting the paper:

- The case descriptions omit the movement direction. The directions above follow the corresponding figures.
- C-SCAN includes the complete wrap movement.
- The paper does not specify an SSTF tie-breaking rule.
- The paper describes the results as average seek time, while the simulator reports average cylinder movement.
- The ODSA description contains inconsistencies between its direction wording, flowchart and examples.

### Elnaas & Sullabi (2024)

The implementation includes published workload examples and regression tests.

One published example reports a total movement of 177, while the path from 53 to 14 to 183 produces 208 cylinders of movement.

The project documents this discrepancy and follows the calculated head movement for that example.

### Research sources

- [Mishra et al.](https://research.ijcaonline.org/volume47/number13/pxc3880298.pdf#page=2)
- [Research workload examples – arXiv](https://arxiv.org/pdf/1403.0334)
- [Bhoi, Panda and Faruk – ODSA](https://research.ijcaonline.org/volume40/number11/pxc3877329.pdf)
- [Elnaas & Sullabi (2024)](https://ijeit.misuratau.edu.ly/index.php/ijeit/article/view/485)

Research workloads and their source links are stored in `disk_scheduling/workloads.py`.

## 9. Project Structure

| File or directory | Purpose |
| --- | --- |
| `app.py` | Main application and navigation |
| `pages/` | Streamlit application pages |
| `pages/raid_simulator.py` | Integrated RAID simulator |
| `disk_scheduling/algorithms/` | Scheduling algorithm implementations |
| `disk_scheduling/runner.py` | Algorithm registry and input validation |
| `disk_scheduling/compare.py` | Movement calculations and metrics |
| `disk_scheduling/ui.py` | Shared scheduling interface components |
| `disk_scheduling/playback.py` | Map runner steps to individual requests and track playback time |
| `disk_scheduling/timeline.py` | Shared comparison distance and event steps |
| `disk_scheduling/animation.py`, `disk_scheduling/track.js` | Shared controls, live metrics and disk track |
| `disk_scheduling/university.py` | Synthetic file requests, original queue and completed scheduling results |
| `disk_scheduling/plots.py` | Scheduling visualizations |
| `disk_scheduling/multi_workload.py` | Totals and interactive chart for all research workloads |
| `disk_scheduling/head_explorer.py` | ODSA and Elnaas & Sullabi totals from every starting head |
| `disk_scheduling/workloads.py` | Research workloads and presets |
| `RAID/` | RAID models, standalone demos and performance comparisons |
| `RAID/experiment.py`, `RAID/visualization.py`, `RAID/drives.js` | Recorded operations, verification and shared interactive drive cards |
| `tests/` | Automated tests |
| `requirements.txt` | Python dependencies |

## 10. Automated Testing

Run all automated tests from the project root.

```powershell
python -m unittest discover -s tests -v
```

### Test coverage

| Test file | Tests | Coverage |
| --- | ---: | --- |
| `test_app.py` | 2 | Page navigation, scenario state and RAID integration |
| `test_playback.py` | 7 | Playback, event identity and university workloads |
| `test_scheduling.py` | 5 | Classical scheduling algorithms |
| `test_proposed.py` | 5 | Research-based scheduling algorithms |
| `test_raid01.py` | 14 | Shared drive, RAID 0 and RAID 1 |
| `test_raid5.py` | 13 | RAID 5, recovery and comparison charts |
| `test_interactive.py` | 10 | Synchronized comparisons, drive traces, verification and complete scenario |
| `test_comparison_page.py` | 9 | Workload filter, head position explorer and their charts |
| **Total** | **65** | |

The test suite covers algorithm correctness, published examples, input validation, queue integrity, data distribution, disk failures, recovery and application integration.

## 11. Team Contributions

| Team member | Responsibilities |
| --- | --- |
| Teammate 1 | Classical scheduling algorithms, shared runner, application navigation and comparison tools |
| Teammate 2 | Advanced scheduling algorithms, research workloads, experimental comparisons and verification |
| Teammate 3 – Abdulkader Jalal | Shared drive model, RAID 0, RAID 1, performance measurement, RAID interfaces, automated testing, documentation and final RAID application integration |
| Teammate 4 – Elif Sena Akdogan | RAID 5, distributed parity, degraded reads, disk reconstruction, RAID 5 interface, shared RAID support, comparison charts and automated testing |

## 12. Simulation Limitations

- Disk scheduling calculations measure cylinder movement.
- RAID storage is simulated using in-memory Python objects.
- RAID performance is evaluated using simulated disk operation counts.
- Physical disk latency, hardware throughput and operating system caching are outside the simulation.
- Disk failures and recovery are simulated without accessing physical storage devices.

## 13. Educational Objectives

The project demonstrates:

- How scheduling algorithms affect disk head movement.
- How scheduling strategies perform under different workloads.
- How RAID distributes and protects data.
- The relationship between storage capacity, performance and reliability.
- How redundant storage systems recover from disk failures.
- How published algorithm results can be evaluated through simulation.
