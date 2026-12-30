# Creating Graphs
Anyone from the same multiworld will export the same graph. It doesn't matter which player does it. All that matters is that hint scans are up-to-date, although hints flagged as Found or Avoid are automatically removed.

I had issues adding PyGraphviz to the apworld, so visual rendering is done using external scripts for now. A few scripts are included to make this easier.

All bundled scripts are exported to the [default hint_graph folder](https://github.com/kryogenxt/AP-Hint-Graph/blob/main/docs/commands.md#hg_folder) on startup. Simply run `/hg_open` to open said folder.

Existing scripts will not be overwritten on start. **You're free to modify any scripts as needed or create your own**.
For advanced users, you can also copy the graph class from [HintGraph.py](https://github.com/kryogenxt/AP-Hint-Graph/blob/main/HintGraph.py) for extra helper functions.

## Requirements
1. A general understanding of running CLI commands.
2. [NetworkX](https://pypi.org/project/networkx/)
3. [PyGraphviz](https://pypi.org/project/pygraphviz/)

*The instructions for the bundled Python scripts are designed for NetworkX and PyGraphviz. You're free to use different libraries, but you'll need to manage them yourself.

## Making the graph
1. Export the graph from within the apworld using `/export some_name.json` or `/watch some_name.json`. (Replace with your desired filename.)
2. Locate the desired script. I'll be using `create_graph.py` but other scripts should work similarly.
3. Pass the graph into the script in terminal using `python create_graph.py some_name.json -o some_name.png` (Replace with your desired filename.)
4. If any filenames aren't recognized, be sure to include the full file path. `python "C:\Downloads\create_graph.py" "C:\folder\some_name.json" -o "/tmp/some_name.png"`

## Additonal Options
- `create_graph_colors.py` is the same script with some colors set instead of the default white background.
- Use `-h` for the full help menu
- Use `-t` to set an optional graph title
- Use `-p`, `-r`, or `-c` to remove nodes you don't want to render. (Optional, but can be useful to clean up larger graphs.)

## (Optional) Modifying the Graph JSON
*For simple graphing, modifying this file is not necessary.*

Sample JSON graph: (Some empty sections may not appear. This is normal.)
```json
{
    "Players": {
        "1": "Andrew",
        "2": "Danielle",
    },
    "Goal Node": "Go mode",
    "Player Node": null,
    "a": {
        "1": {
            "412": {
                "next_hints": ["g_2"],
                "next_player": "2",
                "location": "Canyon Merchant",
                "item": "Simple Key",
                "item_flags": 1
            }
        }
    },
    "c": {},
    "g": {
        "2": {
            "next_hints": []
        }
    }
}
```
- `"Players"`
  - These are the names belonging to the player ID. **Do not change the ID numbers.**
  - Names can be changed to anything. (Social media profile, game name, etc.)
- `"Goal Node"`
  - The goal node is what Universal Tracker says the hints are able to unlock.
  - `Go mode` is the term UT uses, but can be changed if desired.
- `"Player Node"`
  - The player node is for hints without assigned locations.
  - By default this only renders a player's name, but a location name can be set if desired.
- `"g"`
  - Player goals.
  - Only modify `"next_hints"` to set any hints as post-goal for that player.

Avoid making any changes outside of those sections. If you make any mistakes, just re-export the graph.

For developers and advanced users, [see here](https://github.com/kryogenxt/AP-Hint-Graph/blob/main/docs/developer_info.md#exported-hint-graph) for additional graph information, or [see here](https://github.com/kryogenxt/AP-Hint-Graph/blob/main/docs/developer_info.md#modifying-the-graph-scripts) for help on modifying the graph scripts.
