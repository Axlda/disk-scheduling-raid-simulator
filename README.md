# Disk Scheduling and RAID Simulator

A Python project for CS307 Operating Systems that simulates HDD scheduling and compares RAID configurations.

- **Disk scheduling:** Compares FCFS, SSTF, SCAN, and C-SCAN with three research-based methods: IFCFS, Elnaas & Sullabi’s 2024 algorithm, and V(R). Each scheduler runs on the same workloads to compare request order, head paths, and total head movement.
- **RAID simulation:** Models RAID 0, RAID 1, and RAID 5 to compare usable capacity, simulated read/write performance, and behavior during disk failure and recovery.

The project includes the simulator, comparison charts, and a report explaining the results.
