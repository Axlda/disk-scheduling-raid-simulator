# Disk Scheduling and RAID Simulator

CS307 Operating Systems group project. Use the Python and Streamlit app to inspect a disk head path or compare schedulers on the same queue. Matplotlib draws the paths and movement totals. The RAID page previews the controls for the next phase.

## Run on Windows

From the repository root in PowerShell, set up a Python 3.10+ environment once.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Start the app and open the local URL printed in the terminal.

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

With the environment activated, use `python -m streamlit run app.py`. Press Ctrl+C to stop the server. Run the algorithm and Streamlit tests from the same folder.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## Project map and ownership

| Location | Purpose |
| --- | --- |
| `app.py`, `pages/` | Native navigation, simulator, comparisons and RAID controls |
| `disk_scheduling/algorithms/` | One module per scheduler |
| `disk_scheduling/runner.py`, `compare.py` | Registry, validation, results, metrics and movement steps |
| `disk_scheduling/ui.py`, `plots.py`, `workloads.py` | Shared inputs and details, charts and presets |
| `RAID/` | Drive, array and chart placeholders |
| `tests/` | Manual paths, paper examples, metrics and page checks |

- **Teammate 1** completed FCFS, SSTF, SCAN, C-SCAN, the shared runner, navigation and comparison tools.
- **Teammate 2** reviews the existing IFCFS implementation, completes Elnaas & Sullabi (2024) and ODSA, verifies papers, adds research presets and extends experiment charts. IFCFS runs but remains unverified.
- **Teammate 3** implements drives, RAID 0 and 1, failure handling and mirror recovery.
- **Teammate 4** implements RAID 5, parity, degraded reads, reconstruction and RAID charts. See the [RAID interface](RAID/README.md). All RAID actions are disabled.

## Scheduling contract

```python
def schedule(requests, start_head, *, max_track, direction):
    # Return two independent lists when ready.
    raise NotImplementedError("Implementation pending")
```

Use integer cylinders from 0 through `max_track` inclusive. Direction is `"up"` or `"down"`. Return `(service_order, head_path)`. Preserve the input and include each request once, even duplicates and zero-distance services. Start the path at the initial head and add one entry per service plus any required unrequested boundaries. An empty queue returns `([], [start_head])`.

FCFS follows arrival order. SSTF recalculates distances each step and resolves ties by arrival order. SCAN and C-SCAN serve requests at the head first. When work remains behind the sweep, SCAN goes to the physical edge and reverses. C-SCAN counts the full trip to the other edge and continues in the original direction. Both stop at the last service. A wrap landing on a request counts as one step with both events.

Complete an existing placeholder in place. For a new algorithm import its module and add its function to `ALGORITHMS` in `runner.py`. Keep UI and plotting imports out of schedulers. Update tests when replacing a placeholder.

```python
from disk_scheduling.runner import run

result = run("C-SCAN", [2, 7, 3], 5, max_track=10, direction="up")
# Head path [5, 7, 10, 0, 2, 3], total 18, average 6
```

Both pages use `run`. It validates the workload, gives each scheduler a fresh queue and returns a result with `name`, `service_order`, `head_path`, `total` and `average`. A pending implementation returns `None` through the runner and is excluded from charts and rankings.

## Comparisons and reports

Choose a preset comparison or select at least two algorithms under Custom. Select a baseline and enter a queue or load a preset. Run Comparison uses the current inputs for every algorithm. Inspect the chart and expand each algorithm for step calculations. Download CSV saves the metrics table.

Total movement sums absolute distances between consecutive path entries. Average movement divides by the request count, with zero for an empty queue. Improvement is `100 * (baseline - proposed) / baseline`. Negative values appear as increases. A zero baseline gives N/A. If the chosen baseline is pending, the page identifies the first completed run as the fallback.

To add a preset, copy the Mishra entry in `disk_scheduling/workloads.py` under a unique name. Supply a source URL, requests, start_head, max_track and direction. Use an empty expected dictionary until verified, then map algorithm names to expected averages in cylinders per request. Expected values are reference data only. Add a regression test for each verified example.

## Checking the ODSA paper

[Bhoi, Panda and Faruk (2012), sections 1.2 and 3.1–3.3](https://research.ijcaonline.org/volume40/number11/pxc3877329.pdf) use a fixed queue of equal-priority requests. The tests in `tests/test_scheduling.py` contain the three queues in publication order. To repeat them interactively, use Custom with the four default algorithms, maximum cylinder 180 and the corresponding settings below.

| Case | Start | Direction | FCFS (FIFO) | SSTF | SCAN | C-SCAN |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| 1 | 45 | up | 48 | 35.625 | 38.125 | 42.5 |
| 2 | 66 | down | 38.875 | 19.5 | 22.75 | 43.875 |
| 3 | 125 | down | 35.375 | 29.375 | 35.625 | 40.625 |

All twelve computed averages match the published numbers. The tests cover these four schedulers only. Teammate 2 owns the shared paper presets and independent verification.

- The case descriptions omit direction. Figures 5–6, 13–14 and 21–22 show the sweeps above. Full wrap travel reproduces C-SCAN. The paper gives no SSTF tie rule.
- The paper calls these numbers average seek time. It supplies no conversion from cylinder distance to elapsed seek time. The app reports cylinders per request and makes no transfer-time claim.
- Case 3 refers to Table 3, printed as Table 1. For ODSA review, section 2.1's direction wording conflicts with the order shown in the flowchart and example. Figure 1's loop accesses request n+1 on its final iteration. Resolve both before implementation.
