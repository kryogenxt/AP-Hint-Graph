# AP Hint Graph
An Archipelago utility for graphing player hint chains using Universal Tracker.

If a hint you've received is locked behind a location that needs an item from a hint you've sent out, AP Hint Graph will graph it for you.

If multiple players use this to graph their hints, you can create hint chains for the whole group.

## Requirements
1. [Archipelago](https://github.com/ArchipelagoMW/Archipelago) version 0.6.2 or greater.
2. [Universal Tracker](https://github.com/FarisTheAncient/Archipelago/releases?q=Tracker) version 0.3.4 or greater.

## Setup
1. Install Archipelago and Universal Tracker.
2. [Set up Universal Tracker](https://github.com/FarisTheAncient/Archipelago/blob/tracker/worlds/tracker/docs/setup.md) and make sure the tracker is working for your game. If Universal Tracker isn't working, then the hint graph will also not work.
3. Install the latest `hint_graph.apworld` from Releases.
4. Run `/scan_hints` or `/scan_all` to scan your hints and submit the graph to other players.

## Credits
- [Universal Tracker](https://github.com/FarisTheAncient/Archipelago)
  - Its tracking logic is the basis for hint graphing being possible. A few functions were directly copied that could not be referenced externally.
- [Slow Release Client](https://github.com/gjgfuj/AP-SlowRelease)
- [Archipelago Visual Tracker](https://github.com/Wakamu/Archipelago)
  - Both APworlds were used as a reference to get started integrating with Universal Tracker.
- [CompactJSONEncoder.py](https://gist.github.com/jannismain/e96666ca4f059c3e5bc28abb711b5c92)
  - Modified this custom JSON encoder to allow cleaner file exports.
- [NetworkX](https://github.com/networkx/networkx) 
  - Bundled to make graphing easier.
