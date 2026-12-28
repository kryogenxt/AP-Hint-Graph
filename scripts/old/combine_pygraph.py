#! /usr/bin/env python3

"""
I no longer use this, but I'm leaving it just in case someone finds it useful.

It combines separate pygraphiz graphs into one graph and retains individual graph attributes.
By default, duplicate nodes combine attributes and duplicate edges are ignored.
"""

import pygraphviz as pgv

COLOR_DARK_GRAY = "#212529"
COLOR_LIGHT_GRAY = "#CCCCCC"
COLOR_WHITE = "#DEE2E6"
COLOR_RED = "#DC3545"
COLOR_YELLOW = "#FFFF00"
COLOR_GREEN = "#009900"
COLOR_BLUE = "#34A1E9"
COLOR_PURPLE = "#994499"


def combine_pgv_graphs(output_graph, graph_name: str = "AP Hint Graph", input_graph_strings=[], input_graph_filenames=[]):
    if len(input_graph_strings) == 0 and len(input_graph_filenames) == 0:
        print("No input graphs specified.")
        raise ValueError("Must specify 'input_graph_strings' or 'input_graph_filenames'.")

    combined_graph = pgv.AGraph(
        directed=True,
        rankdir="LR",
        strict=True,
        name=graph_name
    )
    
    combined_graph.graph_attr["bgcolor"] = COLOR_DARK_GRAY
    combined_graph.graph_attr["fontcolor"] = COLOR_WHITE
    combined_graph.graph_attr["label"] = combined_graph.name
    combined_graph.graph_attr["labelloc"] = "t"

    # combined_graph.node_attr["bgcolor"] = COLOR_DARK_GRAY
    combined_graph.node_attr["style"] = "filled"
    combined_graph.node_attr["fillcolor"] = COLOR_LIGHT_GRAY
    
    combined_graph.edge_attr["color"] = COLOR_WHITE
    combined_graph.edge_attr["fontcolor"] = COLOR_WHITE
    
    agraphs = [
        pgv.AGraph(string=graph) for graph in input_graph_strings
    ] + [
        pgv.AGraph(graph) for graph in input_graph_filenames
    ]

    for agraph in agraphs:
        # Adding edges also creates nodes, but this is required to copy node attributes.
        for node in agraph.nodes():
            combined_graph.add_node(node)
            
            attributes = dict(node.attr.items())
            combined_graph.add_node(node, **attributes)
        
        for edge in agraph.edges():
            if combined_graph.has_edge(edge[0], edge[1]):
                # print("Duplicate edge:", edge)
                continue
            
            attributes = dict(edge.attr.items())
            combined_graph.add_edge(edge, **attributes)
    
    combined_graph.write(output_graph)
    combined_graph.draw(output_graph + ".png", prog="dot", format="png")

