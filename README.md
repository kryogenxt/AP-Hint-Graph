# AP Hint Graph
An Archipelago utility for graphing player hint chains using Universal Tracker.

If a hint you've received is unobtainable, and needs an item from a hint you've sent out, AP Hint Graph will graph it for you.
If multiple players use this to graph their hints, the hints will be automatically group together and show the hint sequences.

<details>
<summary>Single Graph Example</summary>
<img width="911" height="152" alt="Single Graph Example" src="https://github.com/user-attachments/assets/96c98ef0-6c7a-48b5-a726-9c65b6e2f350" />
</details>

<details>
<summary>Multiworld Graph Example</summary>
<img width="2878" height="1484" alt="Multiworld Graph Example" src="https://github.com/user-attachments/assets/34506b62-baf4-4d0a-868c-cb6a2c571a2b" />  
</details>

## Requirements
1. [Archipelago](https://github.com/ArchipelagoMW/Archipelago/releases) version 0.6.2 or greater.
2. [Universal Tracker](https://github.com/FarisTheAncient/Archipelago/releases?q=Tracker) version 0.3.4 or greater.
3. (Optional) [NetworkX](https://pypi.org/project/networkx/) (used for graph rendering)
4. (Optional) [PyGraphviz](https://pypi.org/project/pygraphviz/) (used for graph rendering)

## Setup
1. Install Archipelago.
2. Install and set up Universal Tracker.
3. Install the latest `hint_graph.apworld` from [Releases](https://github.com/kryogenxt/AP-Hint-Graph/releases).
4. [See here](https://github.com/kryogenxt/AP-Hint-Graph/blob/main/docs/setup.md) for full setup and game support help.

## Usage
- Run `/scan_hints` or `/scan_all` to scan your hints.
- Run `/export [file]` to export the graph as a JSON for external scripts or creating a graph image.
- For more info, see:
  - [Command Help](https://github.com/kryogenxt/AP-Hint-Graph/blob/main/docs/commands.md)
  - [Hint Scan Help](https://github.com/kryogenxt/AP-Hint-Graph/blob/main/docs/hint_scanning.md)
  - [Creating Graphs](https://github.com/kryogenxt/AP-Hint-Graph/blob/main/docs/creating_graphs.md)
  - [Developer Info](https://github.com/kryogenxt/AP-Hint-Graph/blob/main/docs/developer_info.md)

## Credits
- [Universal Tracker](https://github.com/FarisTheAncient/Archipelago)
  - Its tracking logic is the basis for hint graphing being possible. A few functions were modified or copied that could not be referenced externally.
- [Slow Release Client](https://github.com/gjgfuj/AP-SlowRelease)
- [Archipelago Visual Tracker](https://github.com/Wakamu/Archipelago)
  - Both APworlds were used as a reference to get started integrating with Universal Tracker.
- [CompactJSONEncoder.py](https://gist.github.com/jannismain/e96666ca4f059c3e5bc28abb711b5c92)
  - Modified this custom JSON encoder to allow cleaner file exports.
- [NetworkX](https://github.com/networkx/networkx) 
  - Bundled to make graphing easier.
