from __future__ import annotations
import json
from pathlib import Path

from worlds.AutoWorld import World
from worlds.LauncherComponents import Component, components, Type, launch as launch_component, icon_paths

from Utils import tuplize_version, user_path


HG_NAME = "AP Hint Graph"
HG_VERSION = "0.3.0"
HG_VERSION_TUPLE = tuplize_version(HG_VERSION)

HG_KEY = "hint_graph"
HG_FOLDER = user_path(HG_KEY)


def launch_client(*args):
    from Utils import messagebox

    extract_files()
    
    try:
        import worlds.tracker
        from .Client import launch

        launch_component(launch, name=HG_NAME, args=args)

    except ModuleNotFoundError as exc_module:
        if exc.name and exc.name.startswith("worlds.tracker"):
            messagebox(
                "Missing Universal Tracker",
                f"{HG_NAME} requires Universal Tracker (tracker.apworld) to be installed.",
                error=True,
            )
            return
        raise
    
    except NameError as exc_name:
        messagebox(f"Failed to import: {exc_name.name}", str(exc_name), error=True)
        raise

    except Exception as exc:
        messagebox("Launch error", str(exc), error=True)
        raise


#  Create hint_graph folder, extract scripts, and extract necessary dependencies.
#  During initial testing more dependencies and wheel imports were used. Currently reduced to just networkx.
def extract_files():
    path_hg = Path(HG_FOLDER)
    path_hg.mkdir(parents=True, exist_ok=True)
    path_apworld = str(Path(__file__).parent.parent)
    path_scripts = path_hg / "scripts"

    try:
        # Wheel import isn't necessary if running from source.
        import networkx as nx
        has_dependencies = True
    except:
        has_dependencies = False
    
    import atexit
    import shutil
    import sys
    import tempfile
    import zipfile

    
    if path_apworld.endswith(".apworld"):
        print(f"Extracting scripts to {path_scripts}")
        with zipfile.ZipFile(path_apworld, "r") as ap_archive:
            path_AP = Path(user_path())
            for file in ap_archive.namelist():
                if not file.endswith("/") and file.startswith(f"{HG_KEY}/scripts/"):
                    destination = path_AP / file
                    if destination.exists():
                        print(f"Skipping existing file: {file}")
                    else:
                        print(f"Extracting: {file}")
                        ap_archive.extract(file, path_AP)
    else:
        print(f"Copying scripts to {path_scripts}")
        path_source = Path(__file__).parent / "scripts"

        def copy_missing_file(src, dst):
            file = Path(src).relative_to(path_source.parent)
            if Path(dst).exists():
                print(f"Skipping existing file: {file}")
                return dst
            print(f"Copying: {file}")
            return shutil.copy2(src, dst)

        shutil.copytree(
            path_source,
            path_scripts,
            dirs_exist_ok=True,
            copy_function=copy_missing_file,
        )
    
    if has_dependencies:
        return

    print("Installing networkx.")
    wheels = ["networkx-3.7-py3-none-any.whl"]
    wheel_files = []
    tmp_prefix = "ap.hint_graph."
    tmp_dir = tempfile.mkdtemp(prefix=tmp_prefix)

    path_dependencies = Path(__file__).parent / "dependencies"
    path_extracted = Path(tmp_dir) / "hint_graph" / "dependencies"

    # clean up temp dir when Archipelago closes
    atexit.register(shutil.rmtree, tmp_dir, ignore_errors=True)
    
    if path_apworld.endswith(".apworld"):
        with zipfile.ZipFile(path_apworld, "r") as ap_archive:
            for file in ap_archive.namelist():
                if file.startswith("hint_graph/dependencies/"):
                    ap_archive.extractall(path=tmp_dir, members=[file])
            wheel_files = [ path_extracted / wheel for wheel in wheels ]
            
    else:
        sys.path.append(str(path_dependencies))
        wheel_files = [ path_dependencies / wheel for wheel in wheels ]
    
    for wheel in wheel_files:
        with zipfile.ZipFile(str(wheel), "r") as wheel_archive:
            wheel_archive.extractall(path=str(path_extracted))
    
    sys.path.append(str(path_extracted))


icon_paths["graph_ico"] = f"ap:{__name__}/icon.png"
components.append(
    Component(
        HG_NAME,
        "GraphClient",
        func=launch_client,
        icon="graph_ico",
        component_type=Type.CLIENT,
        supports_uri=True
    )
)


