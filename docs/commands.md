# AP Hint Graph Commands
Note: Because AP Hint Graph uses Universal Tracker, all UT commands are available as well.

## Gui Commands
### /scan_hints depth_search=2 max_search=1000 
- See the [hint scan doc](https://github.com/kryogenxt/AP-Hint-Graph/blob/main/docs/hint_scanning.md) for more info.

### /scan_all depth_search=2 max_search=1000
- Same arguments as `/scan_hints`
- Scans all items regardless of status.

### /set_progression [status] 
- Toggle progression only scans for hints. Optionally force enable/disable.
- See the [hint scan doc](https://github.com/kryogenxt/AP-Hint-Graph/blob/main/docs/hint_scanning.md#progression-only-default-true) for more info.

### /set_priority [status] 
- Toggle priority only scans for hints. Optionally force enable/disable.
- See the [hint scan doc](https://github.com/kryogenxt/AP-Hint-Graph/blob/main/docs/hint_scanning.md#priority-only-default-false) for more info.

### /hg_version [all]
- Prints the version of AP Hint Graph.
- Specify "all" to additionally print versions for Universal Tracker, Archipelago, and Python.

### /hg_hints [arg1] [arg2]
- Print a list of sent hints for your progression and priority items.
- Uses default progression or priority status. See the [hint scan doc](https://github.com/kryogenxt/AP-Hint-Graph/blob/main/docs/hint_scanning.md#progression-only-default-true) for more info on progression & priority status.
- Specify "progression", "priority", or "all" to override.

### /hg_folder
- Print the default hint_graph folder. (It's created if it doesn't exist.)

### /hg_open 
- Open the hint_graph folder in your system's file explorer. 

### /update_graph 
- Update your graph from the server.
- Graphs always update after a player's hint scan, but this forces a change if a hint status changes.

### /clear_graph 
- Clear your graph from the server.
- Also happens if you run a hint scan with 0 available hints.

### /custom 
- Toggle preset custom hints. Custom hints are configurable hint groups to graph common item pairs together.
- This is a WIP feature for visual graph cleanup.
- See the [hint scan doc](https://github.com/kryogenxt/AP-Hint-Graph/blob/main/docs/hint_scanning.md#custom-hints) for more info.

### /cancel_scan 
- Cancel an ongoing scan.

### /export json_file 
- Export hint graph as a JSON file with plain names. 

### /export_raw json_file 
- Export raw hint graph as a JSON file with Archipelago IDs for debugging. 

### /watch [json_file] 
- Export hint graph as a JSON file with plain names on each update.
- Specify no file to disable watching. 

### /watch_raw [json_file] 
- Export raw hint graph as a JSON file with Archipelago IDs for debugging on each update. 

### /debug 
- Toggle debug text.
- Currently just lets you see which player sent a graph update.

### /verbose 
- Toggle verbose scan output.
- Default only prints items with found locations.
