# Houdini files shipped with the plugin

`launch.py` puts this folder on `HOUDINI_PATH` before Houdini starts from Conflux, so Houdini loads what you keep
here like any other Houdini path folder:

| Folder | What Houdini loads from it |
| --- | --- |
| `otls/` | Digital assets (`.hda`) |
| `toolbar/` | Shelves (`.shelf`) |
| `scripts/` | Event scripts, e.g. `scripts/456.py` (runs when a scene is loaded) |
| `python3.11libs/` | Python modules importable inside Houdini (use your Houdini's Python version) |

Keep Python that talks to Conflux in the plugin itself (tools, publish checks); keep Houdini-only files here.
Other DCCs work the same way: add a folder (`dcc/nuke`, `dcc/maya`) and a `before_launch` step for it.
