# Hint Graph Setup

1. Install [Archipelago](https://github.com/ArchipelagoMW/Archipelago/releases) version 0.6.2 or greater.
2. Install [Universal Tracker](https://github.com/FarisTheAncient/Archipelago/releases?q=Tracker) version 0.3.4 or greater.
3. [Set up and configure](https://github.com/FarisTheAncient/Archipelago/blob/tracker/worlds/tracker/docs/setup.md) Universal Tracker.
4. Make sure the tracker is working for your game. _If Universal Tracker isn't working, then AP Hint Graph will also not work._ (See below for support.)
5. Install the latest `hint_graph.apworld` from [Releases](https://github.com/kryogenxt/AP-Hint-Graph/releases). The apworld should be in the same folder as `tracker.apworld`.
6. (Optional) If you want to render the hint graphs as a PNG (or .gv), install [NetworkX](https://pypi.org/project/networkx/). Follow the instructions for your OS and Python version.
7. (Optional) Install [PyGraphviz](https://pypi.org/project/pygraphviz/). This is also used for graph rendering.

## Game Support
- Accurate hint scanning requires proper Universal Tracker Support.
- [A few games do state explicit support for UT.](https://archipelago.miraheze.org/wiki/Category:Implementations_with_dedicated_Universal_Tracker_support)
- Most games *should* generally work out of the box, but a few games may need extra support or [YAML configuration](https://archipelago.miraheze.org/wiki/Universal_Tracker).
- If a game doesn't work properly, check the UT Github or preferably the [UT discord channel](https://discord.com/channels/731205301247803413/1367270230635839539) for support. (Do not bother world devs for support with 3rd party trackers.)
