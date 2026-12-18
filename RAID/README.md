# RAID Simulator

The RAID Simulator is part of the CS307 Operating Systems project. It demonstrates how different RAID levels distribute data, manage storage capacity, handle disk failures, and recover lost data.

The simulator is implemented in Python using simulated drives, integer data blocks, Matplotlib, and Streamlit.

## 1. Implemented RAID Levels

| Feature | RAID 0 | RAID 1 | RAID 5 |
| --- | --- | --- | --- |
| Storage technique | Striping | Mirroring | Striping with distributed parity |
| Minimum drives | 2 | 2 | 3 |
| Data redundancy | No | Yes | Yes |
| Single-drive failure tolerance | No | Yes | Yes |
| Degraded reads | No | Yes | Yes |
| Drive replacement | Unsupported | Supported | Supported |
| Data reconstruction | Unsupported | Mirroring | XOR parity |

## 2. Project Structure

| File | Description |
| --- | --- |
| `drive.py` | Shared simulated drive model |
| `raid0.py` | RAID 0 striping and failure handling |
| `raid1.py` | RAID 1 mirroring, replacement and rebuild |
| `raid5.py` | RAID 5 distributed parity and reconstruction |
| `raid5_ui.py` | Standalone RAID 5 Streamlit interface |
| `plots.py` | Storage capacity and availability comparison charts |
| `performance.py` | Performance comparison using drive operation counts |
| `../tests/test_raid01.py` | Automated tests for the shared drive, RAID 0 and RAID 1 |
| `../tests/test_raid5.py` | Automated RAID 5 and comparison chart tests |
| `raid01_ui.py` | Interactive Streamlit interface for RAID 0 and RAID 1 |

## 3. Installation

Run the following commands from the repository root using PowerShell.

Create a virtual environment:

```powershell
py -m venv .venv
```

Activate the virtual environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install the required dependencies:

```powershell
python -m pip install -r requirements.txt
```

## 4. Shared Drive Model

The `Drive` class represents an individual simulated disk.

Each drive contains:

- A fixed storage capacity measured in blocks.
- A list of data blocks.
- A failure state.
- Read and write operations.
- Block index validation.

Empty blocks are represented by `None`, allowing zero to be stored as valid data.

### Available methods

| Method | Description |
| --- | --- |
| `Drive(capacity)` | Creates a simulated drive |
| `write(index, value)` | Stores a value in a block |
| `read(index)` | Returns the stored value |
| `fail()` | Simulates a drive failure |

### Example

```python
from RAID.drive import Drive

drive = Drive(4)

drive.write(0, 25)

print(drive.blocks)
print(drive.read(0))
```

Expected output:

```text
[25, None, None, None]
25
```

A failed drive rejects subsequent read and write operations.

## 5. Shared RAID Interface

All three RAID levels support a common array creation interface.

```python
create_array(drives)
```

| Method | Description |
| --- | --- |
| `write(data)` | Appends data blocks to the array |
| `read(block)` | Reads a logical data block |
| `fail(index)` | Simulates a disk failure |
| `replace(index, drive)` | Installs a replacement drive |
| `rebuild(index)` | Reconstructs data on a replacement drive |
| `status()` | Returns array information and recovery state |

RAID 0 explicitly rejects replacement and rebuild operations because it has no redundant data.

Disk and block indexes start at zero.

## 6. RAID 0 - Striping

RAID 0 distributes consecutive data blocks across multiple drives.

It provides high storage efficiency because each data block is stored once. A single disk failure makes the entire array unavailable.

### Usable capacity

```text
Usable capacity = Number of drives × Smallest drive capacity
```

### Example distribution

Input data:

```text
[10, 20, 30, 40]
```

| Block position | Drive 0 | Drive 1 |
| --- | --- | --- |
| 0 | 10 | 20 |
| 1 | 30 | 40 |

### Running RAID 0

Start Python from the repository root:

```powershell
python
```

Run the following Python code:

```python
from RAID.drive import Drive
from RAID.raid0 import create_array

drives = [Drive(2), Drive(2)]
array = create_array(drives)

array.write([10, 20, 30, 40])

print([drive.blocks for drive in drives])
print([array.read(i) for i in range(4)])

array.fail(0)

print(array.status()["available"])
```

Expected output:

```text
[[10, 30], [20, 40]]
[10, 20, 30, 40]
False
```

## 7. RAID 1 - Mirroring

RAID 1 stores identical copies of data across all active mirrors.

When a disk fails, the remaining working mirrors continue serving read and write operations. A replacement disk can be rebuilt using a surviving copy.

### Usable capacity

```text
Usable capacity = Smallest drive capacity
```

### Example distribution

| Block position | Drive 0 | Drive 1 |
| --- | --- | --- |
| 0 | 10 | 10 |
| 1 | 20 | 20 |
| 2 | 30 | 30 |
| 3 | 40 | 40 |

### Running RAID 1

```python
from RAID.drive import Drive
from RAID.raid1 import create_array

array = create_array([Drive(4), Drive(4)])

array.write([10, 20, 30])

array.fail(0)

print(array.read(1))
print(array.status()["recovery_state"])

replacement = Drive(4)
array.replace(0, replacement)

array.write([40])
array.rebuild(0)

print(replacement.blocks)
print(array.status()["recovery_state"])

array.fail(1)

print(array.read(3))
```

