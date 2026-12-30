#! /usr/bin/env python3

import json
import networkx as nx
import pygraphviz as pgv
import sys


hint_nodes = {}
only_progression = False
remove_player_nodes = False
remove_custom_nodes = False


class Graph(nx.DiGraph):
    """ Subclass of NetworkX DiGraph with a few helper functions. """
    
    def add_edge(self, node1, node2) -> None:
        if node1 != node2:
            super().add_edge(node1, node2)

    def copy_edges_from_graph(self, graph: nx.DiGraph) -> None:
        for node1, node2 in graph.edges():
            self.add_edge(node1, node2)

    def remove_node_between_nodes(self, node) -> None:
        """ Remove a node, and reassign edges between all parent and child nodes. """

        for parent_node in self.predecessors(node):
            for child_node in self.successors(node):
                self.add_edge(parent_node, child_node)
        self.remove_node(node)


def create_graph(hints: dict) -> Graph:
    global hint_nodes
    temp_graph = Graph()
    
    for p_id, p_name in hints["Players"].items():
        temp_graph.add_node(f"p_{p_id}")
        temp_graph.add_node(f"g_{p_id}")

        hint_nodes[f"p_{p_id}"] = {
            "location": hints.get("Player Node", None),
            "finding_player": p_name
        }
        
        hint_nodes[f"g_{p_id}"] = {
            "location": hints.get("Goal Node", "Go mode"),
            "finding_player": p_name
        }
    
    for hint_type in ("a", "c"):
        for p_id, locations in hints.get(hint_type, {}).items():
            for l_id, l_data in locations.items():
                node_id = f"{hint_type}_{p_id}_{l_id}"
                hint_nodes[node_id] = {
                    "location": l_data["location"],
                    "finding_player": hints["Players"][p_id],
                    "item": l_data.get("item", ""),
                    "item_flags": l_data.get("item_flags", 0)
                }
                
                receiving_player = l_data.get("next_player")
                if receiving_player:
                    hint_nodes[node_id]["receiving_player"] = hints["Players"][receiving_player]
                
                for child_node in l_data.get("next_hints", []):
                    temp_graph.add_edge(node_id, child_node)

    # assign post-goal nodes, if any
    for p_id, node_data in hints.get("g", {}).items(): 
        goal_node = f"g_{p_id}"
        for child_node in node_data.get("next_hints", []):
            if temp_graph.has_node(child_node):
                temp_graph.add_edge(goal_node, child_node)

    for node_id in list(temp_graph.nodes()):
        node_type = node_id[0]
        if node_type == 'a' and only_progression and hint_nodes[node_id].get("item_flags", 0) & 1 != 1:
            temp_graph.remove_node_between_nodes(node_id)
        elif node_type == 'p' and remove_player_nodes:
            temp_graph.remove_node(node_id)
        elif node_type == 'c' and remove_custom_nodes:
            temp_graph.remove_node_between_nodes(node_id)
    
    return temp_graph


def load_hints(json_files: list[str]) -> Graph:
    """ Load hints from the JSON file into a graph. """
    
    graph_cleaned = Graph()
    
    for json_file in json_files:
        try:
            with open(json_file, "r") as f:
                hints = json.load(f)
                temp_graph = create_graph(hints)
                graph_cleaned.copy_edges_from_graph(temp_graph)

        except Exception as e:
            print("Failed to read", json_file)
            print("Did you use the correct JSON? Please use the JSON from '/export' or '/watch'")
            print()
            raise

    return graph_cleaned


def get_node_label(node) -> str:
    """ Get node label for pygraphviz. (Used for location info.) """
    
    label = ""
    item = hint_nodes[node].get("item")
    location = hint_nodes[node]["location"]
    finding_player = hint_nodes[node]["finding_player"]
    
    if item and item != location:
        # receiving_player = hint_nodes[node].get("receiving_player")
        # if receiving_player:
        #     label += f"{receiving_player}'s "
        
        label += f"{item} @\n"
    
    if location is not None:
        label += f"{location}\n"
        
    return label + f"@ {finding_player}"


def get_edge_label(node) -> str:
    """ Get edge label for pygraphviz. (Used for item info.) """
    
    label = ""
    item = hint_nodes[node].get("item")
    receiving_player = hint_nodes[node].get("receiving_player")

    if node[0] == "g":
        label = "Post goal"
    
    elif item:
        # if receiving_player:
        #     label = f"{receiving_player}'s "
        
        label += item
    
    return label


