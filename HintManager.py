
from __future__ import annotations
from collections import defaultdict
from collections.abc import Iterator
import json

from BaseClasses import ItemClassification
from NetUtils import HintStatus


class HintNode:

    def __init__(
        self,
        finding_player: tuple[int, str] | None = None,
        location: tuple[int, str] | None = None,
        item: tuple[int, str] | None = None,
        item_flags: int = 0,
        receiving_player: tuple[int, str] | None = None,
        status: int | str | None = None
    ):
        self.finding_player = finding_player
        """ (player_id, player_name) """
        self.location = location
        """ (location_id, location_name) or custom_location_name """
        self.item = item
        """ (item_id, item_name) or custom_item_name """
        self.item_flags = item_flags
        self.receiving_player = receiving_player
        """ (player_id, player_name) """
        self.status = status
        """
        Status for Archipelago locations use integers from HintStatus. Custom locations use a string status.
        
        String location status supports "p", "g", and "c" for player, goal, and custom.
        """


    def is_custom(self) -> bool:
        return not isinstance(self.status, int)


    def is_progression(self) -> bool:
        return (self.item_flags & ItemClassification.progression) == ItemClassification.progression

    
    def is_priority(self) -> bool:
        return self.status == HintStatus.HINT_PRIORITY


    def is_found_or_avoid(self) -> bool:
        return self.status == HintStatus.HINT_FOUND or self.status == HintStatus.HINT_AVOID


    def get_node_path(self) -> list:
        """  Path used when saving to an external JSON file. """

        # default to empty player if all criteria fail somehow
        path = ["p", str(self.finding_player[0])]
        
        # unassigned player location
        if self.status is None or self.status == "p":
            return path
        
        # vanilla archipelago location
        elif isinstance(self.status, int):
            return ["a", str(self.finding_player[0]), self.location[0]]
        
        # player goal location
        elif self.status == "g":
            return ["g", str(self.finding_player[0])]
        
        # custom hint location
        elif self.status == "c":
            return ["c", str(self.finding_player[0]), self.location[1].replace(" ", "_")]
        
        return path
    

    def get_node_id(self) -> str:
        """  Used to uniquely identify and reference a hint. """

        return "_".join(str(s) for s in self.get_node_path())
    

    def get_node_entry(self) -> dict:
        """
        The dict entry used for saving and loading from server requests.
        Similar to the node path, but allows easier compression of shared hint groups.
        """

        node_path = self.get_node_path()
        
        if node_path[0] == "a":
            return {node_path[1]: [node_path[2]]}
        elif node_path[0] == "g":
            return {node_path[1]: ["g"]}
        elif node_path[0] == "c":
            if self.item and self.item[1] != self.location[1]:
                return {node_path[1]: [[self.location[1], self.item[1]]]}
            else:
                return {node_path[1]: [self.location[1]]}
        
        # return empty player by default
        return {node_path[1]: []}
    

    def get_json_entry(self) -> dict:
        """ The dictionary used when exporting to JSON. """
        
        json_dict = {"next_hints":[]}
        
        if self.receiving_player:
            json_dict["next_player"] = str(self.receiving_player[0])
        if self.location:
            json_dict["location"] = self.location[1]
        if self.item:
            json_dict["item"] = self.item[1]
            json_dict["item_flags"] = self.item_flags
        
        return json_dict
    

    @staticmethod
    def get_player(finding_player: tuple[int, str]) -> HintNode:
        """ Returns a player hint node with no location. """
        
        return HintNode(finding_player=finding_player, status="p")
    

    @staticmethod
    def get_player_goal(finding_player: tuple[int, str]) -> HintNode:
        """ Returns a player hint node with a goal location. """
        
        return HintNode(finding_player=finding_player, status="g")
    

    @staticmethod
    def get_player_custom_location(finding_player: tuple[int, str], location: str, item: str | None = None, ) -> HintNode:
        """ Returns a player hint node with a custom location. """

        if item is not None:
            item_info = (-1, item)
        else:
            item_info = (-1, location)
        
        return HintNode(
            finding_player=finding_player,
            status="c",
            location=(-1, location),
            item=item_info
        )


