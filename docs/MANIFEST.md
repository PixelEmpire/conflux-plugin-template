# The manifest: plugin.json

Every plugin folder has a `plugin.json`. Conflux reads it before running any code: to list the plugin, decide
whether it loads in this app, and check it has what it needs.

```json
{
  "id": "example_plugin",
  "name": "Example Plugin",
  "version": "3.0.0",
  "summary": "A working template that shows every part of the Conflux plugin API.",
  "description": "The starting point for your own Conflux plugin. ...",
  "author": "PixelEmpire",
  "group": "Developer",
  "icon": "icon.svg",
  "dccs": ["standalone", "houdini", "nuke", "maya", "blender", "service"],
  "entry": "plugin.py:register",
  "enabled_by_default": true,
  "min_conflux": "1.0",
  "requires_tools": [],
  "requires_packages": [],
  "license": "MIT-0",
  "tier": "free",
  "repository": "https://github.com/PixelEmpire/conflux-plugin-template",
  "homepage": "https://github.com/PixelEmpire/conflux-plugin-template#readme"
}
```

## Fields

| Field | Required | Meaning |
| --- | --- | --- |
| `id` | Yes | Unique, permanent id: lower case letters, digits, underscores. Settings, project configs, permissions and notification kinds are saved under it. Defaults to the folder name, but always set it. |
| `name` | Yes | What people see. |
| `version` | Yes | `MAJOR.MINOR.PATCH` ([versions](SHARING.md#versions)). Shown in the Plugin Manager; projects can pin one. |
| `summary` | Recommended | One line, shown in lists and on a Conflux Exchange tile. |
| `description` | Recommended | A paragraph or two, shown in the Plugin Manager's details (and on an Exchange page). Line breaks (`\n`) and `- ` lists are kept. |
| `author` | Recommended | You or your studio. |
| `group` | Optional | Category on Conflux Exchange: Tools, Publishing, Farm, Notifications, Review, Developer... |
| `icon` | Optional | An SVG or PNG in the plugin folder. SVG is best: it stays sharp at every size. |
| `dccs` | Yes | Where it loads (below). |
| `entry` | Optional | `file.py:function` Conflux calls. Defaults to `plugin.py:register`. |
| `enabled_by_default` | Optional | Whether projects that haven't said otherwise use it (default `true`). Use `false` for plugins only some projects want. |
| `min_conflux` | Recommended | The lowest Conflux version it works with, e.g. `"1.1"`. Older Conflux lists it as **Needs Conflux 1.1** and doesn't load it. |
| `requires_tools` | Optional | Programs it needs, found through Conflux's Tributaries (Preferences > Tributaries), e.g. `["ffmpeg", "oiiotool"]`. |
| `requires_packages` | Optional | Python packages it needs, by pip name, e.g. `["requests"]`. Shared package folders (Tributaries) count. |
| `license` | Recommended | Its licence: an SPDX id such as `"MIT"`, `"Apache-2.0"`, `"MIT-0"`, or `"Proprietary"`. Shown on Conflux Exchange. |
| `tier` | Optional | `"free"` (the default). Reserved for paid plugins later. |
| `repository`, `homepage` | Optional | Links shown in the Plugin Manager. |

## dccs: where it loads

| Value | Loads in |
| --- | --- |
| `standalone` | The Conflux app |
| `houdini`, `blender`, `nuke`, `maya` | Conflux inside that DCC (its Conflux window, Tools window and shelves) |
| `service` | Headless processes: the notification sender (`python -m core.sender`) and farm nodes running job kinds (`python -m jobs.run`) |
| `"*"` | Everywhere |

Case doesn't matter. Elsewhere, the Plugin Manager shows the plugin as **Not in this app** and doesn't load it.

Only list what the plugin really supports. Add `service` only if it has a job kind or a notification channel, and
make `register()` skip widgets there (see `plugin.py`).

## When something is missing

A plugin whose `min_conflux`, `requires_tools` or `requires_packages` aren't met isn't loaded. The Plugin Manager
shows **Needs something** with the reasons ("Needs Conflux 1.1", "Needs ffmpeg", "Needs the Python package requests
(pip install requests)"). This is better than failing at import time: list everything your plugin needs.

## Changing the manifest

Edit `plugin.json`, then press **Reload Plugins** in the Plugin Manager. Never change `id` once people use the
plugin: projects would lose it, and saved settings and permissions would be left behind under the old id.
