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
- Automatically disabled when running from CLI.

### /update_graph 
- Update your graph from the server.
- Graphs always update after a player's hint scan, but this forces a change if a hint status changes.

### /clear_graph 
- Clear your graph from the server.
- Also happens if you run a hint scan with 0 available hints.

### /custom 
- Test the [preset custom hints](https://github.com/kryogenxt/AP-Hint-Graph/blob/main/docs/hint_scanning.md#custom-hints).

### /cancel_scan 
- Cancel an ongoing scan.

### /export json_file 
- Export hint graph as a JSON file with plain names. 

### /export_raw json_file 
- Export raw hint graph as a JSON file with Archipelago IDs.
- _Raw Archipelago IDs should only be used for developers_.

### /watch [json_file] 
- Export hint graph as a JSON file with plain names on each update.
- Specify no file to disable watching.

### /watch_raw [json_file] 
- Export raw hint graph as a JSON file with Archipelago IDs on each update.
- _Raw Archipelago IDs should only be used for developers_.

### /debug 
- Toggle debug text.
- Currently just lets you see which player sent a graph update.

### /verbose 
- Toggle verbose scan output.
- Default only prints items with found locations.

## CLI Commands
Note: The export and scan commands are designed to be "single run" and exit afterward. Run the GUI commands after startup if you want to run multiple scans or exports.

*`/watch` will run continuous exports and avoid the automatic exit.

### --scan
- Run a single scan with [default settings](https://github.com/kryogenxt/AP-Hint-Graph/blob/main/docs/hint_scanning.md#scan-settings).

### --scan-depth DEPTH
- Run a single scan up to this search depth.

### --scan-max MAX_ITEMS
- Run a single scan up to this number of hint combinations.

### --progression
- Toggle scanning only for progression hints.

### --priority
- Toggle scanning only for priority hints.

### --all
- Enable scanning for all hints.

### --export FILE
- Export hint graph as a JSON file with plain names.
- Exits after finishing.
- If a scan was specified, the export will run after the scan.

### --export-raw FILE
- Export raw hint graph as a JSON file with Archipelago IDs.
- _Raw Archipelago IDs should only be used for developers_.
- Exits after finishing.
- If a scan was specified, the export will run after the scan.

### --watch FILE
- Watch the hint graph and export updates to a JSON file.
- Prevents `--scan` or `--export` from exiting after finishing.

### --watch-raw FILE
- Watch the raw hint graph ids and export updates to a JSON file.
- _Raw Archipelago IDs should only be used for developers_.
- Prevents `--scan` or `--export-raw` from exiting after finishing.

### --custom
- Test the [preset custom hints](https://github.com/kryogenxt/AP-Hint-Graph/blob/main/docs/hint_scanning.md#custom-hints).

### --debug
- Enable debug text. (Currently just lets you see which player sent a graph update.)

### --verbose
- Enable verbose scan output.