def convert_graph_nx_to_pgv(nx_graph: nx.DiGraph, *args, **kwargs) -> pgv.AGraph:
    """ Convert NetworkX graph into Pygraphviz graph. """
    
    if kwargs.get("name") is None:
        kwargs["name"] = kwargs.get("label")
    
    pgv_graph = pgv.AGraph(directed=True, rankdir="LR", *args, **kwargs)
    
    # Graph color examples, modify as needed.
    COLOR_DARK_GRAY = "#212529"
    COLOR_LIGHT_GRAY = "#CCCCCC"
    COLOR_WHITE = "#DEE2E6"
    COLOR_RED = "#DC3545"
    COLOR_GREEN = "#009900"
    COLOR_BLUE = "#34A1E9"
    COLOR_PURPLE = "#994499"

    pgv_graph.graph_attr["bgcolor"] = COLOR_DARK_GRAY
    pgv_graph.graph_attr["fontcolor"] = COLOR_WHITE

    # pgv_graph.node_attr["bgcolor"] = COLOR_DARK_GRAY
    pgv_graph.node_attr["style"] = "filled"
    pgv_graph.node_attr["fillcolor"] = COLOR_LIGHT_GRAY
    
    pgv_graph.edge_attr["color"] = COLOR_WHITE
    pgv_graph.edge_attr["fontcolor"] = COLOR_WHITE

    # Used to allow nodes to append the style without overriding it.
    node_style = pgv_graph.node_attr.get("style", "").split(",")

    # Pick node color and shape based on hint type.
    for node in nx_graph.nodes():
        # for specific player colors instead, get the player ID or name using:
        # player_id = node.split("_")[1]
        # player_name = hint_nodes[node]["finding_player"]
        
        if node[0] == 'a':
            if hint_nodes[node].get("item_flags", 0) & 1 == 1:
                node_args = {"shape": "ellipse"}
            else:
                node_args = {"shape": "ellipse", "fontcolor": COLOR_BLUE}
        elif node[0] == 'c':
            node_args = {"shape": "box", "fontcolor": COLOR_GREEN}
        elif node[0] == 'g':
            node_args = {"shape": "box", "fontcolor": COLOR_RED, "style": ",".join(node_style + ["rounded"])}
        else:
            node_args = {"shape": "box", "fontcolor": COLOR_PURPLE, "style": ",".join(node_style + ["rounded"])}
        pgv_graph.add_node(node, label=get_node_label(node), **node_args)
    
    for src, dest in nx_graph.edges():
        edge_args = {}

        # Use existing node font color, if it doesn't use the default.
        node_color = pgv_graph.get_node(src).attr.get("fontcolor")
        if node_color:
            edge_args["color"] = node_color # color the arrow
            edge_args["fontcolor"] = node_color # color the text
        
        pgv_graph.add_edge(src, dest, label=get_edge_label(src), **edge_args)
    
    return pgv_graph


def draw_graph(pgv_graph: pgv.AGraph, graph_file: str = "", graph_image: str = "") -> None:
    if not graph_file and not graph_image:
        raise ValueError("Must specify 'graph_file' (.gv) or 'graph_image' (.png)")
    
    if graph_file:
        pgv_graph.write(graph_file)
    if graph_image:
        pgv_graph.draw(graph_image, prog="dot", format="png")


def print_help(script_name: str = "create_graph_colors.py"):
    print(f"Usage: {script_name} <input_json> [options]")
    print("Options:")
    print("  -h, --help          Show this help message.")
    print("  -g, --output-gv     Print the graph output to a Graphviz file.")
    print("  -o, --output-png    Print the graph output to a PNG image.")
    print("  -p, --progression   Remove non-progression items.")
    print("  -r, --player        Remove empty player locations.")
    print("  -c, --custom        Remove custom locations.")
    print("  -t, --title         Specify optional graph title.")
    print("  --                  Treat remaining arguments as Pygraphviz options.")
    print()
    print("Notes:")
    print("  *Additional input JSON files from the same server can be specified.")
    print("  *At least one output file must be specified.")
    print("  *Using -p -r -c aren't necessary but can be useful for cleaning larger graphs.")
    print("  *Consider modifying this script if you want more control with the graph output.")


if __name__ == "__main__":
    script = sys.argv.pop(0)
    if len(sys.argv) == 0:
        print_help(script)
        sys.exit(0)
    
    input_files = []
    output_gv = ""
    output_png = ""
    graph_args = []
    graph_kwargs = {}
    
    while len(sys.argv) > 0:
        arg = sys.argv.pop(0)
        arg_lower = arg.lower()
        
        if arg_lower == "-h" or arg_lower == "--help":
            print_help(script)
            sys.exit(0)
        
        elif arg_lower == "-g" or arg_lower == "--output-gv":
            output_gv = sys.argv.pop(0)
        
        elif arg_lower == "-o" or arg_lower == "--output-png":
            output_png = sys.argv.pop(0)
        
        elif arg_lower == "-p" or arg_lower == "--progression":
            only_progression = True
        
        elif arg_lower == "-r" or arg_lower == "--player":
            remove_player_nodes = True
        
        elif arg_lower == "-c" or arg_lower == "--custom":
            remove_custom_nodes = True
        
        elif arg_lower == "-t" or arg_lower == "--title":
            graph_kwargs["label"] = sys.argv.pop(0)
            graph_kwargs["labelloc"] = "t"
        
        elif arg == "--":
            break
        
        else:
            input_files.append(arg)
    
    if len(input_files) == 0:
        print("Please specify a JSON input file.")
        sys.exit(1)
    
    if not output_gv and not output_png:
        print("Please specify an output file.")
        sys.exit(1)
    
    for arg in sys.argv:
        if '=' in arg:
            key, value = arg.split("=", 1)
            graph_kwargs[key] = value
        else:
            graph_args.append(arg)
    
    nx_graph = load_hints(input_files)
    pgv_graph = convert_graph_nx_to_pgv(nx_graph, *graph_args, **graph_kwargs)
    draw_graph(pgv_graph, graph_file=output_gv, graph_image=output_png)
