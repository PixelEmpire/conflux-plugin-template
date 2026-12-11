# Documentation

## Start here

| Guide | Read it when |
| --- | --- |
| [Getting started](GETTING_STARTED.md) | You're making your first plugin: copy, rename, install, try it, add a tool |
| [Project layout](PROJECT_LAYOUT.md) | You want to know what a file is for |
| [The manifest](MANIFEST.md) | You're editing `plugin.json` |
| [How a plugin runs](HOW_PLUGINS_RUN.md) | You want to know when `register()` runs, where, and what happens on reload |

## Features

| Guide | API |
| --- | --- |
| [Tools and actions](TOOLS_AND_ACTIONS.md) | `add_tool`, `add_action` |
| [Tabs and the Conflux look](TABS_AND_UI.md) | `add_tab`, theme roles, Conflux widgets, dialogs |
| [Settings and secrets](SETTINGS.md) | `settings`, `settings.studio`, `settings.project`, `secret`, `add_settings_page` |
| [Permissions](PERMISSIONS.md) | `add_permission`, `has_permission` |
| [Notifications](NOTIFICATIONS.md) | `notify`, `add_notification_kind`, `add_notification_channel` |
| [Jobs and executors](JOBS.md) | `register_job_kind`, `add_executor` |
| [Publish plugins](PUBLISHING.md) | `add_publish_plugins` |
| [Launching DCCs](LAUNCHING_DCCS.md) | `before_launch` |
| [Events](EVENTS.md) | `on` |
| [Working inside DCCs](DCCS.md) | `dcc`, `host`, DCC-only tools, shipping DCC files |
| [Cross-OS paths](CROSS_OS.md) | storage roots, `to_portable`, `to_local` |

## Quality and sharing

| Guide | Read it when |
| --- | --- |
| [Standards](STANDARDS.md) | Before you share a plugin: the checklist |
| [Testing](TESTING.md) | Writing and running tests, CI |
| [Sharing](SHARING.md) | Installing it for a studio, versions, compatibility, signed packages, Conflux Exchange |
| [Troubleshooting](TROUBLESHOOTING.md) | Something doesn't load or doesn't show up |

The complete API reference is Conflux's `Documentation/PLUGINS.md`; these guides teach the same API by example.