Expected output:

```text
20
degraded
[10, 20, 30, 40]
healthy
40
```

The final read verifies that the rebuilt drive can independently provide the stored data after the other drive fails.

### Running the RAID 0 and RAID 1 Interface

The interactive Streamlit interface supports:

- RAID level selection.
- Disk count and capacity configuration.
- Data input and visualization.
- Disk failure simulation.
- Disk replacement and rebuilding for RAID 1.
- Storage capacity and recovery status.
- Simulation reset.

Run the following command from the repository root:

```powershell
python -m streamlit run RAID/raid01_ui.py --server.port 8503
```

Open http://localhost:8503 in your browser.

## 8. RAID 5 - Distributed Parity

RAID 5 distributes data and parity blocks across multiple drives.

Parity is calculated using the XOR operation and rotates between drives. When a single disk fails, its missing blocks can be reconstructed using the surviving blocks in each stripe.

### Features

- Data striping.
- Rotating XOR parity.
- Single-disk failure simulation.
- Degraded reads.
- Drive replacement.
- Data reconstruction.
- Shared drive interface.
- Interactive standalone Streamlit demo.

### Usable capacity

For equal-sized drives:

```text
Usable capacity = (Number of drives - 1) × Drive capacity
```

### Running the RAID 5 Python demo

Exit the Python interpreter using `exit()` before running terminal commands.

```powershell
python RAID/raid5.py
```

### Running the RAID 5 interface

```powershell
python -m streamlit run RAID/raid5_ui.py --server.port 8502
```

Open the local URL displayed in the terminal.

The interface allows users to configure disks, enter data, inspect parity calculations, simulate a disk failure, and reconstruct missing blocks.

## 9. Performance Comparison

The performance experiment compares the number of simulated drive operations required to store the same workload across RAID 0, RAID 1 and RAID 5.

The `CountingDrive` class extends the shared `Drive` class and records successful read and write operations.

### Experimental configuration

| Parameter | Value |
| --- | --- |
| Number of drives | 3 |
| Capacity per drive | 4 blocks |
| Total physical capacity | 12 blocks |
| Input data | [10, 20, 30, 40] |
| Logical blocks written | 4 |

### Running the performance comparison

```powershell
python -m RAID.performance
```

### Expected results

| RAID level | Drive reads | Drive writes | Total operations |
| --- | ---: | ---: | ---: |
| RAID 0 | 0 | 4 | 4 |
| RAID 1 | 0 | 12 | 12 |
| RAID 5 | 8 | 8 | 16 |

The program generates a comparison chart named `raid_performance.png` in the working directory.

### Results interpretation

- RAID 0 requires the fewest operations because each data block is written once.
- RAID 1 requires additional writes to maintain identical copies across all three drives.
- RAID 5 requires additional reads and writes to calculate and update parity.

These results represent the operation overhead of the current simulation. Actual hardware throughput, parallel disk access and physical disk latency are outside the scope of this measurement.

## 10. Storage Capacity and Reliability

The following comparison uses three drives with four blocks each.

| Metric | RAID 0 | RAID 1 | RAID 5 |
| --- | ---: | ---: | ---: |
| Total physical capacity | 12 | 12 | 12 |
| Usable capacity | 12 | 4 | 8 |
| Storage efficiency | 100% | 33.33% | 66.67% |
| Available after one failure | No | Yes | Yes |
| Recovery supported | No | Yes | Yes |
| Maximum tolerated drive failures | 0 | 2 | 1 |

The RAID 1 implementation mirrors every block across all active drives, allowing a three-drive array to tolerate up to two failed drives while one complete mirror survives.

The `plots.py` module provides comparison charts for usable capacity and data availability.

## 11. Automated Testing

The project uses Python's built-in `unittest` framework to verify simulator behavior.

### RAID 0 and RAID 1 tests

```powershell
python -m unittest discover -s tests -p "test_raid01.py" -v
```

| Test group | Number of tests |
| --- | ---: |
| Shared drive | 3 |
| RAID 0 | 5 |
| RAID 1 | 6 |
| Total | 14 |

The tests cover:

- Data storage and retrieval.
- Invalid block indexes.
- Failed drive access.
- Data striping.
- Logical read order.
- Storage capacity limits.
- Data mirroring.
- Degraded reads.
- Drive replacement.
- Mirror rebuilding.
- Complete drive failure.

### RAID 5 tests

```powershell
python -m unittest discover -s tests -p "test_raid5.py" -v
```

The RAID 5 tests cover parity calculations, degraded reads, partial stripes, disk replacement, reconstruction, input validation and comparison charts.

### Run all project tests

```powershell
python -m unittest discover -s tests -v
```

## 12. Running the Main Application

```powershell
python -m streamlit run app.py
```

The main application includes disk scheduling simulation, algorithm comparisons and a preview of the RAID simulator controls.

Full integration of the RAID operations into the main Streamlit page is pending.

## 13. Contributions

| Team member | Contribution |
| --- | --- |
| Abdulkader Jalal | Shared drive model, RAID 0, RAID 1, failure handling, mirror recovery, performance measurement, automated testing, interactive Streamlit interface and documentation |
| Elif Sena Akdogan | RAID 5 implementation, distributed parity, degraded reads, disk reconstruction, standalone Streamlit interface, shared RAID integration, comparison charts and automated testing |