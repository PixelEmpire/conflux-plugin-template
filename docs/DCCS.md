# Working inside DCCs

Conflux runs inside Houdini, Blender, Nuke and Maya as well as on its own. Your plugin loads in each app listed in
its manifest's `dccs`, with the same `register()`.

## Knowing where you are

| | |
| --- | --- |
| `conflux.dcc` | `"standalone"`, `"houdini"`, `"blender"`, `"nuke"`, `"maya"` or `"service"` |
| `conflux.host` | Scene operations in the current app (below) |
| `conflux.project` | The current project, or `None` |
| `example_plugin_lib.context.current_context()` | The current `PipelineContext`: project, shot or asset, department, task |

## The host

`conflux.host` works the same in every DCC, so most scene code doesn't need to know which DCC it's in:

| Method | |
| --- | --- |
| `host.current_file()` | The open scene's path, or `None` |
| `host.open_file(path)`, `host.save_file(path)`, `host.new_scene()` | Scene operations |
| `host.has_unsaved_changes()` | Whether the scene needs saving |
| `host.scene_extensions` | The DCC's scene file extensions |
| `host.scene_shot_settings()`, `host.apply_shot_settings(settings)` | Frame range, fps, resolution |

In the Conflux app, `host` is the standalone host: there's no scene.

## DCC-only code

When you need the DCC's own API:

1. **Limit where it's offered:** `dccs=["houdini"]` on the tool or action, or `if conflux.dcc == "houdini":`.
2. **Import the DCC's module inside the function**, never at the top of a file: `hou`, `bpy`, `nuke` and `maya.cmds`
   only exist in their own app, and a top-level import would stop the plugin loading everywhere else.

```python
conflux.add_tool(ids.TOOL_BLENDER_NOTE, "Context Note", lambda: add_blender_note(conflux), dccs=["blender"])

def add_blender_note(conflux):
    import bpy
    text = bpy.data.texts.get("conflux_context") or bpy.data.texts.new("conflux_context")
    ...
```

Put DCC-only publish checks in `publish/<dcc>/` ([Publish plugins](PUBLISHING.md)) and DCC files in
`dcc/<dcc>/` ([Launching DCCs](LAUNCHING_DCCS.md)).

## Qt inside DCCs

Each DCC has its own Qt. Import through `qtpy` ([Tabs and the Conflux look](TABS_AND_UI.md#qt-always-qtpy)) and
don't create a `QApplication`: the DCC (or Conflux) already has one. Show messages with `ui.dialogs`, not Qt's
static helpers (`QMessageBox.warning`, `QInputDialog.getText`): those come out in the DCC's look, while
`ui.dialogs` applies the Conflux theme first. Call `ui.theme.apply_theme(widget)` on windows of your own.

## Python packages inside DCCs

DCCs run their own Python, often a different version from Conflux's. List the packages your plugin needs in
`requires_packages`. Conflux installs its packages per DCC version, and studios can share package folders through
Tributaries. Keep to the standard library where you reasonably can.

## Testing DCC code

Tests run in plain Python, without the DCC. Test DCC-only code by putting a stand-in module in `sys.modules`, as
`test_houdini_check_only_loads_in_houdini` does for `hou`, and test the rest by loading the plugin with a fake host
(`fake_host("houdini")` in `tests/test_plugin.py`). Then try it in the real DCC before you release.
