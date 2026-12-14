# RAID Simulator

This part of the CS307 Operating Systems project simulates how RAID arrays store data and respond to drive failures. RAID 0 and RAID 1 are implemented and can be used directly from Python. The Streamlit RAID page is currently a preview with disabled controls.

## Files

| File | Purpose |
| --- | --- |
| `drive.py` | Shared drive model with block storage and simulated failures |
| `raid0.py` | Striping across drives and failure handling |
| `raid1.py` | Mirroring, degraded operation, and drive replacement and rebuild |
| `raid5.py` | RAID 5 parity and recovery, owned by Elif |
| `plots.py` | RAID comparison charts, owned by Elif |

## Shared drive model

`Drive(capacity)` creates a drive with that many block slots. Capacity is measured in blocks. Blocks are indexed from `0` and store integers. An empty block is `None`, so `0` is valid data.

- `drive.write(index, value)` stores a value in a block.
- `drive.read(index)` returns the value in a block.
- `drive.fail()` marks the drive as failed. Reads and writes then raise `RuntimeError`.

## Array interface

Both implemented levels expose `create_array(drives)` and require at least two drives. Logical block indexes and drive indexes start at `0`.

| Method | Behavior |
| --- | --- |
| `write(data)` | Appends a list of integer blocks to the array. |
| `read(block)` | Reads one logical block. An unwritten block returns `None`. |
| `fail(index)` | Simulates failure of the drive at that index. |
| `replace(index, drive)` | Installs an empty replacement drive in RAID 1. |
| `rebuild(index)` | Copies the surviving mirror’s data to the RAID 1 replacement. |
| `status()` | Reports usable capacity, availability, recovery state, and each drive’s block layout. |

**RAID 0** distributes consecutive blocks across drives. Its usable capacity is the smallest drive’s capacity multiplied by the number of drives. A single drive failure makes the array unavailable. Replacement and rebuild are unsupported.

**RAID 1** stores the same data on each working mirror. Its usable capacity is the capacity of the smallest drive. The array can still read and write as long as one mirror survives. A replacement joins the mirror once its rebuild finishes.

## Quick demo

From the repository root, run:

```powershell
python
```

At the `>>>` prompt, paste:

```python
from RAID.drive import Drive
from RAID.raid0 import create_array as create_raid0
from RAID.raid1 import create_array as create_raid1

raid0 = create_raid0([Drive(2), Drive(2)])
raid0.write([10, 20, 30, 40])
print([drive.blocks for drive in raid0.drives])  # [[10, 30], [20, 40]]

raid0.fail(0)
print(raid0.status()["available"])  # False

raid1 = create_raid1([Drive(2), Drive(2)])
raid1.write([10, 20])
raid1.fail(0)
print(raid1.read(1))  # 20, read from the surviving mirror

replacement = Drive(2)
raid1.replace(0, replacement)
raid1.rebuild(0)
print(replacement.blocks)  # [10, 20]

raid1.fail(1)
print(raid1.read(1))  # 20, read from the rebuilt drive
```

Type `exit()` to return to the terminal.

## Project tests

With the project dependencies installed, run the existing app and scheduling tests from the repository root:

```powershell
python -m unittest discover -s tests -v
```

Use the quick demo above to check RAID 0 striping and failure behavior, and RAID 1 reads and rebuild.

## RAID 5 and charts

RAID 5 integration will use the shared drive model and the common `create_array(drives)` entry point. The comparison charts will use `plot_comparison(results)` to return a Matplotlib figure.

## RAID 5 Prototype

The RAID 5 simulator currently supports:
- Data striping and rotating XOR parity
- Single-disk failure simulation
- Recovery of missing blocks
- Interactive Streamlit interface
- Usable capacity calculation

Files:
- `raid5.py`: RAID 5 simulation logic
- `raid5_ui.py`: Standalone Streamlit interface

Run the RAID 5 simulator from the project root:

```powershell
.\.venv\Scripts\python.exe -m streamlit run RAID\raid5_ui.py --server.port 8502
```

Note: The standalone simulator still needs integration with the shared RAID interface and main application.