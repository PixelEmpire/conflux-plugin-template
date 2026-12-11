# Project layout

```
conflux-plugin-template/
├── example_plugin/                  THE PLUGIN: the folder Conflux loads, and the only one you ship
│   ├── plugin.json                  manifest (MANIFEST.md)
│   ├── plugin.py                    register(conflux): calls each feature module, in order
│   ├── icon.svg                     shown in the Plugin Manager, on tools and on the tab
│   ├── example_plugin_lib/          one module per feature
│   │   ├── __init__.py
│   │   ├── ids.py                   every id, permission, kind, setting key and default
│   │   ├── permissions.py           add_permission
│   │   ├── notifications.py         notification kinds, the log file channel, helpers to notify
│   │   ├── job_kinds.py             the checksum job kind, and queuing it
│   │   ├── executors.py             a separate-process executor
│   │   ├── publishing.py            add_publish_plugins("publish")
│   │   ├── launch.py                before-launch steps
│   │   ├── tools.py                 tools (one for every DCC, one only in Houdini, one only in Blender)
│   │   ├── actions.py               right-click actions
│   │   ├── tabs.py                  the tab
│   │   ├── settings_pages.py        Preferences > Plugins pages
│   │   ├── events.py                event handlers
│   │   ├── paths.py                 cross-OS path helpers
│   │   └── context.py               the current pipeline context and user
│   ├── publish/
│   │   ├── common/validate_file_names.py     a check for every host
│   │   └── houdini/validate_scene_saved.py   a check only in Houdini
│   └── dcc/
│       └── houdini/                 put on HOUDINI_PATH before Houdini starts (otls/, toolbar/, scripts/)
├── tests/
│   ├── conftest.py                  finds Conflux (CONFLUX_ROOT) and borrows its test fixtures
│   └── test_plugin.py               one or more tests per feature
├── tools/
│   └── new_plugin.py                makes the template your own plugin (run once)
├── docs/                            these guides
├── .github/workflows/tests.yml      CI: lint, then tests on Windows, Linux and macOS
├── CHANGELOG.md                     what changed in each version
├── LICENSE                          MIT No Attribution (choose your own for your plugin)
├── README.md
├── pytest.ini                       test settings
├── requirements-dev.txt             pytest and ruff, for working on the plugin
└── ruff.toml                        lint settings
```

## Why it's laid out like this

**The plugin is a subfolder, not the repository root.** Conflux loads every folder with a `plugin.json` inside a
plugin path. Keeping the plugin in its own folder means tests, docs and tools sit beside it without being loaded or
shipped, and you can point `CONFLUX_PLUGIN_PATH` at your clone during development.

**`plugin.py` is short.** It only decides which features load where (everywhere, or not in headless processes).
The work is in the feature modules, so a reader sees the whole plugin at a glance and can delete a feature by
deleting a line.

**`example_plugin_lib` has a name nobody else will use.** Conflux puts every plugin's folder on `sys.path`, so a
helper package called `utils` or `lib` in two plugins would clash: the second plugin would import the first one's
code. `<id>_lib` is unique because plugin ids are. Import it as `from example_plugin_lib import ...` everywhere,
including in publish plugins.

**`ids.py` holds every name.** Ids are shared with the rest of the studio: projects save which plugins they use,
people save preferences, the database stores settings and notification kinds. One file makes them easy to find,
rename (the rename script relies on it) and keep stable.

**Conflux modules are imported inside functions** where possible (`from database import db_manager` inside the
function that uses it). This keeps the plugin cheap to load, avoids import-order problems, and lets headless
processes skip UI modules. Qt imports (`from qtpy.QtWidgets import ...`) can sit at the top of UI-only modules,
since those are never imported headless.

## Files you ship

Only the plugin folder (`example_plugin/` or your renamed one). Everything else is for development. If you make a
signed package (see [Sharing](SHARING.md)), the packaging tool skips `__pycache__`, `.git` and compiled files.
