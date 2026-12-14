# RAID integration

The controls in `pages/raid_simulator.py` are placeholders. Agree on these suggested interfaces before connecting the buttons.

- Teammate 3 defines `Drive(capacity)` in `drive.py` with blocks and failure state. Use consistent block sizes and capacity units across levels.
- Each level exports `create_array(drives)`. Teammate 3 owns `raid0.py` and `raid1.py`. Teammate 4 owns `raid5.py`.
- Suggested array methods are `write(data)`, `read(block)`, `fail(index)`, `replace(index, drive)`, `rebuild(index)` and `status()`. Report unsupported actions explicitly.
- Return disk states, block layout, parity locations where applicable, usable capacity, availability and recovery state from `status()`. Keep the array in Streamlit session state and discard it on reset.
- Teammate 4 adds `plot_comparison(results)` in `plots.py` returning a Matplotlib figure. Document measurement units before comparing levels.
