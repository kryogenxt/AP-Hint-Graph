
from __future__ import annotations

import asyncio
import json
import sys
import time
import Utils

from pathlib import Path

from CommonClient import CommonContext, logger, server_loop, gui_enabled, get_base_parser
from MultiServer import mark_raw
from Utils import __version__ as AP_VERSION
from worlds.tracker import CurrentTrackerState, UT_VERSION
from worlds.tracker.TrackerClient import TrackerGameContext, TrackerCommandProcessor
from worlds.tracker.TrackerCore import TrackerCore

from . import HG_FOLDER, HG_NAME, HG_VERSION, HG_VERSION_TUPLE, get_full_path, get_json_path, CompactJSONEncoder
from .GraphBuilder import GraphBuilder
from .HintManager import HintNode, HintManager
from .JsonText import JsonText


DEFAULT_SCAN_DEPTH = 2
DEFAULT_SCAN_MAX = 1000


class GraphCommandProcessor(TrackerCommandProcessor):
    
    def _cmd_hg_version(self, argument: str = "") -> None:
        """ Return the version of AP Hint Graph. Specify "all" to include UT, Archipelago, and Python. """

        logger.info(f"{HG_NAME}: v{HG_VERSION}")
        
        if argument == "all":
            logger.info(f"Universal Tracker: {UT_VERSION}")
            logger.info(f"Archipelago: v{AP_VERSION}")
            logger.info(f"Python: v{sys.version}")
    

    def _cmd_hg_hints(self, arg1: str = "", arg2: str = "") -> None:
        """
        Print a list of sent hints for your progression and priority items. Uses default progression or priority status.
        Otherwise specify "progression", "priority", or "all" to override.
        """

        if not self.ctx.tracker_core.player_id or not self.ctx.tracker_core.get_current_world():
            logger.error("Please connect to a slot before exporting a graph.")
            return

        only_progression = self.ctx.only_progression
        only_priority = self.ctx.only_priority
        specified = []
        args = [arg1.lower(), arg2.lower()]
        prefix = "All"

        if "progression" in args:
            only_progression = True
        if "priority" in args:
            only_priority = True
        if "all" in args:
            only_progression = False
            only_priority = False

        if only_progression:
            specified.append("progression")
        if only_priority:
            specified.append("priority")
            prefix = "Priority"
        
        if len(specified) > 0:
            logger.info(f"Specified hints: Only {' & '.join(specified)}")
        else:
            logger.info("Specified hints: All")
        
        def print_hints(hints: List[HintNode]) -> None:
            for hint_node in hints:
                parts = []
                self.ctx.json_text.add_text(parts, "    ")
                self.ctx.json_text.add_hint_item(parts, hint_node)
                self.ctx.json_text.add_text(parts, " @ ")
                self.ctx.json_text.add_hint_location(parts, hint_node)
                self.ctx.json_text.add_text(parts, " @ ")
                self.ctx.json_text.add_player(parts, hint_node.finding_player[0])
                self.ctx.json_text.print_parts(parts)
            
        hints = list(self.ctx.graph_builder.hint_manager.get_progression_hints(self.ctx.slot, only_priority))
        logger.info(f"{prefix} progression hints: {len(hints)}")
        print_hints(hints)
        
        if not only_progression:
            hints = list(self.ctx.graph_builder.hint_manager.get_useful_hints(self.ctx.slot))
            logger.info(f"Useful priority hints: {len(hints)}")
            print_hints(hints)
    

    @mark_raw
    def _cmd_hg_folder(self, arg: str = "") -> None:
        """ Print the default hint graph folder. """
        
        logger.info(f"{HG_FOLDER}")
    

    if gui_enabled:
        def _cmd_hg_open(self) -> None:
            """ Open the hint graph folder in your system's file explorer. """

            import subprocess

            logger.info(f"Opening: {HG_FOLDER}")
            try:
                if sys.platform == 'win32':
                    subprocess.Popen(['explorer', HG_FOLDER])
                elif sys.platform == 'darwin':
                    subprocess.Popen(['open', HG_FOLDER])
                else:
                    subprocess.Popen(['xdg-open', HG_FOLDER])
            except Exception as e:
                logger.error(f"Error opening folder, is your system supported? {sys.platform}")
                raise
    
    
    def _cmd_update_graph(self) -> None:
        """ Update your graph from the server. """

        logger.info("Updating hint graph.")
        self.ctx.update_graph()
    
    
    def _cmd_clear_graph(self) -> None:
        """ Clear your graph from the server. """

        self.ctx.clear_hint_graph()
    

    def _cmd_custom(self) -> None:
        """
        Toggle preset custom hints. Custom hints are configurable hint groups to graph common item pairs together.
        This is a WIP feature for visual graph cleanup. Proper configurations will come later.
        *This is a test command and will be removed at a later date.

        Current game list:
        Pokemon: HMs & Badges (gen 1-4)
        Hollow Knight: Cloak, Crystal Heart, and Grubs.
        Zelda: Skulltula & Maiamai
        Mario 64: Power Stars
        """

        self.ctx.graph_builder.test_custom_hints = not self.ctx.graph_builder.test_custom_hints
        logger.info(f"Preset custom hints: {"Enabled" if self.ctx.graph_builder.test_custom_hints else "Disabled"}")
    

    def _cmd_set_progression(self, status: str = "") -> None:
        """
        Toggle progression only scans for hints. Optionally force enable/disable.

        Enable: true/on/1
        Disable: false/off/0
        """

        if status:
            arg = status.lower()
            if arg in ("true","on","1"):
                self.ctx.only_progression = True
            elif arg in ("false","off","0"):
                self.ctx.only_progression = False
            else:
                logger.error(f"Invalid boolean: {status}")
                return
        else:
            self.ctx.only_progression = not self.ctx.only_progression
        
        logger.info(f"Scan only progression: {self.ctx.only_progression}")
    

    def _cmd_set_priority(self, status: str = "") -> None:
        """
        Toggle priority only scans for hints. Optionally force enable/disable.

        Enable: true/on/1
        Disable: false/off/0
        """

        if status:
            arg = status.lower()
            if arg in ("true","on","1"):
                self.ctx.only_priority = True
            elif arg in ("false","off","0"):
                self.ctx.only_priority = False
            else:
                logger.error(f"Invalid boolean: {status}")
                return
        else:
            self.ctx.only_priority = not self.ctx.only_priority
        
        logger.info(f"Scan only priority: {self.ctx.only_priority}")


    """
    If anyone questions why the max_search limit exists, send them here:
    _DEPTH_ = depth_search (items to search together)
    _MAX_ = max_items (total items being searched)
    https://www.wolframalpha.com/input?i2d=true&i=Sum%5B_MAX_+choose+k%2C%7Bk%2C1%2C_DEPTH_%7D%5D
    """
    def _cmd_scan_hints(self, depth_search: str = f"{DEFAULT_SCAN_DEPTH}", max_search: str = f"{DEFAULT_SCAN_MAX}") -> None:
        """
        Scan all items to graph what locations the items unlock. Some locations may require multiple items.
        
        depth_search -- Search up to this many items together at a time. Negative values search up to all items.
        max_search -- The maximum number of hint combinations to search. Cannot be negative.
            *max_search keeps high depth searches to a reasonable limit. Raise with caution.
        """

        self.ctx.scan_hints(int(depth_search), int(max_search))
    

    def _cmd_scan_all(self, depth_search: str = f"{DEFAULT_SCAN_DEPTH}", max_search: str = f"{DEFAULT_SCAN_MAX}") -> None:
        """ Scan all progression or priority items regardless of status. """

        self.ctx.scan_hints(int(depth_search), int(max_search), only_progression=True, only_priority=True)


    def _cmd_cancel_scan(self) -> None:
        """ Cancel an ongoing scan. """

        self.ctx.cancel_scan()


    @mark_raw
    def _cmd_export(self, json_file: str) -> None:
        """ Export hint graph as a JSON file with plain names. """

        if json_file:
            json_file = get_json_path(json_file)
            self.ctx.graph_builder.export_graph_json(json_file)
        else:
            logger.info("Please enter a filename to export to.")
    

    @mark_raw
    def _cmd_export_raw(self, json_file: str) -> None:
        """ Export raw hint graph as a JSON file with Archipelago IDs for debugging. """

        if json_file:
            json_file = get_json_path(json_file)
            self.ctx.export_raw_json(json_file)
        else:
            logger.info("Please enter a filename to export to.")
    

    @mark_raw
    def _cmd_watch(self, json_file: str = "") -> None:
        """ Watch the hint graph and export updates to a JSON file. Specify no file to disable watching. """

        if json_file:
            json_file = get_json_path(json_file)
            self.ctx.watch_export = True
            self.ctx.export_file = json_file
            logger.info(f"Watching graph at file: {json_file}")
        else:
            self.ctx.watch_export = False
            self.ctx.export_file = None
            self.ctx.export_raw_file = None
            logger.info("Disabled graph file watching.")
    

    @mark_raw
    def _cmd_watch_raw(self, json_file: str = "") -> None:
        """ Watch the raw hint graph ids and export updates to a JSON file. Specify no file to disable watching. """

        if json_file:
            json_file = get_json_path(json_file)
            self.ctx.watch_export = True
            self.ctx.export_raw_file = json_file
            logger.info(f"Watching raw graph at file: {json_file}")
        else:
            self.ctx.watch_export = False
            self.ctx.export_file = None
            self.ctx.export_raw_file = None
            logger.info("Disabled graph file watching.")
    

    def _cmd_debug(self) -> None:
        """ Toggle debug text. (Currently just lets you see which player sent a graph update.) """

        self.ctx.debug_text = not self.ctx.debug_text
        logger.info(f"Debug text: {"Enabled" if self.ctx.debug_text else "Disabled"}")
    

    def _cmd_verbose(self) -> None:
        """ Toggle verbose scan output. """

        self.ctx.graph_builder.verbose_scanning = not self.ctx.graph_builder.verbose_scanning
        logger.info(f"Verbose scan output: {"Enabled" if self.ctx.graph_builder.verbose_scanning else "Disabled"}")
        

