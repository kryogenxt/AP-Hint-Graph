
from __future__ import annotations
from collections import Counter, defaultdict
from collections.abc import Iterator

import asyncio
import json

from itertools import combinations, groupby, product
from more_itertools import distinct_combinations
from operator import itemgetter

from CommonClient import logger
from worlds.tracker import CurrentTrackerState
from worlds.tracker.TrackerClient import TrackerGameContext
from worlds.tracker.TrackerCore import TrackerCore

from . import CompactJSONEncoder
from .HintGraph import HintGraph
from .HintManager import HintNode, HintManager
from .JsonText import JsonText


DEFAULT_SCAN_DEPTH = 2
DEFAULT_SCAN_MAX = 1000


class GraphBuilder():
    """
    Handles graph building and exporting.

    Local graphs are built from hint scans, and exported to arrays on the server.
    Server graphs are built from the server arrays, and exported to JSON.
    """

    # TrackerGameContext is a necessary import to use updateTracker()
    # the updateTracker() used in TrackerCore does not update GUI elements
    # although only temporary during scanning, using the wrong updateTracker() will throw GUI errors on EVERY call
    def __init__(self, ctx: TrackerGameContext, hint_manager: HintManager, json_text: JsonText) -> None:
        self.ctx = ctx
        self.tracker_core = ctx.tracker_core
        self.hint_manager = hint_manager
        self.json_text = json_text
        self.server_graph = HintGraph()

        self.test_custom_hints = False
        self.verbose_scanning = False


    def get_node_sort_key(self, x) -> tuple:
        """
        Sort nodes for consistent order for equality comparisons. (Ensures duplicate graphs are never sent.)
        """
        if x == 'g':
            return (0, x)
        if isinstance(x, int):
            return (1, x)
        if isinstance(x, str):
            return (2, x)
        #if isinstance(x, list):
        #    return (3, tuple(str(item) for item in x))
        return (4, str(x))
    

    def export_graph_json(self, json_file: str, export_watch: bool = False) -> None:
        """ Export the graph to a JSON file to use with external tracking or graphing scripts. """

        if not self.tracker_core.player_id or not self.tracker_core.get_current_world():
            logger.error("Please connect to a slot before exporting a graph.")
            return
        
        prefix = ""
        if export_watch:
            prefix = "[Graph Watch] "
        
        if len(self.server_graph) == 0:
            logger.info(f"{prefix}No stored graph data.")
            return

        all_hints = self.hint_manager.all_hints
        json_hints = {}
        output_json = {
            "Players": {},
            "Goal Node": "Go mode",
            "Player Node": None,
            "a": {},
            # "p": {},
            "g": {}, # Goal nodes usually aren't important, but can situationally help assign post-goal nodes.
            "c": {},
        }

        for player_tuple in self.hint_manager.player_tuples.values():
            player_id, player_name = player_tuple
            pid_str = str(player_id) # use string for JSON key

            output_json["Players"][pid_str] = player_name
            output_json["a"][pid_str] = {}
            output_json["c"][pid_str] = {}
        

        for node_id in self.server_graph.nodes():
            node_path = all_hints[node_id].get_node_path()
            
            # Player nodes have no special information to store.
            if node_path[0] == "p":
                continue

            d = output_json
            while len(node_path) > 1:
                d = d[node_path.pop(0)]
            json_hints[node_id] = all_hints[node_id].get_json_entry()
            d[node_path.pop(0)] = json_hints[node_id]

        for parent_id, child_id in self.server_graph.edges():
            json_hints[parent_id]["next_hints"].append(all_hints[child_id].get_node_id())
        
        # Remove players without graphs
        for hint_type in ("a", "c"):
            for key in list(output_json[hint_type].keys()):
                if len(output_json[hint_type][key]) == 0:
                    output_json[hint_type].pop(key)
        
        # Remove unused hint types
        for hint_type in ("g", "c"):
            if len(output_json[hint_type]) == 0:
                output_json.pop(hint_type)
        
        with open(json_file, "w") as f:
            json.dump(output_json, f, cls=CompactJSONEncoder, max_indent=4)
            logger.info(f"{prefix}Exported graph to {json_file}")


    def merge_edge_destinations(self, edge_list: list) -> list:
        """
        Merge edge destinations by a shared common source.
        [1:[2], 3:[4]]
        [1:[2], 3:[5]]
         |
         V
        [1:[2], 3:[4,5]]
        """

        edge_list.sort(key=lambda e: str(e[0]))
        out = []
        for src, group in groupby(edge_list, key=itemgetter(0)):
            merged = defaultdict(list)
            for _, dest in group:
                for k, v in dest.items():
                    merged[k].extend(v)
            for k in list(merged.keys()):
                merged[k].sort(key=self.get_node_sort_key)
            out.append([src, dict(merged)])
        return out


    def merge_edge_sources(self, edge_list: list) -> list:
        """
        Merge edge sources by a shared common destination.
        [1:[2], 4:[5]]
        [1:[3], 4:[5]]
         |
         V
        [1:[2,3], 4:[5]]
        """

        edge_list.sort(key=lambda e: str(e[1]))
        out = []
        for dst, group in groupby(edge_list, key=itemgetter(1)):
            merged = defaultdict(list)
            for src, _ in group:
                for k, v in src.items():
                    merged[k].extend(v)
            for k in list(merged.keys()):
                merged[k].sort(key=self.get_node_sort_key)
            out.append([dict(merged), dst])
        return out


    def merge_edge_list(self, edge_list: list) -> list:
        """
        Merge edge list by common sources and destinations to compress for sending.
        """

        # Destinations are merged first to remove empty locations.
        edge_list = self.merge_edge_destinations(edge_list)
        edge_list = self.merge_edge_sources(edge_list)
        
        return edge_list


    def all_hint_combinations(self, hint_dict: dict[int, list[HintNode]], hint_list: list[str]) -> Iterator[list[HintNode]]:
        """
        Return all combinations of hints for the given progression items. This allows multiple hints for duplicate items to be graphed together.
        """

        counts = Counter(hint_list)
        keys = list(counts)

        # A 2d array of item/hint combinations.
        # Each array contains all hint combinations for a given item.
        item_combinations = [list(combinations(hint_dict[key], counts[key])) for key in keys]

        for selection in product(*item_combinations):
            yield [hint for group in selection for hint in group]
        

    async def build_local_graph(self,
        current_state: CurrentTrackerState,
        player_id: int,
        depth_search: int = DEFAULT_SCAN_DEPTH,
        max_search: int = DEFAULT_SCAN_MAX,
        only_progression: bool = True,
        only_priority: bool = False
    ) -> list | None:
        """
        Build a hint graph by scanning up to {depth_search} hint items together, with a cap of no more than {max_search} hint combinations.

        If {depth_search} is <= 0, search all items at once. Will not exceed {max_search}.
        """
        
        if not self.tracker_core.player_id or not self.tracker_core.get_current_world():
            logger.error("Please connect to a slot before building the hint graph.")
            return None

        if max_search <= 0:
            logger.error(f"Max search must be greater than 0: {max_search}")
            return None
        
        status_p = []
        if only_progression:
            status_p.append("progression")
        if only_priority:
            status_p.append("priority")
        
        status_text = "all"
        if len(status_p) > 0:
            status_text = f"only {" & ".join(status_p)}"

        logger.info(f"Building hint graph. Scanning {status_text} items.")
        progression_hints = list(self.hint_manager.get_progression_hints(player_id, only_priority=only_priority))
        progression_total = len(progression_hints)
        logger.info(f"Progression hints: {progression_total}")

        player_node = self.hint_manager.get_node(player_id)
        player_goal = self.hint_manager.get_node(player_id, 'g')
        
        local_graph = HintGraph()
        local_graph.add_node(player_node.get_node_id())
        local_graph.add_node(player_goal.get_node_id())
        
        if progression_total > 0:
            old_manual_items = self.tracker_core.manual_items.copy()
            was_go_mode = self.is_in_go_mode(current_state)
            location_hints = self.hint_manager.hints_by_player_location[player_id]
            already_found_locations = set(current_state.hinted_locations)
            checked_hint_combinations = 0

            progression_item_names = []
            progression_item_map = defaultdict(list)

            # Build the progression hint table and pre-format the graph.
            for hint in progression_hints:
                progression_item_names.append(hint.item[1])
                progression_item_map[hint.item[1]].append(hint)

                # Assign all hints to the player by default to ensure hints without a location are still graphed.
                # If a location is found, the empty node will be filtered by the list merging later.
                local_graph.add_edge(hint.get_node_id(), player_node.get_node_id())
            
            unique_items = len(progression_item_map.keys())
            logger.info(f"Unique items: {unique_items}")

            if depth_search > 0:
                depth_search_notice = f"Depth search: {depth_search}"
                if depth_search > progression_total:
                    depth_search = progression_total
                    depth_search_notice += f" ({progression_total})"
                logger.info(depth_search_notice)
            else:
                depth_search = progression_total
                logger.info(f"Depth search: Full ({progression_total})")

            # distinct_combinations() is difficult to calculate the size of without running it
            # this lets us use an accurate progress counter
            total_combinations = 0
            for item_bundle_size in range(1, depth_search + 1):
                for item_bundle in distinct_combinations(progression_item_names, item_bundle_size):
                    total_combinations += 1
            
            logger.info(f"Max searches: {max_search}")
            logger.info(f"Total combinations: {total_combinations}")

            if max_search > total_combinations:
                max_search = total_combinations

            unique_paths = defaultdict(list)
            scan_progress = lambda: f"({checked_hint_combinations:>{len(str(max_search))}}/{max_search})"
            scan_padding = " " * ((len(str(max_search)) * 2) + 3)

            def add_path(hint: HintNode, item_names: list[str]) -> bool:
                location_hint_id = hint.get_node_id()
                check = frozenset(item_names)

                if any(path <= check for path in unique_paths[location_hint_id]):
                    return False

                unique_paths[location_hint_id].append(check)
                return True

            for item_bundle_size in range(1, depth_search + 1):
                if checked_hint_combinations > max_search:
                    break
                
                logger.info(f"Checking item depth: {item_bundle_size}")
                
                for item_bundle in distinct_combinations(progression_item_names, item_bundle_size):
                    checked_hint_combinations += 1
                    if checked_hint_combinations > max_search:
                        logger.info(f"Exceeded max search.")
                        break
                    
                    await asyncio.sleep(0.01)
                    temp_state = self.manually_collect(item_bundle)
                    new_locations = set(temp_state.hinted_locations) - already_found_locations
                    new_go_mode = self.is_in_go_mode(temp_state)
                    
                    new_hints = [
                        location_hints[loc.address]
                        for loc in new_locations
                        if not location_hints[loc.address].is_found_or_avoid()
                    ]

                    found_locations = []
                    if new_go_mode and was_go_mode != new_go_mode:
                        new_hints.append(player_goal)

                    for received_hint in new_hints:
                        if add_path(received_hint, item_bundle):
                            if received_hint.status == 'g':
                                found_locations.insert(0, received_hint)
                            else:
                                found_locations.append(received_hint)
                    
                    # While the item progress is nice, this quickly spams chat.
                    # Use the following limits to keep output more reasonable.
                    if len(found_locations) > 0 or self.verbose_scanning or checked_hint_combinations % 100 == 0:
                        parts = []
                        self.json_text.add_text(parts, f"{scan_progress()} Checked items: ")
                        for item in item_bundle:
                            self.json_text.add_hint_item(parts, progression_item_map[item][0])
                            self.json_text.add_text(parts, f", ")
                        parts.pop()
                        self.json_text.print_parts(parts)

                    # Always print the found locations.
                    if len(found_locations) > 0:
                        parts = []
                        self.json_text.add_text(parts, f"Found locations: ")
                        for found_hint in found_locations:
                            self.json_text.add_hint_location(parts, found_hint)
                            self.json_text.add_text(parts, ", ")
                        
                        parts.pop()
                        self.json_text.print_parts(parts)

                    self.reset_manually_collect(old_manual_items)

            logger.info(f"Finished scanning {max_search} combinations.")

            for received_hint_id, item_paths in unique_paths.items():
                for item_bundle in item_paths:
                    for hint_combination in self.all_hint_combinations(progression_item_map, item_bundle):
                        sent_hint_ids = [node.get_node_id() for node in hint_combination]
                        if received_hint_id in sent_hint_ids:
                            continue
                        for sent_hint_id in sent_hint_ids:
                            local_graph.add_edge(sent_hint_id, received_hint_id)
            
            # Section for custom hint testing.
            # Add a proper config for this later in HG_FOLDER and remove the hard-coded examples.
            if self.test_custom_hints:
                TEST_CUSTOM_NODES = {
                    # Pokemon
                    "Cut": {
                        "matches": {"HM01 Cut", "Cascade Badge", "Hive Badge", "Stone Badge", "Forest Badge"}},
                    "Defog": {
                        "matches": {"HM05 Defog", "Relic Badge"}},
                    "Dive": {
                        "matches": {"HM08 Dive", "Mind Badge"}},
                    "Flash": {
                        "matches": {"HM05 Flash", "Boulder Badge", "Zephyr Badge", "Knuckle Badge"}},
                    "Fly": {
                        "matches": {"HM02 Fly", "Thunder Badge", "Storm Badge", "Feather Badge", "Cobble Badge"}},
                    "Rock Climb": {
                        "matches": {"HM08 Rock Climb", "Earth Badge", "Icicle Badge"}},
                    "Rock Smash": {
                        "matches": {"HM06 Rock Smash", "Marsh Badge", "Zephyr Badge", "Dynamo Badge", "Coal Badge"}},
                    "Strength": {
                        "matches": {"HM04 Strength", "Rainbow Badge", "Plain Badge", "Heat Badge", "Mine Badge"}},
                    "Surf": {
                        "matches": {"HM03 Surf", "Soul Badge", "Fog Badge", "Balance Badge", "Fen Badge"}},
                    "Waterfall": {
                        "matches": {"HM07 Waterfall", "Volcano Badge", "Rising Badge", "Rain Badge", "Beacon Badge"}},
                    "Whirlpool": {
                        "matches": {"HM05 Whirlpool", "HM06 Whirlpool", "Glacier Badge"}},
                    # Hollow Knight
                    "Right Dash": {
                        "matches": {"Right_Crystal_Heart", "Right_Mothwing_Cloak"}},
                    "Left Dash": {
                        "matches": {"Left_Crystal_Heart", "Left_Mothwing_Cloak"}},
                    "Dash": {
                        "matches": {"Crystal_Heart", "Mothwing_Cloak"}},
                    "Grub Count": {
                        "item_display": "Grubs",
                        "matches": {"Grub"}},
                    # Mario
                    "Star Count": {
                        "item_display": "Stars",
                        "matches": {"Power Star"}},
                    # Zelda
                    "Skulltula Count": {
                        "item_display": "Skulltulas",
                        "matches": {"Skulltula Token"}},
                    "Maiamai Count": {
                        "item_display": "Maiamais",
                        "matches": {"Maiamai"}},
                }
                TEST_CUSTOM_NODE_PARENTS = {
                    "Dive": "Surf",
                    "Waterfall": "Surf",
                    "Whirlpool": "Surf",
                }
                TEST_CUSTOM_MAP = defaultdict(set)

                for item_name, item_hints in progression_item_map.items():
                    hint_ids = set([node.get_node_id() for node in item_hints])
                    for custom_name in TEST_CUSTOM_NODES.keys():
                        if item_name in TEST_CUSTOM_NODES[custom_name].get("matches"):
                            TEST_CUSTOM_MAP[custom_name].update(hint_ids)
                            break

                keys = set(TEST_CUSTOM_MAP.keys()) - set(TEST_CUSTOM_NODE_PARENTS.keys())

                for hint_name in list(TEST_CUSTOM_NODE_PARENTS.keys()) + list(keys):
                    parent_nodes = TEST_CUSTOM_MAP[hint_name].copy()
                    if len(parent_nodes) > 0:
                        added_parents = {hint_name}
                        parent_hint = hint_name
                        while (parent_hint := TEST_CUSTOM_NODE_PARENTS.get(parent_hint)) is not None and parent_hint not in added_parents:
                            parent_nodes |= TEST_CUSTOM_MAP[parent_hint]
                            added_parents.add(parent_hint)
                        
                        if len(parent_nodes) < 2:
                            continue

                        # do not render a custom hint if the only 2 locations are
                        #    1. the default player node (added by default, removed if other hints exist)
                        #    2. only 1 addtional location (will be merged to the only location)
                        # graphing to 1 hint is visually fine, but ideally extra graph nodes should be avoided
                        # config may allow it, but for now default to no
                        child_nodes = local_graph.get_common_child_nodes(list(parent_nodes))
                        if len(child_nodes) < 3:
                            continue

                        hint_info = [hint_name, TEST_CUSTOM_NODES[hint_name].get("item_display")]
                        custom_node = self.hint_manager.get_node(player_id, hint_info)
                        local_graph.insert_node_between_nodes(custom_node.get_node_id(), parent_nodes=parent_nodes, child_nodes=child_nodes)
        
        if not only_progression:
            useful_hints = list(self.hint_manager.get_useful_hints(player_id))
            useful_total = len(useful_hints)
            logger.info(f"Useful priority hints: {useful_total}")

            if useful_total > 0:
                parts = []
                for useful_hint in useful_hints:
                    local_graph.add_edge(useful_hint.get_node_id(), player_node.get_node_id())
                    self.json_text.add_hint_item(parts, useful_hint)
                    self.json_text.add_text(parts, f", ")
                
                parts.pop()
                self.json_text.print_parts(parts)

        graph_list = []
        for sent_hint_id, received_hint_id in local_graph.edges():
            sent_hint = self.hint_manager.all_hints[sent_hint_id]
            received_hint = self.hint_manager.all_hints[received_hint_id]
            graph_list.append([sent_hint.get_node_entry(), received_hint.get_node_entry()])

        graph_list = self.merge_edge_list(graph_list)

        if len(graph_list) == 0:
            logger.info("Found no graph connections. Sending an empty list.")

        return graph_list

    
    def build_server_graph(self, graph_dict: dict):
        self.server_graph.clear()

        if graph_dict is None or len(graph_dict) == 0:
            return
        
        for edge_list in graph_dict.values():
            for edge in edge_list:
                finding_dict = edge[0]
                receiving_dict = edge[1]

                for receiving_player, receiving_locations in receiving_dict.items():
                    receiving_nodes = []
                    if len(receiving_locations) == 0:
                        receiving_nodes = [self.hint_manager.get_node(receiving_player)]
                    
                    for location_id in receiving_locations:
                        node = self.hint_manager.get_node(receiving_player, location_id)
                        if node.is_found_or_avoid():
                            node = self.hint_manager.get_node(receiving_player)
                        receiving_nodes.append(node)
                    
                    for finding_player, finding_locations in finding_dict.items():
                        for location_id in finding_locations:
                            finding_node = self.hint_manager.get_node(finding_player, location_id)
                            if not finding_node.is_found_or_avoid():
                                for receiving_node in receiving_nodes:
                                    self.server_graph.add_edge(finding_node.get_node_id(), receiving_node.get_node_id())


    # Pulled from Universal Tracker's updateTracker() function.
    # Go mode is only saved in a GUI label which doesn't render in cli.
    def is_in_go_mode(self, state: CurrentTrackerState):
        """
        Check if the player is in go mode using Universal Tracker's updateTracker() function.

        Returns: "Yes", "No", "Glitched", or None if an error occured.
        """

        go_mode = "No"
        try:
            current_world = self.tracker_core.get_current_world()
            
            if self.tracker_core.multiworld.has_beaten_game(state.state, current_world.player):
                go_mode = "Yes"
            elif state.glitches_state and self.tracker_core.multiworld.has_beaten_game(state.glitches_state, current_world.player):
                go_mode = "Glitched"
                
        except:
            # Equal to "No" in most cases, but this may be useful for quiet error handling.
            go_mode = None
        
        return go_mode
    

    # The manually_collect functions below were pulled from Universal Tracker
    # persist_seed_data() was removed as saving temp changes to config is unnecessary
    def manually_collect(self, item_names: list[str]):
        self.tracker_core.manual_items.extend(item_names)
        return self.ctx.updateTracker()


    def reset_manually_collect(self, old_manual_items: list[str] = []):
        """ Optionally pass a list to reset the manual items back to that list. """

        self.tracker_core.manual_items = old_manual_items.copy()
        return self.ctx.updateTracker()