def get_full_path(filename: str) -> str:
    """ If no folder is specified, default to the hint_graph folder. """
    
    file = Path(filename)
    if file.parent == Path(".") or not file.anchor:
        file = Path(HG_FOLDER) / file
    return str(file)


def get_json_path(json_file: str) -> str:
    """ Ensure the file is always a JSON extension. """
    
    if json_file[-5:].lower() != ".json":
        json_file += ".json"
    return get_full_path(json_file)

class HintGraphWorld(World):
    game = HG_NAME
    hidden = True
    item_name_to_id = {}
    location_name_to_id = {}
    

#
#   https://gist.github.com/jannismain/e96666ca4f059c3e5bc28abb711b5c92
#   
#   Added support for sets and max_indent.
#     - Sets are converted to lists for JSON compatibility.
#     - max_indent is the maximum indentation level. (default is 3)
#   
class CompactJSONEncoder(json.JSONEncoder):
    """A JSON Encoder that puts small containers on single lines."""

    CONTAINER_TYPES = (list, set, frozenset, tuple, dict)
    """Container datatypes include primitives or other containers."""

    MAX_WIDTH = 70
    """Maximum width of a container that might be put on a single line."""

    MAX_ITEMS = 10
    """Maximum number of items in container that might be put on single line."""

    def __init__(self, *args, **kwargs):
        # using this class without indentation is pointless
        if kwargs.get("indent") is None:
            kwargs["indent"] = 4
        # max_indent isn't a valid parent argument
        if kwargs.get("max_indent"):
            self.max_indent = kwargs.pop("max_indent")
        else:
            self.max_indent = 3
        super().__init__(*args, **kwargs)
        self.indentation_level = 0

    def encode(self, o):
        """Encode JSON object *o* with respect to single line lists."""
        if isinstance(o, (list, set, frozenset, tuple)):
            return self._encode_list(o)
        if isinstance(o, dict):
            return self._encode_object(o)
        return json.dumps(
            o,
            skipkeys=self.skipkeys,
            ensure_ascii=self.ensure_ascii,
            check_circular=self.check_circular,
            allow_nan=self.allow_nan,
            sort_keys=self.sort_keys,
            indent=self.indent,
            separators=(self.item_separator, self.key_separator),
            default=self.default if hasattr(self, "default") else None,
        )

    def _encode_list(self, o):
        if self._put_on_single_line(o):
            return "[" + ", ".join(self.encode(el) for el in o) + "]"
        self.indentation_level += 1
        output = [self.indent_str + self.encode(el) for el in o]
        self.indentation_level -= 1
        return "[\n" + ",\n".join(output) + "\n" + self.indent_str + "]"

    def _encode_object(self, o):
        if not o:
            return "{}"

        # ensure keys are converted to strings
        o = {str(k) if k is not None else "null": v for k, v in o.items()}

        if self.sort_keys:
            o = dict(sorted(o.items(), key=lambda x: x[0]))

        if self._put_on_single_line(o):
            return (
                "{ "
                + ", ".join(
                    f"{self.encode(k)}: {self.encode(el)}" for k, el in o.items()
                )
                + " }"
            )

        self.indentation_level += 1
        output = [
            f"{self.indent_str}{self.encode(k)}: {self.encode(v)}" for k, v in o.items()
        ]
        self.indentation_level -= 1

        return "{\n" + ",\n".join(output) + "\n" + self.indent_str + "}"

    def iterencode(self, o, **kwargs):
        """Required to also work with `json.dump`."""
        return self.encode(o)

    def _put_on_single_line(self, o):
        if self.indentation_level >= self.max_indent:
            return True
        
        return (
            self._primitives_only(o)
            and len(o) <= self.MAX_ITEMS
            and len(str(o)) - 2 <= self.MAX_WIDTH
        )

    def _primitives_only(self, o: list | set | tuple | dict):
        if isinstance(o, (list, set, tuple)):
            return not any(isinstance(el, self.CONTAINER_TYPES) for el in o)
        elif isinstance(o, dict):
            return not any(isinstance(el, self.CONTAINER_TYPES) for el in o.values())

    @property
    def indent_str(self) -> str:
        if isinstance(self.indent, int):
            return " " * (self.indentation_level * self.indent)
        elif isinstance(self.indent, str):
            return self.indentation_level * self.indent
        else:
            raise ValueError(
                f"indent must either be of type int or str (is: {type(self.indent)})"
            )
