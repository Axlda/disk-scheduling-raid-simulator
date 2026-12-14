# RAID Simulator

This part of the CS307 Operating Systems project demonstrates how RAID arrays distribute data and respond to drive failures. RAID 0 and RAID 1 share a Python drive model. RAID 5 has a standalone Streamlit demo for parity, disk failure, and recovery. The RAID page in the main application still previews the controls.

## Files

| File | Purpose |
| --- | --- |
| `drive.py` | Shared block storage and drive failure simulation for RAID 0 and RAID 1 |
| `raid0.py` | Data striping and array failure handling |
| `raid1.py` | Data mirroring, drive replacement, and rebuild |
| `raid5.py` | RAID 5 stripe layout, rotating XOR parity, and single-disk reconstruction |
| `raid5_ui.py` | Standalone Streamlit demo for RAID 5 |
| `plots.py` | Placeholder for the RAID comparison charts |

## Shared drive model

`Drive(capacity)` creates a drive with that many block slots. Slots are indexed from `0` and store integers. An empty slot contains `None`, so `0` can be stored as data.

- `drive.write(index, value)` stores an integer in a slot.
- `drive.read(index)` returns the value in a slot.
- `drive.fail()` marks the drive as failed. A failed drive raises `RuntimeError` on reads and writes.

## RAID 0 and RAID 1

Both levels expose `create_array(drives)` and require at least two drives. Array block indexes and drive indexes start at `0`.

| Method | Behavior |
| --- | --- |
| `write(data)` | Appends a list of integer blocks to the array. |
| `read(block)` | Reads a logical block. An unwritten block returns `None`. |
| `fail(index)` | Simulates a failure on the selected drive. |
| `status()` | Reports capacity, availability, recovery state, and drive layouts. |
| `replace(index, drive)` | Installs an empty replacement drive in RAID 1. |
| `rebuild(index)` | Copies data from a surviving mirror to the RAID 1 replacement. |

**RAID 0** stripes consecutive blocks across drives. Usable capacity is the capacity of the smallest drive multiplied by the number of drives. A single drive failure makes the array unavailable. Replacement and rebuild are unsupported.

**RAID 1** writes a copy of each block to each active mirror. Usable capacity is the capacity of the smallest drive. The array can read and write while at least one active mirror survives. A replacement becomes active after its rebuild finishes.

### Run the RAID 0 and RAID 1 demo

From the repository root, run `python` in the terminal, then paste this at the `>>>` prompt:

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
print(raid1.read(1))  # 20, from the surviving mirror

replacement = Drive(2)
raid1.replace(0, replacement)
raid1.rebuild(0)
print(replacement.blocks)  # [10, 20]

raid1.fail(1)
print(raid1.read(1))  # 20, from the rebuilt drive
```

Type `exit()` to return to the terminal.

## RAID 5

The RAID 5 demo stripes data across at least three drives and rotates the parity block between drives. Select a drive to fail and the demo reconstructs its missing blocks by applying XOR to the surviving blocks in each stripe. For equal-sized drives, usable capacity is `(number of drives - 1) × capacity per drive`.

### Run the RAID 5 demo

With the project dependencies installed, run this from the repository root in PowerShell:

```powershell
.\.venv\Scripts\python.exe -m streamlit run RAID/raid5_ui.py --server.port 8502
```

Open the URL shown in the terminal. Enter some integer blocks, choose a disk to fail, and check the reconstructed blocks. Port `8502` lets the demo run alongside the main app.

The RAID 5 demo currently uses `create_raid5(data, disk_count)` and `recover_disk(rows, failed_disk)`. Adapting it to the shared `Drive` model and `create_array(drives)` interface is still pending, along with connecting the RAID levels to the main app and adding comparison charts.


=======
## Tests

Run the existing app and scheduling tests from the repository root:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Use the demos above to verify RAID 0 striping and failure, RAID 1 mirror rebuild, and RAID 5 single-disk recovery.

