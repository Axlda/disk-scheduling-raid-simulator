# RAID Simulator

Part of the CS307 Operating Systems project.

The RAID simulator demonstrates how RAID 0, RAID 1 and RAID 5 distribute data across multiple disks and respond to disk failures.

It provides interactive simulations, storage efficiency calculations, performance comparisons and data recovery demonstrations.

## 1. Implemented Features

- Shared drive model.
- RAID 0 data striping.
- RAID 1 data mirroring.
- RAID 5 distributed XOR parity.
- Disk failure simulation.
- Degraded operation.
- Disk replacement and rebuilding.
- Data reconstruction.
- Storage efficiency calculations.
- Disk operation counting.
- Performance and reliability comparisons.
- Interactive Streamlit interfaces.
- Integration with the main application.
- Automated testing.

## 2. File Structure

| File | Purpose |
| --- | --- |
| `drive.py` | Shared disk storage and failure model |
| `raid0.py` | RAID 0 implementation |
| `raid1.py` | RAID 1 implementation |
| `raid5.py` | RAID 5 implementation and XOR recovery |
| `raid01_ui.py` | Interactive RAID 0 and RAID 1 interface |
| `raid5_ui.py` | Interactive RAID 5 interface |
| `performance.py` | Disk operation measurement and performance comparison |
| `comparison_ui.py` | Interactive performance and reliability interface |
| `plots.py` | RAID comparison charts |
| `README.md` | RAID documentation |

## 3. Running the Simulator

The recommended way to access all RAID features is through the main application.

From the repository root, activate the virtual environment.

```powershell
.\.venv\Scripts\Activate.ps1
```

Install the dependencies if necessary.

```powershell
python -m pip install -r requirements.txt
```

Start the application.

```powershell
python -m streamlit run app.py
```

Select **RAID Simulator** from the sidebar.

The page contains four tabs.

| Tab | Purpose |
| --- | --- |
| RAID 0 | Data striping and failure simulation |
| RAID 1 | Data mirroring, replacement and rebuilding |
| RAID 5 | Distributed parity and data reconstruction |
| Performance & Reliability | Capacity, disk operations and failure comparisons |

## 4. Shared Drive Model

The `Drive` class represents a simulated physical disk.

```python
from RAID.drive import Drive

disk = Drive(4)
```

This creates a disk with four block slots.

Initial state:

```text
[None, None, None, None]
```

Each slot stores an integer. An empty slot contains `None`, allowing zero to be stored as valid data.

### Available operations

| Method | Description |
| --- | --- |
| `Drive(capacity)` | Creates a disk with a fixed capacity |
| `write(index, value)` | Stores a value in a block |
| `read(index)` | Reads a stored value |
| `fail()` | Marks the disk as failed |

### Example

```python
from RAID.drive import Drive

disk = Drive(4)

disk.write(0, 25)
disk.write(1, 50)

print(disk.blocks)
print(disk.read(0))
```

Expected output:

```text
[25, 50, None, None]
25
```

After calling `disk.fail()`, read and write operations raise a `RuntimeError`.

## 5. RAID 0 – Striping

RAID 0 distributes consecutive data blocks across multiple disks.

It provides full storage utilization without redundancy.

### Characteristics

- Minimum of two disks.
- Data is distributed across disks.
- No duplicate data or parity.
- Full storage efficiency for equal-sized disks.
- A single disk failure makes the array unavailable.
- Data rebuilding is unsupported.

### Data distribution example

Input:

```text
10, 20, 30, 40, 50, 60
```

| Block index | Disk 0 | Disk 1 |
| --- | ---: | ---: |
| 0 | 10 | 20 |
| 1 | 30 | 40 |
| 2 | 50 | 60 |

### Storage capacity

```text
Usable capacity = Number of disks × Smallest disk capacity
```

### Python example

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

The array becomes unavailable because RAID 0 has no redundant copy of the missing data.

## 6. RAID 1 – Mirroring

RAID 1 stores identical copies of data across multiple disks.

If a disk fails, the remaining active mirrors continue providing access to the data.

### Characteristics

- Minimum of two disks.
- Identical data stored on active mirrors.
- Continued operation after a single disk failure.
- Support for disk replacement.
- Support for mirror rebuilding.
- Recovery while at least one complete active mirror survives.

### Data distribution example

Input:

```text
10, 20, 30, 40
```

| Block index | Disk 0 | Disk 1 |
| --- | ---: | ---: |
| 0 | 10 | 10 |
| 1 | 20 | 20 |
| 2 | 30 | 30 |
| 3 | 40 | 40 |

