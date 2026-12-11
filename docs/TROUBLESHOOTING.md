# Troubleshooting

Start in the **Plugin Manager**: select your plugin to see its state, folder, source and any error. The Conflux log
panel shows what happened while loading (`Loaded plugin: ...`, `Plugin '...' failed to load: ...`).

## It isn't listed

- **Wrong folder in the plugin path.** Conflux looks for plugin folders *inside* each plugin path. Point
  `CONFLUX_PLUGIN_PATH` at the folder that holds `my_tool/`, not at `my_tool/` itself.
- **The environment variable isn't seen.** Conflux reads `CONFLUX_PLUGIN_PATH` when it starts: restart it. On
  Windows, open a new terminal or sign out and in after setting it; on macOS, apps started from the Dock need
  `launchctl setenv`.
- **`plugin.json` is missing or misnamed.** It must be exactly `plugin.json` in the plugin folder.
- **Another plugin has the same id** in a later folder and replaced it. The log says "Plugin 'x' from ... replaces
  the one in ...".

## Failed

The details show the error and traceback. Common causes:

| Error | Cause | Fix |
| --- | --- | --- |
| `ModuleNotFoundError: No module named 'hou'` (or `bpy`, `nuke`) | A DCC module imported at the top of a file | Import it inside the function that uses it |
| `ModuleNotFoundError: No module named 'my_tool_lib'` | The helper package was renamed by hand, or `__init__.py` is missing | Check the folder name matches the imports, and `__init__.py` exists |
| `ModuleNotFoundError: No module named 'PySide6'` (or `PyQt5`) | Qt imported directly | Import from `qtpy` |
| `ValueError: ... is one of Conflux's own permissions` | A permission named like Conflux's | Start it with your plugin id |
| `plugin.json can't be read` | Invalid JSON (often a trailing comma) | Fix the JSON |

## Needs something

The plugin's manifest asks for something this computer doesn't have: a newer Conflux, a program or a Python
package. The details list each one. Install it, set the program in Preferences > Tributaries, or lower the
requirement if it isn't really needed.

## Not in this app

The current app isn't in the manifest's `dccs`. Add it if the plugin should load there.

## Loaded, but something doesn't show

- **A tool:** limited to other DCCs (`dccs`), or the user doesn't have its `permission`.
- **An action:** wrong `target`, the user lacks the permission, or `enabled` returns `False` (it's then greyed out).
- **A settings page:** project pages need an open project to edit; other pages are read-only for people without the
  scope's permission.
- **A notification:** the actor never gets their own `conflux.notify`; the recipient may have muted the kind; an
  outside channel must be switched on in Preferences > Notifications.
- **A job:** its executor isn't registered on this computer (the job stays queued and says why); farm nodes need
  the plugin in a plugin path they can reach, with `service` in `dccs`.
- **A publish check:** it's in another host's folder, its `product_types` don't match, or a project setting turned it
  off.
- **A before-launch step:** only DCCs started from Conflux get it.

## My changes don't show after Reload

- Make sure you saved, and that Conflux loads the copy you're editing (the plugin's **Folder** in the Plugin
  Manager).
- Keep `_fresh_modules()` at the top of `plugin.py`.
- Some things are only read at start-up (the notification sender, DCCs already running): restart those.