class HintManager:

    def reset_hints(self, player_names: dict = {}) -> None:
        """ Initialize or reset hint tables. """

        self.all_hints = {}
        """
        Stores all hints.
        Format: all_hints[hint_node_id]
        Returns: hint_node
        """

        self.hints_by_player = {}
        """
        Stores all Archipelago hints sent or received by the player.
        Format: hints_by_player[player_id][hint_node_id]
        Returns: hint_node
        """

        self.hints_by_player_item = {}
        """
        Stores all Archipelago hints sent by the player, sorted by item.
        Format: hints_by_player_item[receiving_player_id][item_id][hint_node_id]
        Returns: hint_node
        """

        self.hints_by_player_location = {}
        """
        Stores all Archipelago hints received by the player, sorted by location.
        Format: hints_by_player_location[finding_player_id][location_id]
        Returns: hint_node
        """

        self.player_tuples = {}
        """
        Stores all player names and IDs.
        Format: player_tuples[player_id]
        Returns: (player_id, player_name)
        """

        for player_id, player_name in player_names.items():
            if player_id < 1:
                continue

            self.player_tuples[player_id] = (player_id, player_name)
        
            hint_player = HintNode.get_player(self.player_tuples[player_id])
            hint_goal = HintNode.get_player_goal(self.player_tuples[player_id])

            self.add_hint(hint_player)
            self.add_hint(hint_goal)
            self.hints_by_player[player_id] = {}
            self.hints_by_player_item[player_id] = {}
            self.hints_by_player_location[player_id] = {}
    
    def __init__(self) -> None:
        self.reset_hints()


    def clone_from(self, hm: HintManager) -> None:
        self.all_hints = hm.all_hints.copy()
        self.player_tuples = hm.player_tuples.copy()
        self.hints_by_player = hm.hints_by_player.copy()
        self.hints_by_player_item = hm.hints_by_player_item.copy()
        self.hints_by_player_location = hm.hints_by_player_location.copy()


    def add_hint(self, node: HintNode) -> None:
        """
        Adds a hint directly to all_hints.

        Normal player hints from Archipelago should always be added with add_player_hints() to ensure searchability.
        """

        self.all_hints[node.get_node_id()] = node
    

    def get_node(self, player_id: int | str, node_id: list | int | str | None = None):
        """ Return a node based on the ID given. If it doesn't exist, create a custom hint. """

        if isinstance(player_id, str):
            player_id = int(player_id)
        
        loc_id = node_id
        item_id = None

        if isinstance(node_id, (list, tuple)):
            size = len(node_id)
            if size > 0:
                loc_id = node_id[0]
            if size > 1:
                item_id = node_id[1]
        
        if isinstance(loc_id, int):
            return self.hints_by_player_location[player_id][loc_id]
        
        elif loc_id == "g":
            return self.all_hints[f"g_{player_id}"]
        
        elif not loc_id:
            return self.all_hints[f"p_{player_id}"]
        
        elif self.all_hints.get(f"c_{player_id}_{loc_id}"):
            return self.all_hints[f"c_{player_id}_{loc_id}"]
        
        custom_node = HintNode.get_player_custom_location(
            finding_player=self.player_tuples[player_id],
            location=loc_id,
            item=item_id
        )

        self.add_hint(custom_node)
        return custom_node


    def add_player_hints(self, player_id: int, stored_hints: list, slot_info: dict, location_names: dict, item_names: dict):
        for hint in stored_hints:
            finding_player_id = hint["finding_player"]
            location_id = hint["location"]
            receiving_player_id = hint["receiving_player"]
            item_id = hint["item"]

            finder_slot = slot_info.get(finding_player_id)
            receiver_slot = slot_info.get(receiving_player_id)

            hint_node = HintNode(
                finding_player = self.player_tuples[finding_player_id],
                location = (location_id, location_names[finder_slot.game][location_id]),
                item = (item_id, item_names[receiver_slot.game][item_id]),
                item_flags = hint.get("item_flags", 0),
                receiving_player = self.player_tuples[receiving_player_id],
                status = hint["status"]
            )

            hint_node_id = hint_node.get_node_id()

            if player_id == receiving_player_id:
                if not self.hints_by_player_item[player_id].get(item_id):
                    self.hints_by_player_item[player_id][item_id] = {}
                self.hints_by_player_item[player_id][item_id][hint_node_id] = hint_node
            
            if player_id == finding_player_id:
                self.hints_by_player_location[player_id][location_id] = hint_node
            
            self.all_hints[hint_node_id] = hint_node
            self.hints_by_player[hint_node_id] = hint_node


    def get_progression_hints(self, player_id: int, only_priority: bool = False) -> Iterator[HintNode]:
        """
        Return all hints with progression items that don't have a Found or Avoid status.
        Specify only_priority=True to only return hints marked as Priority.
        
        Use get_useful_hints() for priority hints without progression items.
        """
        
        for item_dict in self.hints_by_player_item[player_id].values():
            for hint_node in item_dict.values():
                if not hint_node.is_progression():
                    break
                if hint_node.is_priority():
                    yield hint_node
                elif not hint_node.is_found_or_avoid() and not only_priority:
                    yield hint_node


    def get_useful_hints(self, player_id: int) -> Iterator[HintNode]:
        """
        Return all hints with non-progression items that are marked as Priority.
        
        Use get_progression_hints() for hints with progression items.
        """
        
        for item_dicts in self.hints_by_player_item[player_id].values():
            for hint_node in item_dicts.values():
                if hint_node.is_progression():
                    break
                if hint_node.is_priority():
                    yield hint_node
