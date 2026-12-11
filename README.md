# Conflux plugin template

A working Conflux plugin that uses every part of the plugin API. Start your own plugin from it, or read it to see
how something is done.

- **Every feature in its own small module.** `plugin.py` calls each one, so it reads like a table of contents. To
  drop a feature, delete its line.
- **Runs everywhere Conflux runs:** the Conflux app; Houdini, Blender, Nuke and Maya; and headless processes (the
  notification sender and farm nodes); on Windows, Linux and macOS.
- **One command makes it yours.** `tools/new_plugin.py` renames the id, folders and every name the plugin registers.
- **Tested.** Each feature has tests, and CI runs them on all three operating systems.

Needs Conflux 1.0 or newer. Free to copy and change without credit ([MIT No Attribution](LICENSE)).

## What it shows

| Feature | Where you see it | Code | Guide |
| --- | --- | --- | --- |
| Tools, some only in one DCC | Tools panel, Conflux Tools window, Houdini shelf | [`tools.py`](example_plugin/example_plugin_lib/tools.py) | [Tools and actions](docs/TOOLS_AND_ACTIONS.md) |
| Right-click actions | Published Files, Media tab cards, Shot tree | [`actions.py`](example_plugin/example_plugin_lib/actions.py) | [Tools and actions](docs/TOOLS_AND_ACTIONS.md) |
| A tab | Main window, or the Conflux window inside a DCC | [`tabs.py`](example_plugin/example_plugin_lib/tabs.py) | [Tabs and the Conflux look](docs/TABS_AND_UI.md) |
| Settings for the studio, a project and each user, plus a secret | Preferences > Plugins | [`settings_pages.py`](example_plugin/example_plugin_lib/settings_pages.py) | [Settings and secrets](docs/SETTINGS.md) |
| A permission | Hides the checksum action from artists | [`permissions.py`](example_plugin/example_plugin_lib/permissions.py) | [Permissions](docs/PERMISSIONS.md) |
| Notification kinds, a notification channel | The bell; Preferences > Notifications | [`notifications.py`](example_plugin/example_plugin_lib/notifications.py) | [Notifications](docs/NOTIFICATIONS.md) |
| A background job kind and an executor | Write Checksums on a version | [`job_kinds.py`](example_plugin/example_plugin_lib/job_kinds.py), [`executors.py`](example_plugin/example_plugin_lib/executors.py) | [Jobs and executors](docs/JOBS.md) |
| Publish checks (every host, Houdini only) | The publisher's results | [`publish/`](example_plugin/publish) | [Publish plugins](docs/PUBLISHING.md) |
| Before-launch steps, DCC files | Environment of DCCs started from Conflux | [`launch.py`](example_plugin/example_plugin_lib/launch.py), [`dcc/houdini`](example_plugin/dcc/houdini) | [Launching DCCs](docs/LAUNCHING_DCCS.md) |
| Events | The Events list on the tab | [`events.py`](example_plugin/example_plugin_lib/events.py) | [Events](docs/EVENTS.md) |
| Paths that work on every OS | Settings, job logs | [`paths.py`](example_plugin/example_plugin_lib/paths.py) | [Cross-OS paths](docs/CROSS_OS.md) |
| Ids in one place | | [`ids.py`](example_plugin/example_plugin_lib/ids.py) | [Standards](docs/STANDARDS.md) |

## Quick start

1. **Get a copy.** On GitHub, press **Use this template** to make your own repository, then clone it. You can also
   download the ZIP and unpack it.
2. **Make it yours:**
   ```
   python tools/new_plugin.py my_tool "My Tool" --author "My Studio"
   ```
3. **Point Conflux at it.** Add the folder you cloned (the one holding `my_tool/`) to `CONFLUX_PLUGIN_PATH`, or to
   `plugin_paths:` in Conflux's `config/global_config.yaml`.
4. **Start Conflux.** Open the **Plugin Manager**: your plugin is listed as **Loaded**, with its own tab and tools.
5. **Change something,** save, and press **Reload Plugins**.

[Getting started](docs/GETTING_STARTED.md) walks through every step on Windows, Linux and macOS, then adds a first
tool of your own.

## In this repository

```
example_plugin/              the plugin: this folder is what Conflux loads
    plugin.json              its manifest: id, name, version, where it runs, what it needs
    plugin.py                register(conflux): the table of contents
    icon.svg
    example_plugin_lib/      one module per feature
    publish/                 publish checks: common/ (every host), houdini/
    dcc/houdini/             Houdini files put on HOUDINI_PATH (digital assets, shelves)
tests/                       tests, run inside a Conflux checkout
tools/new_plugin.py          makes the template your own plugin
docs/                        the guides
.github/workflows/tests.yml  lint, then tests on Windows, Linux and macOS
```

[Project layout](docs/PROJECT_LAYOUT.md) explains every file.

## Documentation

Start with [Getting started](docs/GETTING_STARTED.md), then read the guide for each feature you need. The
[documentation index](docs/README.md) lists every guide. Before you share a plugin, go through
[Standards](docs/STANDARDS.md): it's the checklist a good Conflux plugin meets.

The full plugin API reference is Conflux's own `Documentation/PLUGINS.md`. These guides explain the same API by
example.

## Sharing your plugin

To install a plugin, copy its folder into a plugin path; there's nothing to build. [Sharing](docs/SHARING.md)
covers studio installs, per-project plugin folders, versions and Conflux compatibility. It also covers signed
packages and Conflux Exchange listings, for when you want installs and roll-backs from the Plugin Manager.

## Licence

[MIT No Attribution](LICENSE): copy it, change it, sell what you build on it, with no credit needed. Choose your own
plugin's licence (`license` in `plugin.json`) when you make it yours.
