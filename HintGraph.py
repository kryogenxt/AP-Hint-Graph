
import networkx as nx
from collections.abc import Iterator


class HintGraph(nx.DiGraph):
    """ Subclass of networkx.DiGraph with additional helpder functions. """

    def add_edge(self, node1, node2) -> None:
        """ Calls the parent add_edge() but prevents a self-reference. """

        if node1 != node2:
            super().add_edge(node1, node2)
    

    def copy_nodes_from_graph(self, graph: nx.DiGraph) -> None:
        for node in graph.nodes():
            self.add_node(node)


    def copy_edges_from_graph(self, graph: nx.DiGraph) -> None:
        for node1, node2 in graph.edges():
            self.add_edge(node1, node2)

    
    def yield_base_nodes(self) -> Iterator:
        for node, in_degree in self.in_degree():
            if in_degree == 0:
                yield node


    def yield_end_nodes(self) -> Iterator:
        for node, out_degree in self.out_degree():
            if out_degree == 0:
                yield node


    def yield_paths(self, base_node, end_node) -> Iterator:
        for path in nx.all_simple_paths(self, base_node, end_node):
            yield path


    def yield_edge_paths(self, base_node, end_node) -> Iterator:
        for path in nx.all_simple_edge_paths(self, base_node, end_node):
            yield path


    def get_paths_ending_at_node(self, node, min_path: int = 1, max_path: int = 0) -> list:
        if min_path > 0 and max_path > 0 and min_path > max_path:
            raise ValueError(f"min_path '{min_path}' must be less than or equal to max_path '{max_path}'.")
        
        paths = []
        for base in self.yield_base_nodes():
            for path in self.yield_paths(base, node):
                if max_path > 0:
                    trimmed_path = path[-max_path:]
                else:
                    trimmed_path = path
                
                if len(trimmed_path) >= min_path and trimmed_path not in paths:
                    paths.append(trimmed_path)
        
        return paths
    

    def get_paths_starting_from_node(self, node, min_path: int = 1, max_path: int = 0) -> list:
        if min_path > 0 and max_path > 0 and min_path > max_path:
            raise ValueError(f"min_path '{min_path}' must be less than or equal to max_path '{max_path}'.")
        
        paths = []
        for end in self.yield_end_nodes():
            for path in self.yield_paths(node, end):
                if max_path > 0:
                    trimmed_path = path[:max_path]
                else:
                    trimmed_path = path
                
                if len(trimmed_path) >= min_path and trimmed_path not in paths:
                    paths.append(trimmed_path)
        
        return paths

    
    def has_child_nodes(self, node) -> bool:
        for _ in self.successors(node):
            return True
        return False

    
    def has_parent_nodes(self, node) -> bool:
        for _ in self.predecessors(node):
            return True
        return False

    
    def get_common_child_nodes(self, parent_nodes=[]) -> set:
        child_nodes = set(self.successors(parent_nodes[0]))
        for parent_node in parent_nodes[1:]:
            child_nodes &= set(self.successors(parent_node))
        return child_nodes


    def get_common_parent_nodes(self, child_nodes=[]) -> set:
        parent_nodes = set(self.predecessors(child_nodes[0]))
        for node in child_nodes[1:]:
            parent_nodes &= set(self.predecessors(child_node))
        return parent_nodes

    
    def insert_node_between_nodes(self, new_node, parent_nodes=[], child_nodes=[]) -> None:
        """
        Insert a node before or after specified nodes, and reassign edges between all common parent and child nodes.

        This is mostly used for custom hints.
        """
        
        if len(child_nodes) == 0:
            if len(parent_nodes) == 0:
                raise ValueError("Must specify at least one parent or child node.")

            child_nodes = self.get_common_child_nodes(parent_nodes)

        elif len(parent_nodes) == 0:
            parent_nodes = self.get_common_parent_nodes(child_nodes)

        for child_node in child_nodes:
            self.add_edge(new_node, child_node)

        for parent_node in parent_nodes:
            self.add_edge(parent_node, new_node)
            for child_node in child_nodes:
                if self.has_edge(parent_node, child_node):
                    self.remove_edge(parent_node, child_node)


    def remove_node_between_nodes(self, node) -> None:
        """
        Remove a node, and reassign edges between all parent and child nodes.

        This is mostly used for custom hints.
        """
        
        for parent_node in self.predecessors(node):
            for child_node in self.successors(node):
                self.add_edge(parent_node, child_node)
        self.remove_node(node)

    
    def replace_node(self, old_node, new_node, keep_child_nodes: bool = False) -> None:
        """
        Replace the old node with the new node. Parent nodes are moved to the new node,
        while child nodes are removed by default. Override with keep_child_nodes=True

        This is mostly for replacing hints set as "Found" or "Avoid" to an unset
        player location. Child hint nodes are ignored by default as a player doesn't
        need items from those locations. Parent hint nodes can still send items and
        should still be graphed.
        """
        
        if not self.has_node(old_node):
            return
        
        for parent_node in self.predecessors(old_node):
            self.add_edge(parent_node, new_node)

        if keep_child_nodes:
            for child_node in self.successors(old_node):
                self.add_edge(new_node, child_node)

        self.remove_node(old_node)
