# Developer Info
Useful info about how the graphs work for developers and advanced users.

## Hint Node Format
For graphing purposes, all hints are assigned an ID from one of the following 4 formats:
- `a_X_Y` - Archipleago Hint
- `c_X_Y` - Custom Hint
- `p_X` - Player Node
- `g_X` - Goal Node

`X` denotes the player ID, and `Y` denotes the location ID. Location IDs can be reused in different games, and shared among players playing the same game. The player ID and location ID together are necessary for correct referencing.

Important ID info:
- **Location ID** is tied to the game of the **finding** player.
- **Item ID** is tied to the game of the **receiving** player.
- A player ID and location ID together are enough to identify a hint that gives the item info.

Internally, graph nodes are merged to: `{X: [Y1, Y2, Y3]}`

Externally, graph nodes are exported as:
```json
{
    "a": {
        "X": {
            "Y1": {},
            "Y2": {},
            "Y3": {}
        }
    }
}
```

## Custom Hints
This is currently a beta feature to test custom hint grouping. The current hardcoded hints are [available here](https://github.com/kryogenxt/AP-Hint-Graph/blob/main/docs/hint_scanning.md#custom-hints).

Custom hints use strings for location IDs. Integer IDs are vanilla Archipelago locations.
- Most custom hints will use the same location and item name. <br> `"Custom Location"`
- Custom hints that want to use separate location and item names need to use an array. <br> `["Custom Location", "Custom Item"]`

In the raw hint graph, all hints together look like this:
```json
{"3": [12, 34, "Location 1"]}
{"4": [56, "g", ["Location 2", "Item 2"]]}
```

## Raw Hint Graph
Values are stored under the key `hint_graphs_{team}` and can be exported using [/export_raw](https://github.com/kryogenxt/AP-Hint-Graph/blob/main/docs/commands.md#export_raw) or [/watch_raw](https://github.com/kryogenxt/AP-Hint-Graph/blob/main/docs/commands.md#watch_raw).

Sample value from `hint_graphs_0`:
<details open>
<summary>Expand JSON</summary>

```json
{
    "2": [ # Hints from player ID 2
        [
            { "1": [83, 23735] }, # Sent hint locations in player 1's world
            { "2": [436, 7336, 577] } # Received hint locations in player 2's world
        ],
        [
            { "1": [45], "3": [262738], "4": [16777628] }, # Sent hints can be from multiple players
            { "2": [436, 7336, 7794] } # Received hints are always graphed to the same player
        ]
    ],
    "3": [ # Hints from player ID 3
        [
            { "2": [651] },
            { "3": [] } # Empty locations have no assigned hints and graph to empty players
        ],
        [
            { "1": [16777585, 61] },
            { "3": ["Surf"] } # Custom text location
        ],
        [
            { "3": ["Surf"] },
            { "3": ["g", 3861095, 24, 3861436, 22301] } # "g" denotes a goal node
        ]
    ],
    "5": [ # Hints from player ID 5
        [
            { "4": [332, 489] },
            { "5": [["Star Count", "Stars"]] } # Custom text location with item
        ],
        [
            { "5": [["Star Count", "Stars"]] },
            { "5": [7619, 390] }
        ]
    ]
}
```
</details>

- Graphs use the ID format mentioned in [Hint Node Format](#hint-node-format)
- Only player IDs with available hints will appear.
- Custom hints use text names to differentiate from vanilla Archipelago hints. See [custom hints](#custom-hints).
- A location of `"g"` is the end goal, or Go mode.
- An empty array `[]` denotes the sent hints don't unlock any received hints.

## Exported Hint Graph
This is the graph with plain names exported from [/export](https://github.com/kryogenxt/AP-Hint-Graph/blob/main/docs/commands.md#export) or [/watch](https://github.com/kryogenxt/AP-Hint-Graph/blob/main/docs/commands.md#watch).

Sample JSON graph: (Some sections were trimed for space.)

<details open>
<summary>Expand JSON</summary>

```json
{
    "Players": {
        "1": "Andrew",
        "2": "Danielle",
        "3": "Frank",
        "4": "Greg",
        "5": "Kaitlyn",
        "6": "Nathan",
        "7": "Peter",
        "8": "Zach"
    },
    "Goal Node": "Go mode",
    "Player Node": null,
    "a": {
        "2": {
            "3861961": {
                "next_hints": ["g_4", "a_4_1161", "a_4_1221", "a_4_1486"],
                "next_player": "4",
                "location": "Meteor Falls 1F - Old Couple John and Jay",
                "item": "HM03 Surf",
                "item_flags": 1
            }
        },
        "6": {
            "16777496": {
                "next_hints": ["p_2"],
                "next_player": "2",
                "location": "Hallownest_Seal-Mantis_Lords",
                "item": "Oran Berry",
                "item_flags": 0
            }
        },
        "7": {
            "16777585": {
                "next_hints": ["c_3_Surf"],
                "next_player": "3",
                "location": "Grub-Collector_1",
                "item": "HM03 Surf",
                "item_flags": 1
            },
            "16777861": {
                "next_hints": ["c_3_Surf"],
                "next_player": "3",
                "location": "Boss_Geo-Enraged_Guardian",
                "item": "Balance Badge",
                "item_flags": 1
            }
        },
        "8": {
            "3626100": {
                "next_hints": ["a_1_1578"],
                "next_player": "1",
                "location": "RR: Coins Amassed in a Maze",
                "item": "Rare Candy",
                "item_flags": 2
            }
        }
    }
    "g": {
        "4": {
            "next_hints": []
        }
    },
    "c": {
        "3": {
            "Surf": {
                "next_hints": ["a_3_3861036", "a_3_3861095", "a_3_3861424"],
                "location": "Surf",
                "item": "Surf",
                "item_flags": 0
            }
        }
    }
}
```
</details>

- Graphs use the ID format mentioned in [Hint Node Format](#hint-node-format)
- Missing sections are unused and can be safely ignored.
- `"Players"` reference the names of the player IDs.
  - Names can be safely changed, but *don't remove or change ID numbers*.
  - For your own group, any name is fine. (Real names, online names, name + game, etc.)
  - This can probably integrate with 3rd party services like Cheese Tracker that assign discord handles to game slots.
- `"Goal Node"` uses the UT default of `Go mode` when a player can goal. This can be safely changed.
- `"Player Node"` is the location of an empty player node for unassigned hints. Location info is blank by default but can be safely added. (Default just renders a graph with only the player name.)
- `"next_hints"` is used by most hints to determine which hint it's graphed to.
  - This can be changed if necessary, but do so with caution.
  - Removing nodes from this list is safe, but *adding nodes that don't exist in the JSON will throw errors.*
  - The goal nodes `"g"` can also use `"next_hints"` if your game has post-goal hints.
- `"next_player"` is just a clean reference to the ID of the player receiving the hint.
- `"item_flags"` is the flag used for vanilla Archipelago items.
  - For our sake, just know `1` is for progression items, and other numbers are not.
  - [View all item flags here](https://github.com/ArchipelagoMW/Archipelago/blob/main/docs/network%20protocol.md#NetworkItem).
  - Custom hints use flag `0` by default.
- *Removing hint nodes from any section is possible but should be done with caution.*
  - All references to that hint node must also be removed.
  - The external graphing scripts use NetworkX to assist in graph rendering.
    - Deleting the nodes in NetworkX (after import) is usually a safer option.
    - This also removes the references and avoids a bad lookup.
  - Another option is to flag the hint as `Avoid` within any Archipelago text client and re-export the graph.
    - Graph exports skip hints set to Found or Avoid by default.
    - Changing a hint status may need to use [/update_graph](https://github.com/kryogenxt/AP-Hint-Graph/blob/main/docs/commands.md#update_graph) to force the update before exporting.

## Modifying the Graph Scripts
For modifying the scripts, the most important things to remember are:
- Follow the [hint node format](#hint-node-format).
- Read up on [NetworkX](https://networkx.org/documentation/stable/reference/introduction.html) DiGraphs to manipulate nodes and edges before rendering.
- Read up on [PyGraphviz](https://pygraphviz.github.io/documentation/stable/index.html) to manipulate the final image rendering.
- Existing [scripts](https://github.com/kryogenxt/AP-Hint-Graph/tree/main/scripts) and [HintGraph.py](https://github.com/kryogenxt/AP-Hint-Graph/blob/main/HintGraph.py) may provide useful functions.

For simple changes of the nodes and edges in [create_graph.py](https://github.com/kryogenxt/AP-Hint-Graph/blob/main/scripts/create_graph.py), just edit `get_node_label(node)` or `get_edge_label(node)`. <br>
The default format is:
```py
def get_node_label(node) -> str:
    return """
    Item @ # ignored if no item exists
    Location # ignored if no location exists
    @ Finding_Player
    """

def get_edge_label(node) -> str:
    return "Item"
```
That format was chosen to be as clear as possible about the items being found or sent from goven locations without adding too much information. It's readable on small and large graphs.

The hint nodes store the following data if you want to add or remove any data from the nodes or edges:
```py
hint_nodes[node_id] = {
    "location": str, # optional for player node, otherwise required
    "finding_player": str,
    "receiving_player": str, # optional
    "item": str, # optional
    "item_flags": int # optional (bit flag)
}
```
