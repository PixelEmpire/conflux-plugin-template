# How a plugin runs

## Loading

When Conflux starts (the app, Conflux inside a DCC, the notification sender, or a farm node running a job), its
Plugin Manager:

1. **Finds plugins**: every folder with a `plugin.json` in each plugin path (built in, studio paths and
   `CONFLUX_PLUGIN_PATH`, the studio's supplied plugins folder, the current project's `_pipeline/plugins`). When two
   have the same id, the later path wins, unless the project pins a version.
2. **Checks each one**: is it for this app (`dccs`)? Is it enabled for the current project? Is everything it needs
   here (`min_conflux`, `requires_tools`, `requires_packages`)?
3. **Loads it**: puts the plugin's folder on `sys.path`, imports the entry file and calls `register(conflux)`.

`conflux` is a `PluginContext` made for your plugin alone. Keep using it after `register()` returns (pass it to
your widgets and callbacks); never make your own.

## What register() should do

Register things, and nothing slow:

- **Do:** call `add_tool`, `add_tab`, `on(...)` and the rest; build widgets; read settings.
- **Don't:** scan folders, call web services, open big files or wait for anything. Conflux loads every plugin
  before it shows its window, so a slow `register()` slows down every start, in every DCC. Do slow work when the
  user asks for it (a tool, an action), or in a job.

If `register()` raises, Conflux removes whatever the plugin had registered, marks it **Failed**, shows the error in
the Plugin Manager and carries on. A broken plugin never stops Conflux.

## The same code, different places

`register()` runs separately in every Conflux process: the app, each DCC's Conflux, the sender, every farm node.
Use `conflux.dcc` to decide what to register:

```python
if conflux.dcc == "service":
    return  # headless: no widgets
if conflux.dcc == "houdini":
    ...
```

Tools and actions take `dccs=[...]` for the same purpose, which is usually simpler.

Each process has its own copy of the plugin: a Python variable set in the app isn't seen by Houdini's Conflux. To
share something, save it (settings, the database) or raise a notification.

## Reloading

**Reload Plugins** in the Plugin Manager (or enabling and disabling a plugin) unloads it: Conflux removes its tabs,
tools, actions, settings pages, event handlers, permissions, publish folders, before-launch steps, job kinds and
notification channels. Then `register()` is called again.

Python keeps imported modules in `sys.modules`. Conflux forgets every module loaded from the plugin's folder when
it unloads it, so edited files are read again. `_fresh_modules()` at the top of `plugin.py` also forgets the
plugin's package if it was imported from somewhere else (an older copy of the plugin in another plugin path, or a
test). Keep it when you write your own plugin: it costs nothing.

Anything your plugin starts itself, such as a thread, a timer or a file watcher, isn't stopped for you. Prefer
Conflux's own mechanisms (events, jobs) to running your own background work.

## Errors while running

Conflux catches errors in tools and actions, logs them and shows a message. Event handlers run inside Conflux's
event bus: catch errors in your handlers (see `events.py`), so one unexpected payload doesn't interrupt the others.

`conflux.logger` writes to the Conflux log panel (and log file), under `Conflux.<plugin id>`. Use `info` for things
the user did, `warning` for problems they should know about, and `debug` for detail.
