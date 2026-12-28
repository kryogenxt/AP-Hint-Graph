
from CommonClient import CommonContext
from NetUtils import add_json_text, add_json_item, add_json_location
from .HintManager import HintNode

class JsonText:
    """ Helper class for printing formatted hints. """

    def __init__(self, ctx: CommonContext):
        self.ctx = ctx


    def add_text(self, parts: list, text: str, **kwargs) -> None:
        add_json_text(parts=parts, text=text, **kwargs)


    def add_player(self, parts: list, player_id: int, **kwargs) -> None:
        add_json_text(parts=parts, text=player_id, type="player_id", **kwargs)


    def add_hint_item(self, parts: list, hint_node: HintNode, **kwargs) -> None:
        add_json_item(
            parts=parts,
            item_id=hint_node.item[0],
            player=hint_node.receiving_player[0],
            flags=hint_node.item_flags,
            **kwargs
        )


    def add_hint_location(self, parts: list, hint_node: HintNode, **kwargs) -> None:
        if hint_node.status == 'g':
            add_json_text(parts, "Go mode", type="color", color="slateblue")
        
        else:
            add_json_location(
                parts=parts,
                location_id=hint_node.location[0],
                player=hint_node.finding_player[0],
                **kwargs
            )


    def print_parts(self, parts: list) -> None:
        self.ctx.on_print_json({"data": parts, "cmd": "PrintJSON"})
