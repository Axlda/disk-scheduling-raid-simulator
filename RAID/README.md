
# RAID 5 Simulator (Elif Sena)

## Overview

This project demonstrates how RAID 5 uses data striping
and distributed parity to protect data against a single
disk failure.

## Features

- Supports 3 to 8 disks
- Distributes data blocks across disks
- Calculates parity using XOR
- Simulates a single disk failure
- Recovers missing blocks using surviving disks
- Displays step-by-step XOR calculations
- Calculates usable storage capacity
- Provides an interactive Streamlit interface

## How RAID 5 Works

RAID 5 distributes data and parity across multiple disks.

Parity is calculated using XOR:

Parity = Data1 XOR Data2

If one disk fails, its missing blocks can be reconstructed
using the remaining blocks in each stripe.

RAID 5 requires at least 3 disks and tolerates
one disk failure.

## Capacity

For equal-sized disks:

Usable Capacity = (Number of Disks - 1) * Disk Capacity

Example:

3 disks * 100 GB = 300 GB raw capacity

Usable Capacity = 200 GB

## Running the Simulator

From the project root folder:

```powershell
.\.venv\Scripts\python.exe -m streamlit run RAID\raid5_ui.py --server.port 8502
```

Open http://localhost:8502

## Files

- raid5.py: RAID 5 logic, parity and recovery
- raid5_ui.py: Interactive Streamlit interface

## Limitations

This is an educational simulation using integer data
blocks, not a real disk storage system.

The implemented recovery supports one failed disk.
Two-disk failure recovery is not supported.
