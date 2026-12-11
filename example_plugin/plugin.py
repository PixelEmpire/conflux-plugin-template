"""
Example Conflux plugin: the template to start your own plugin from.

register(conflux) below is the only thing Conflux calls. It hands each feature to its own module in
example_plugin_lib/, so the plugin reads like a table of contents:

    ids.py               every id, permission, kind and setting name in one place
    permissions.py       conflux.add_permission                 a permission for some roles
    notifications.py     conflux.add_notification_kind / add_notification_channel / notify
    job_kinds.py         conflux.register_job_kind              work that runs in the background or on a farm
    executors.py         conflux.add_executor                   where that work runs
    publishing.py        conflux.add_publish_plugins            publish checks (publish/common, publish/houdini)
    launch.py            conflux.before_launch                  change a DCC's environment before it starts
    tools.py             conflux.add_tool                       commands, some only in one DCC
    actions.py           conflux.add_action                     right-click menu entries
    tabs.py              conflux.add_tab                        a panel in the main window or the DCC's Conflux window
    settings_pages.py    conflux.add_settings_page              Preferences > Plugins pages (user, studio, project)
    events.py            conflux.on                             reacting to what happens in Conflux
    paths.py             storage roots                          paths that work on Windows, Linux and macOS
    context.py           app_state                              where the user is working

To drop a feature, delete its line below (and its module). To try a change, save and press Reload Plugins in the
Plugin Manager. Documentation: docs/ in the template's repository (start with docs/GETTING_STARTED.md).
"""

import sys

PACKAGE = "example_plugin_lib"


def _fresh_modules():
    """
    Forgets this plugin's helper modules from an earlier load, so the code below is always this folder's.

    Python keeps imported modules in sys.modules. Conflux forgets the modules loaded from the plugin's folder when it
    unloads it; this also covers the package having been imported from somewhere else (an older copy of the plugin
    in another plugin path, or a test).
    """
    for name in list(sys.modules):
        if name == PACKAGE or name.startswith(PACKAGE + "."):
            del sys.modules[name]


def register(conflux):
    """Called once each time the plugin loads. `conflux` is a core.plugin_api.PluginContext."""
    _fresh_modules()
    from example_plugin_lib import (actions, events, executors, job_kinds, launch, notifications, permissions,
                                    publishing, settings_pages, tabs, tools)

    # Needed everywhere the plugin loads, including headless processes: the notification sender and farm nodes
    # ("service"). Permissions and notification kinds come first because the features below use them.
    permissions.register(conflux)
    notifications.register(conflux)
    job_kinds.register(conflux)

    if conflux.dcc == "service":
        # A headless process has no windows, menus or Preferences: stop before anything that makes widgets.
        conflux.logger.info("Example plugin ready (service: job kind and notification channel only)")
        return

    executors.register(conflux)
    publishing.register(conflux)
    launch.register(conflux)
    tools.register(conflux)
    actions.register(conflux)
    panel = tabs.register(conflux)
    settings_pages.register(conflux)
    events.register(conflux, on_event=panel.add_event if panel is not None else None)

    conflux.logger.info(f"Example plugin ready in {conflux.dcc}")
