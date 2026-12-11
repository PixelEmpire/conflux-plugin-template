# Tools and actions

Tools are commands people run on purpose. Actions are entries on the right-click menus of things Conflux shows.
Code: [`tools.py`](../example_plugin/example_plugin_lib/tools.py),
[`actions.py`](../example_plugin/example_plugin_lib/actions.py).

## Tools

```python
conflux.add_tool(id, label, callback, icon=None, tooltip="", dccs=None, shelf=True, permission=None)
```

| Argument | Meaning |
| --- | --- |
| `id` | Unique, starting with your plugin id: `"my_tool.open_folder"`. Shelves and scripts call the tool by it. |
| `label` | The button's text. Use title case and a verb: "Open Project Folder", "Submit to Farm...". End with "..." when it opens a dialog that asks for more. |
| `callback` | Called with no arguments. Use a lambda to pass `conflux`: `lambda: run(conflux)`. |
| `icon` | A file in the plugin folder (`"icon.svg"`, `"icons/submit.svg"`) or an absolute path. |
| `tooltip` | One sentence: what happens when you press it. |
| `dccs` | Only offer it in these apps, e.g. `["houdini"]`. `None`: everywhere the plugin loads. |
| `shelf` | Also put it on DCC shelves (Houdini today). `False` keeps it in the Tools window only. |
| `permission` | Hide it from people without this permission, e.g. `"PUBLISH"` or your own ([Permissions](PERMISSIONS.md)). |

Where tools appear:

| App | Where |
| --- | --- |
| Conflux app | The **Tools** panel |
| Inside a DCC | The **Conflux Tools** window |
| Houdini | Also the **Conflux** shelf, as `conflux_<id with dots made underscores>` (e.g. `conflux_example_plugin_houdini_note`) |

The example has three tools: **Say Hello** everywhere, and **Context Note** in Houdini (a sticky note in `/obj`) and
in Blender (a text block). They show the pattern for DCC-only tools: limit them with `dccs`, and import the DCC's
module inside the function:

```python
conflux.add_tool(ids.TOOL_HOUDINI_NOTE, "Context Note", lambda: add_houdini_note(conflux), dccs=["houdini"])

def add_houdini_note(conflux):
    import hou  # only here: the plugin also loads where there's no hou
    ...
```

### Good tools

- **Give feedback.** Show a message when the tool did something the user can't see (`ui.dialogs.info`), and say
  what to do when it can't run ("Open a project first.") rather than failing.
- **Check permissions in the callback too.** `permission` hides the button, but a shelf tool or script can still
  call it.
- **Don't block for long.** A tool runs on the UI thread. For work that takes more than a second or two, queue a job
  ([Jobs](JOBS.md)) or show progress.
- **Let errors surface.** Conflux catches exceptions from tools, logs them and shows the message. Raise with a clear
  message instead of hiding problems.

## Actions

```python
conflux.add_action(target, id, label, callback, permission=None, dccs=None, enabled=None)
```

| Target | Menu | `callback(items)` gets |
| --- | --- | --- |
| `shot` | Shot tree | `[ShotItem]`: `name`, `sequence`, `cut_in`, `cut_out`, `handles_head`, `handles_tail`, `fps`, `status`, ... |
| `asset` | Asset tree | `[asset dict]` |
| `version` | Media tab cards (every selected card) and Published Files versions | `[version dict]`: at least `id`; fetch the full version with `db_manager.get_product_version(id)` |
| `published_file` | Published Files file list | `[representation dict]`: `path` (this computer's), `name`, `role`, `frame_start`, `frame_end`, ... |
| `playlist` | Media tab Playlists menu | `[playlist dict]` |

`items` is always a list, since people can select several things. `enabled(items) -> bool` greys the entry out
when it doesn't apply, e.g. only one shot:

```python
conflux.add_action("shot", ids.ACTION_FRAME_RANGE, "Show Frame Range", lambda shots: show_frame_range(shots),
                   enabled=lambda shots: len(shots) == 1)
```

The example's actions:

| Action | Shows |
| --- | --- |
| **Copy Path** (published files) | Using a representation's path, and its portable form ([Cross-OS paths](CROSS_OS.md)) |
| **Write Checksums** (versions) | A permission, queuing a job ([Jobs](JOBS.md)), notifying the publisher ([Notifications](NOTIFICATIONS.md)), and `conflux.licence.check()` |
| **Show Frame Range** (shots) | Reading a `ShotItem`, and `enabled` |

A failing action is logged and shown in a message; it never stops Conflux.

## Choosing between a tool and an action

- It works on something the user has selected in Conflux (a shot, a version, a file): **action**.
- It works on the current scene, the current context or nothing in particular: **tool**.
- Both are fine: the example's checksums could also be a tool that works on the current context's latest version.
