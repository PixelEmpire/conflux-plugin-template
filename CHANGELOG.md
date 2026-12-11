# Changelog

The example plugin's versions. Your own plugin starts its own changelog (tools/new_plugin.py resets this file).
Write an entry for every release: what people will notice, then what plugin authors need to know.

## 3.0.0

Moved out of Conflux into its own public template repository.

- One module per feature in `example_plugin_lib/`, with `register()` in `plugin.py` as the table of contents.
- New: right-click actions (published files, versions, shots), settings pages for the studio, a project and each
  user, a secret, a permission, notification kinds and a log file notification channel, a publish check for every
  host and one only in Houdini, a checksum job kind with its own executor, before-launch steps (with a
  `dcc/houdini` folder on `HOUDINI_PATH`), event handlers and cross-OS path helpers.
- Loads headless (`service`) for the job kind and the channel.
- `tools/new_plugin.py` turns the template into your own plugin.
- Tests for every feature, and CI on Windows, Linux and macOS.
- Documentation in `docs/`.

## 2.0.0

The example bundled with Conflux: a tab, a tool, a Houdini-only tool, a per-user setting and events.
