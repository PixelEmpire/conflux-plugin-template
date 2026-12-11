# Launching DCCs

Code: [`launch.py`](../example_plugin/example_plugin_lib/launch.py), [`dcc/houdini`](../example_plugin/dcc/houdini).

When Conflux starts a DCC (from the launcher, a task, or opening a scene), it builds the DCC's environment: the
project's variables, the pipeline context, Conflux on `PYTHONPATH`, the DCC's Conflux startup folder and the task's
workspace. Then it runs plugins' **before-launch steps**.

```python
conflux.before_launch("*", add_context)                # every DCC
conflux.before_launch("houdini", add_houdini_folder)   # only Houdini

def add_context(env, dcc_name, context):
    if context is not None:
        env["CONFLUX_EXAMPLE_PLUGIN_CONTEXT"] = context.label()
```

| Argument | |
| --- | --- |
| `env` | The environment dict. Change it in place (or return a new dict). |
| `dcc_name` | `"houdini"`, `"blender"`, `"nuke"`, `"maya"`, ... |
| `context` | The `PipelineContext` it's opened in (`project_name`, `project_root`, `entity_type`, `sequence`, `shot`, `asset_type`, `asset_name`, `department`, `task`, `label()`), or `None` |

The step runs on the computer that launches the DCC, before the DCC exists: you can't use `hou` or `bpy` here.
A failing step is logged and never stops the DCC from starting.

## Typical uses

- Renderer and licence server variables (`RLM_LICENSE`, `ARNOLD_PLUGIN_PATH`, ...), from studio settings.
- Your plugin's own DCC files: digital assets, shelves, gizmos, startup scripts.
- Values scripts inside the DCC read: the example sets `CONFLUX_EXAMPLE_PLUGIN_CONTEXT` and
  `CONFLUX_EXAMPLE_PLUGIN_PROJECT`.

## Path lists

Variables that hold several paths (`PATH`, `PYTHONPATH`, `NUKE_PATH`, `MAYA_MODULE_PATH`...) need the OS's separator
(`;` on Windows, `:` elsewhere). Use Conflux's helper, which also skips duplicates:

```python
from core.dcc_launcher import prepend_path
prepend_path(env, "NUKE_PATH", os.path.join(PLUGIN_DIR, "dcc", "nuke"))
```

`HOUDINI_PATH` is special: it ends with `&`, which stands for Houdini's own folders and must stay last. The
example's `add_houdini_folder()` adds the plugin's `dcc/houdini` after Conflux's startup folder and keeps `&` last.

## Shipping DCC files

Keep files that belong to a DCC in `dcc/<dcc>/` inside your plugin, and put that folder on the DCC's path in a
before-launch step. For Houdini that means `otls/` (digital assets), `toolbar/` (shelves), `scripts/` (event
scripts) and `pythonX.Ylibs/`; see [`dcc/houdini/README.md`](../example_plugin/dcc/houdini/README.md).

Only DCCs started **from Conflux** get these steps. If artists sometimes start a DCC another way, say so in your
plugin's README.