### Storage capacity

```text
Usable capacity = Smallest disk capacity
```

With two equal-sized disks, storage efficiency is 50%.

This implementation mirrors all data across every active disk. With three equal-sized disks, storage efficiency is approximately 33.33%.

### Failure and recovery process

1. Write data to the array.
2. Simulate a disk failure.
3. Continue reading from a surviving mirror.
4. Install an empty replacement disk.
5. Rebuild the replacement using a surviving mirror.
6. Restore the array to a healthy state.

### Python example

```python
from RAID.drive import Drive
from RAID.raid1 import create_array

drives = [Drive(4), Drive(4)]
array = create_array(drives)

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

The final read demonstrates that the rebuilt disk contains the complete data.

## 7. RAID 5 – Distributed Parity

RAID 5 distributes data and parity blocks across multiple disks.

Parity is calculated using the XOR operation and rotates between disks.

When a single disk fails, the missing blocks can be reconstructed using the surviving blocks and parity information.

### Characteristics

- Minimum of three disks.
- Distributed data striping.
- Rotating XOR parity.
- Single-disk failure tolerance.
- Degraded reads.
- Disk replacement and reconstruction.
- Support for partial stripes.
- Two simultaneous disk failures make the array unrecoverable.

### Parity calculation

Consider two data blocks:

```text
A = 10
B = 20
```

Parity is calculated using XOR.

```text
P = A XOR B
P = 10 XOR 20
P = 30
```

If block A is lost, it can be reconstructed using B and P.

```text
A = B XOR P
A = 20 XOR 30
A = 10
```

### Example stripe layout

| Stripe | Disk 0 | Disk 1 | Disk 2 |
| --- | --- | --- | --- |
| 0 | Data A | Data B | Parity |
| 1 | Data C | Parity | Data D |
| 2 | Parity | Data E | Data F |

The parity location rotates to distribute parity storage across disks.

### Storage capacity

For equal-sized disks:

```text
Usable capacity = (Number of disks - 1) × Disk capacity
```

### Interactive demonstration

1. Select the RAID 5 tab.
2. Configure the number of disks.
3. Enter integer data blocks.
4. Inspect the generated stripe and parity layout.
5. Select a disk to fail.
6. Simulate the failure.
7. Inspect the reconstructed blocks.

The interactive demonstration uses `create_raid5()` and `recover_disk()`.

The RAID 5 backend also supports the shared drive interface through `create_array(drives)` for programmatic simulations, degraded reads, replacement and rebuilding.

## 8. Common RAID Interface

The RAID implementations provide a shared array interface.

| Method | Description |
| --- | --- |
| `create_array(drives)` | Creates a RAID array |
| `write(data)` | Appends integer data blocks |
| `read(block)` | Reads a logical block |
| `fail(index)` | Simulates a disk failure |
| `status()` | Returns array information and recovery state |
| `replace(index, drive)` | Installs a replacement disk |
| `rebuild(index)` | Reconstructs missing data |

Disk indexes and logical block indexes start at zero.

Replacement and rebuilding are supported by RAID 1 and RAID 5. RAID 0 cannot reconstruct lost data.

## 9. Interactive RAID 0 and RAID 1 Interface

The RAID 0 and RAID 1 simulators provide independent simulation states.

### Configuration

- Number of disks from 2 to 8.
- Capacity from 1 to 64 blocks per disk.
- Integer data blocks from 0 to 255.
- Comma-separated or space-separated input.

### Available actions

- Write data.
- View disk layouts.
- Inspect logical data.
- Simulate disk failure.
- Replace a failed RAID 1 disk.
- Rebuild a RAID 1 disk.
- Reset the simulation.

Changing the disk configuration starts a new simulation.

The interface preserves the current array between Streamlit interactions while the configuration remains unchanged.

## 10. Performance and Reliability

The performance module measures simulated physical disk operations for each RAID level.

A counting drive records the number of read and write operations performed by the RAID implementation.

### Experimental configuration

| Parameter | Value |
| --- | --- |
| Number of disks | 3 |
| Blocks per disk | 4 |
| Total physical capacity | 12 blocks |
| Input data | 10, 20, 30, 40 |
| Simulated failed disk | Disk 0 |

### Disk operation comparison

The following results represent the operations required to write the sample workload to healthy arrays.

| RAID level | Reads | Writes | Total operations |
| --- | ---: | ---: | ---: |
| RAID 0 | 0 | 4 | 4 |
| RAID 1 | 0 | 12 | 12 |
| RAID 5 | 8 | 8 | 16 |

Verification reads are excluded from these measurements.

RAID 0 performs the fewest operations because each block is written once.

RAID 1 writes every block to all three mirrors.

RAID 5 performs additional reads and writes to maintain parity in the current implementation.

### Storage efficiency

```text
Storage efficiency = (Usable capacity / Physical capacity) × 100
```

| RAID level | Physical capacity | Usable capacity | Efficiency |
| --- | ---: | ---: | ---: |
| RAID 0 | 12 | 12 | 100% |
| RAID 1 | 12 | 4 | 33.33% |
| RAID 5 | 12 | 8 | 66.67% |

### Reliability after one disk failure

| RAID level | Available | Recovery state |
| --- | --- | --- |
| RAID 0 | No | Unrecoverable |
| RAID 1 | Yes | Degraded |
| RAID 5 | Yes | Degraded |

The Performance & Reliability tab allows users to compare the RAID levels and simulate a disk failure to observe its effect on availability.

The operation counts describe the healthy write workload. The failure simulation demonstrates reliability separately.

### Measurement limitations

The performance model counts simulated disk operations.

It does not measure:

- Physical disk speed.
- Execution time.
- Hardware throughput.
- Actual disk latency.
- Hardware-level parallelism.
- Operating system caching.

The results demonstrate implementation overhead and storage trade-offs.

## 11. Standalone Execution

Individual RAID components can also be executed independently from the repository root.

### RAID 0 and RAID 1 interface

```powershell
python -m streamlit run RAID/raid01_ui.py --server.port 8503
```

### RAID 5 interface

```powershell
python -m streamlit run RAID/raid5_ui.py --server.port 8502
```

### Performance and reliability interface

```powershell
python -m streamlit run RAID/comparison_ui.py --server.port 8504
```

### Performance measurement script

```powershell
python -m RAID.performance
```

The performance script generates the comparison image `raid_performance.png`.

## 12. Automated Testing

### RAID 0 and RAID 1 tests

```powershell
python -m unittest discover -s tests -p "test_raid01.py" -v
```

These 14 tests cover:

- Drive reading and writing.
- Invalid block indexes.
- Failed drive access.
- Data striping.
- Logical read order.
- Storage capacity limits.
- Data mirroring.
- Degraded reads.
- Disk replacement.
- Mirror rebuilding.
- Complete disk failure.

### RAID 5 tests

```powershell
python -m unittest discover -s tests -p "test_raid5.py" -v
```

These 13 tests cover:

- Parity calculations.
- Data distribution.
- Partial stripes.
- Degraded reads.
- Disk replacement.
- Data reconstruction.
- Multiple disk failures.
- Input validation.
- Comparison charts.
- Compatibility with the original demonstration functions.

### Application integration tests

```powershell
python -m unittest discover -s tests -p "test_app.py" -v
```

The application tests verify Streamlit page loading and integrated RAID functionality.

### Run all project tests

```powershell
python -m unittest discover -s tests -v
```

The complete project test suite contains 38 automated tests, including 27 dedicated RAID tests.

## 13. RAID Comparison Summary

| Feature | RAID 0 | RAID 1 | RAID 5 |
| --- | --- | --- | --- |
| Minimum disks | 2 | 2 | 3 |
| Data striping | Yes | No | Yes |
| Mirroring | No | Yes | No |
| Distributed parity | No | No | Yes |
| Redundancy | No | Yes | Yes |
| Single-disk failure tolerance | No | Yes | Yes |
| Degraded operation | No | Yes | Yes |
| Data rebuilding | No | Yes | Yes |
| Storage efficiency | 100% | 1/N | (N-1)/N |

The efficiency formulas assume equal-sized disks and the project's full-mirroring RAID 1 implementation.

RAID 0 prioritizes storage utilization and low write overhead.

RAID 1 prioritizes redundancy and straightforward recovery.

RAID 5 provides a balance between storage utilization and single-disk failure tolerance, with additional parity processing.

## 14. Contributions

| Team member | Contribution |
| --- | --- |
| Abdulkader Jalal | Shared drive model, RAID 0, RAID 1, failure handling, mirror recovery, performance measurement, automated testing, interactive interfaces, final application integration and documentation |
| Elif Sena Akdogan | RAID 5 implementation, distributed parity, degraded reads, disk reconstruction, interactive RAID 5 interface, shared RAID backend support, comparison charts and automated testing |