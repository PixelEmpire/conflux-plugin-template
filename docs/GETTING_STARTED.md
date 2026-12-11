# Getting started

This guide takes you from nothing to your own plugin loaded in Conflux, with a tool you wrote. It takes about
fifteen minutes.

## What you need

- **Conflux 1.0 or newer**, working on your computer (you can sign in and open a project).
- **Python 3.10 or newer** to run the rename script and the tests. Conflux's own Python is fine.
- **Git**, if you want to keep your plugin in a repository (recommended).
- A text editor. Any editor works; one that understands Python (VS Code, PyCharm) helps.

## 1. Get your copy

**With GitHub (recommended):** open the template's page, press **Use this template > Create a new repository**,
name it (e.g. `my-tool`), then clone it:

```
git clone https://github.com/<you>/my-tool.git
```

**Without GitHub:** press **Code > Download ZIP** on the template's page and unpack it anywhere.

Keep the copy somewhere you'll find it, e.g. `C:\Users\you\Documents\GitHub\my-tool` or `~/dev/my-tool`. During
development Conflux loads the plugin straight from this folder.

## 2. Make it yours

From the copy's folder, run:

```
python tools/new_plugin.py my_tool "My Tool" --author "My Studio"
```

| Argument | Meaning |
| --- | --- |
| `my_tool` | The plugin's **id**: lower case letters, digits and underscores. It's permanent: settings, project configs and permissions are saved under it. |
| `"My Tool"` | The name people see in the Plugin Manager, tabs and Preferences. |
| `--author` | You or your studio. |
| `--summary` | One line about what it does (you can change it later in `plugin.json`). |
| `--group` | Its category, e.g. Tools, Publishing, Farm, Notifications. |
| `--repository` | Where its code lives, shown in the Plugin Manager. |
| `--dry-run` | Only lists what would change. |

The script renames `example_plugin/` to `my_tool/`, its helper package to `my_tool_lib/`, and every id, permission,
notification kind and environment variable to start with your id. It sets the version to `0.1.0` and starts a new
changelog. Run it once, before you change anything else. Commit the result:

```
git add -A
git commit -m "Start My Tool from the Conflux plugin template"
```

## 3. Point Conflux at it

Conflux looks for plugins in several folders (see [Sharing](SHARING.md#where-conflux-looks)). While you develop,
add **the folder that holds `my_tool/`** (your clone, not `my_tool/` itself) to the `CONFLUX_PLUGIN_PATH`
environment variable. Folders in it that have no `plugin.json`, such as `docs/` and `tests/`, are ignored.

**Windows** (PowerShell, for your account; open a new terminal or sign out and in afterwards):

```powershell
[Environment]::SetEnvironmentVariable("CONFLUX_PLUGIN_PATH", "C:\Users\you\Documents\GitHub\my-tool", "User")
```

**Linux** (add to `~/.bashrc` or `~/.profile`):

```bash
export CONFLUX_PLUGIN_PATH="$HOME/dev/my-tool"
```

**macOS** (add to `~/.zshrc`; for Conflux started from the Dock, also run `launchctl setenv CONFLUX_PLUGIN_PATH
"$HOME/dev/my-tool"`):

```bash
export CONFLUX_PLUGIN_PATH="$HOME/dev/my-tool"
```

Several folders are separated like `PATH`: `;` on Windows, `:` on Linux and macOS.

**For the whole studio**, add the folder to `plugin_paths:` in Conflux's `config/global_config.yaml` instead, using
a shared path every computer can reach. See [Sharing](SHARING.md).

## 4. See it in Conflux

Start Conflux (restart it if it was open, so it picks up the environment variable) and open a project.

1. **Plugin Manager**: *My Tool* is listed as **Loaded**, source **Studio**. If it says **Failed** or **Needs
   something**, select it to see why, and see [Troubleshooting](TROUBLESHOOTING.md).
2. **My Tool tab**: shows the project, where Conflux is running, a greeting you can change and the events Conflux
   reports as you work.
3. **Tools panel**: **Say Hello**.
4. **Right-click** a published file (**Copy Path**), a version on the Media tab (**Write Checksums**, for leads,
   supervisors and admins) or a shot (**Show Frame Range**).
5. **Preferences > Plugins**: *My Tool* (studio), *My Tool (project)* and *My Tool (me)*.
6. **Launch Houdini** from Conflux: the Conflux Tools window and the Conflux shelf have **Context Note**.

If the plugin doesn't show in a project, it may be disabled there: in the Plugin Manager, select it and press
**Enable**.

## 5. Add your first tool

Open `my_tool/my_tool_lib/tools.py`. Add an id for the new tool to `ids.py`:

```python
TOOL_OPEN_FOLDER = f"{PLUGIN_ID}.open_folder"
```

Then add the tool in `tools.py`'s `register()`, and the function it runs:

```python
def register(conflux):
    ...
    conflux.add_tool(ids.TOOL_OPEN_FOLDER, "Open Project Folder", lambda: open_project_folder(conflux),
                     icon="icon.svg", tooltip="Opens the current project's folder in your file browser")


def open_project_folder(conflux):
    from qtpy.QtCore import QUrl
    from qtpy.QtGui import QDesktopServices
    from ui import dialogs
    if conflux.project is None:
        dialogs.warn(None, "My Tool", "Open a project first.")
        return
    QDesktopServices.openUrl(QUrl.fromLocalFile(conflux.project.path))
```

Save, go to the Plugin Manager and press **Reload Plugins**. **Open Project Folder** appears in the Tools panel. It
works on every OS because `QDesktopServices` opens the OS's own file browser and `conflux.project.path` is already
this computer's path.

Add a test for it in `tests/test_plugin.py` (see [Testing](TESTING.md)) and commit.

## 6. Remove what you don't need

Each feature is one line in `plugin.py` and one module. To remove the checksum job, for example:

1. Delete `job_kinds.register(conflux)` and `executors.register(conflux)` in `plugin.py`, and the action that uses
   them in `actions.py`.
2. Delete `job_kinds.py` and `executors.py`, and their ids in `ids.py`.
3. Delete their tests, then run the tests: anything still using them shows up straight away.

If your plugin doesn't need to run headless (no job kind, no notification channel), remove `"service"` from
`dccs` in `plugin.json`, and the early `return` for it in `plugin.py`.

Before you share your plugin, go through [Standards](STANDARDS.md).

## Next

- [How a plugin runs](HOW_PLUGINS_RUN.md): when `register()` is called, and what reloading does.
- The guide for each feature you'll use (the [index](README.md)).
- [Testing](TESTING.md) and [Sharing](SHARING.md).