class GraphContext(TrackerGameContext):
    
    tags = {"HintGraph", "Tracker"}
    game = ""
    command_processor = GraphCommandProcessor
    hint_scan_task = None

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        self.prev_seed = None
        self.single_scan = False
        self.single_export = False
        self.watch_export = False
        self.export_file = None
        self.export_raw_file = None
        self.scan_depth = DEFAULT_SCAN_DEPTH
        self.scan_max = DEFAULT_SCAN_MAX
        self.only_progression = True
        self.only_priority = False
        self.debug_text = False
        self.test_custom_hints = False
        self.start_seconds = 0

        self.json_text = JsonText(self)
        self.hint_manager = HintManager()
        self.graph_builder = GraphBuilder(self, self.hint_manager, self.json_text)
    

    def start_time(self) -> None:
        self.start_seconds = time.perf_counter()
    

    def stop_time(self) -> float:
        """ Return the time in seconds since the timer started. """

        return time.perf_counter() - self.start_seconds
    

    def stop_time_formatted(self) -> tuple:
        """ Return a formatted time of (hours, minutes, seconds). Hopefully no one runs this for an hour. """

        seconds = self.stop_time()
        hours = int(seconds // 3600)
        seconds %= 3600
        minutes = int(seconds // 60)
        seconds %= 60
        return (hours, minutes, seconds)
    

    def cancel_scan(self, cancel_loud: bool = True) -> None:
        """ Cancel an ongoing scan. """

        if self.hint_scan_task:
            self.hint_scan_task.cancel()
        elif cancel_loud:
            logger.info("No active scan to cancel.")

    
    def hint_scan_done(self, task):
        h, m, s = self.stop_time_formatted()
        parts = []

        try:
            result = task.result()
            if result is not None:
                self.send_hint_graph(result)
            self.json_text.add_text(parts, "Scan completed after ")
        except asyncio.exceptions.CancelledError:
            self.json_text.add_text(parts, "Scan canceled after ")
        except Exception as e:
            logger.error("Hint Scan Error", exc_info=True)
            self.json_text.add_text(parts, "Scan interrupted after ")

        if h > 0:
            self.json_text.add_text(parts, f"{h}", type="color", color="red")
            self.json_text.add_text(parts, "h ")
        if m > 0:
            self.json_text.add_text(parts, f"{m}m ")
        
        self.json_text.add_text(parts, f"{s:.3f}s.")
        self.json_text.print_parts(parts)
        self.hint_scan_task = None
        self.single_scan = False


    def get_graph_key(self):
        return f"hint_graphs_{self.team}"

    
    def make_gui(self):
        gui = super().make_gui()
        gui.base_title = f"{HG_NAME} {HG_VERSION} / AP Client" # AP version renders next to this by default
        return gui


    def on_package(self, cmd, args):
        super().on_package(cmd, args)

        #if cmd == "RoomInfo":
            #self.seed_name = args["seed_name"]
        
        arg_keys = args.get("keys", [])
        if args.get("key"):
            arg_keys.append(args.get("key"))

        if cmd == "Connected":
            self.cancel_scan(False)
            self.collect_player_hints()
        
        elif cmd == "Retrieved" or cmd == "SetReply":
            for key in arg_keys:
                if key.startswith("_read_hints_"):
                    key_parts = key.split('_')

                    player_team = int(key_parts[3])
                    player_id = int(key_parts[4])

                    # This should always match.
                    if self.team == player_team:
                        self.hint_manager.add_player_hints(
                            player_id,
                            self.stored_data[f"_read_hints_{player_team}_{player_id}"],
                            self.slot_info,
                            self.location_names,
                            self.item_names
                        )
                    
                    # Graphs are explicitly designed to be tracked by the same team.
                    # This is an edge case that should never trigger, but could break the graph if it somehow does.
                    else:
                        logger.error(f"Something has gone wrong.")
                        logger.error(f"You're on team {self.team} but somehow received hints for team {player_team} from player {player_id}.")

            if self.debug_text:
                player_updates = []
                for key in arg_keys:
                    if self.get_graph_key() == key:
                        p_id = args.get("slot")
                        if p_id:
                            player_updates.append(p_id)
                
                if len(player_updates) > 0:
                    parts = []
                    self.json_text.add_text(parts, "[Graph Watch] Received update from: ")

                    for player_id in player_updates:
                        self.json_text.add_player(parts, player_id)
                        self.json_text.add_text(parts, ", ")
                    
                    parts.pop()
                    self.json_text.print_parts(parts)

            if self.get_graph_key() in arg_keys:
                self.update_graph()

                if self.export_file:
                    self.graph_builder.export_graph_json(self.export_file, self.watch_export)
                if self.export_raw_file:
                    self.export_raw_json(self.export_raw_file, self.watch_export)
                
                # Exit client if this is a single export and there's no scan running.
                if self.single_export and not self.single_scan:
                    self.exit_client()

            # Make sure room and hint data is fully loaded before running a scan.
            if f"_read_hints_{self.team}_{self.slot}" in self.stored_data:
                if self.single_scan and not self.hint_scan_task:
                    self.scan_hints()

                    async def wait_while_running(task):
                        while task and not task.done():
                            await asyncio.sleep(1)
                        
                        # Give a chance for the single hint export to run its task and close on its own.
                        if self.single_export:
                            await asyncio.sleep(5)
                    
                    def exit_on_finish(task):
                        self.exit_client()
                        
                    if not self.watch_export:
                        single_scan_task = asyncio.create_task(wait_while_running(self.hint_scan_task))
                        single_scan_task.add_done_callback(exit_on_finish)

    
    def collect_player_hints(self):
        self.hint_manager.reset_hints(self.player_names)

        # player ID < 1 is reserved for Archipelago, and we already get notified for our own hints
        hint_keys = [self.get_graph_key()] + [
            f"_read_hints_{self.team}_{id}"
            for id in self.slot_info.keys()
            if id > 0 and id != self.slot
        ]
        
        Utils.async_start(self.send_msgs([{
            "cmd": "SetNotify",
            "keys": hint_keys,
        },{
            "cmd": "Get",
            "keys": hint_keys,
        }]))

    
    def disconnect(self, *args):
        self.cancel_scan(False)
        return super().disconnect(*args)


    def exit_client(self):
        self.exit_event.set()
    

    def export_raw_json(self, json_file: str, export_watch: bool = False) -> None:
        """ Export the graph with raw ids to a JSON file to use with external tracking or graphing scripts. """

        if not self.tracker_core.player_id or not self.tracker_core.get_current_world():
            logger.error("Please connect to a slot before exporting a graph.")
            return
        
        prefix = ""
        if export_watch:
            prefix = "[Graph Watch] "
        
        j = self.stored_data.get(self.get_graph_key())
        if j is None or len(j) == 0:
            logger.info(f"{prefix}No stored graph data.")
            return
        
        with open(json_file, "w") as f:
            json.dump(j, f, cls=CompactJSONEncoder, max_indent=3)
            logger.info(f"{prefix}Exported raw graph ids to {json_file}")


    def scan_hints(self, depth_search: int = None, max_search: int = None, only_progression: bool = None, only_priority: bool = None) -> None:
        if not self.tracker_core.player_id or not self.tracker_core.get_current_world():
            logger.error("Please connect to a slot before scanning hints.")
            return

        if self.hint_scan_task:
            logger.info("Scan already in progress. To start a new scan, cancel the current one with /cancel_scan")
        
        else:
            if not depth_search:
                depth_search = self.scan_depth
            if not max_search:
                max_search = self.scan_max
            if only_progression is None:
                only_progression = self.only_progression
            if only_priority is None:
                only_priority = self.only_priority

            self.start_time()
            self.hint_scan_task = asyncio.create_task(self.graph_builder.build_local_graph(
                self.updateTracker(),
                self.slot,
                depth_search=depth_search,
                max_search=max_search,
                only_progression=only_progression,
                only_priority=only_priority
            ))
            self.hint_scan_task.add_done_callback(self.hint_scan_done)


    def clear_hint_graph(self) -> None:
        self.send_hint_graph()


    def send_hint_graph(self, local_edges: list = []) -> None:
        server_graph = self.stored_data.get(self.get_graph_key())
        if server_graph:
            server_edges = server_graph.get(str(self.slot), [])
        else:
            server_edges = []

        # Sending an update with no changes to the graph key will always notify the key even if it doesn't change.
        # The server graph is redrawn on notify, so this prevents unnecessary updates.
        if local_edges == server_edges:
            logger.info("Local graph matches the server graph. No update sent.")
            return

        if len(local_edges) > 0:
            logger.info("Sending hint graph.")
            msg_operations = [{
                "operation": "update",
                "value": {str(self.slot): local_edges}
            }]
        
        else:
            logger.info("Clearing hint graph.")
            msg_operations = [{
                "operation": "pop",
                "value": str(self.slot)
            }]
        
        Utils.async_start(self.send_msgs([{
            "cmd": "Set",
            "key": self.get_graph_key(),
            "default": {},
            "want_reply": True,
            "operations": msg_operations
        }]))

    
    def update_graph(self):
        """ Update hint graph from server. """

        self.graph_builder.build_server_graph(self.stored_data.get(self.get_graph_key()))


async def main(args):
    ctx = GraphContext(args.connect, args.password)
    ctx.auth = args.name
    ctx.server_task = asyncio.create_task(server_loop(ctx), name="server loop")
    ctx.run_generator()
    
    # If any --scan argument was specified, run the startup scan.
    ctx.single_scan = args.scan
    if args.scan_depth:
        ctx.scan_depth = args.scan_depth
        ctx.single_scan = True
    if args.scan_max:
        ctx.scan_max = args.scan_max
        ctx.single_scan = True

    # If a scan wasn't specified on start, just treat these as the default settings for a manual scan.
    ctx.only_progression = args.progression
    ctx.only_priority = args.priority
    if args.all:
        ctx.only_progression = False
        ctx.only_priority = False

    if args.export:
        ctx.export_file = get_json_path(args.export)
        ctx.single_export = True
    if args.export_raw:
        ctx.export_raw_file = get_json_path(args.export_raw)
        ctx.single_export = True
    
    # Watch export overrides single exports.
    if args.watch:
        ctx.export_file = get_json_path(args.watch)
    if args.watch_raw:
        ctx.export_raw_file = get_json_path(args.watch_raw)
    if args.watch or args.watch_raw:
        ctx.single_export = False
        ctx.watch_export = True
    
    ctx.debug_text = args.debug
    ctx.graph_builder.test_custom_hints = args.custom
    ctx.graph_builder.verbose_scanning = args.verbose

    if gui_enabled:
        ctx.run_gui()
    ctx.run_cli()

    await ctx.exit_event.wait()
    await ctx.shutdown()


def launch(*args):
    import colorama

    parser = get_base_parser(description=f"{HG_NAME} Client")
    parser.add_argument("--name", default=None, help="Slot Name to connect as.")
    parser.add_argument("--scan", action="store_true", default=False, help="Run a single hint scan for all items.")
    parser.add_argument("--scan-depth", type=int, metavar="DEPTH", default=None, help=f"Run a single hint scan at this search depth. (Default: {DEFAULT_SCAN_DEPTH})")
    parser.add_argument("--scan-max", type=int, metavar="MAX_ITEMS", default=None, help=f"Scan up to this number of hint combinations. (Default: {DEFAULT_SCAN_MAX})")
    parser.add_argument("--progression", action="store_false", default=True, help="Toggle scanning only for progression hints. (Default: True)")
    parser.add_argument("--priority", action="store_true", default=False, help="Toggle scanning only for priority hints. (Default: False)")
    parser.add_argument("--all", action="store_true", default=False, help="Enable scanning for all hints. Otherwise, use defaults.")
    parser.add_argument("--export", metavar="FILE", default=None, help="Export hint graph as a JSON file with plain names.")
    parser.add_argument("--export-raw", metavar="FILE", default=None, help="Export raw hint graph as a JSON file with Archipelago IDs for debugging.")
    parser.add_argument("--watch", metavar="FILE", default=None, help="Watch the hint graph and export updates to a JSON file.")
    parser.add_argument("--watch-raw", metavar="FILE", default=None, help="Watch the raw hint graph ids and export updates to a JSON file.")
    parser.add_argument("--debug", action="store_true", default=False, help="Enable debug text. (Currently just lets you see which player sent a graph update.)")
    parser.add_argument("--verbose", action="store_true", default=False, help="Enable verbose scan output.")
    parser.add_argument("--custom", action="store_true", default=False, help="Test the preset custom hints. (Only a couple games currently supported.)")
    parser.add_argument("url", nargs="?", help="Archipelago connection url")
    args = parser.parse_args(args)

    if args.url:
        import urllib.parse as parse
        url = parse.urlparse(args.url)

        # Pass a url scheme if one doesn't exist or the url didn't parse correctly.
        if not url.scheme or not url.netloc:
            url = parse.urlparse(f"archipelago://{args.url}")

        if url.netloc:
            args.connect = url.netloc
            if url.username:
                args.name = parse.unquote(url.username)
            if url.password:
                args.password = parse.unquote(url.password)

    # use colorama to display colored text highlighting on windows
    colorama.init()

    asyncio.run(main(args))
    colorama.deinit()
