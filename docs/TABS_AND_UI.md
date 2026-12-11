# Tabs and the Conflux look

Code: [`tabs.py`](../example_plugin/example_plugin_lib/tabs.py),
[`settings_pages.py`](../example_plugin/example_plugin_lib/settings_pages.py).

## Adding a tab

```python
panel = MyPanel(conflux)
conflux.add_tab("My Tool", panel, icon=conflux.resource("icon.svg"))
```

In the Conflux app the tab joins the main window; inside a DCC it joins the Conflux window. Conflux removes it when
the plugin is reloaded or disabled.

Keep a reference to `conflux` in the panel (`self.conflux = conflux`) for settings, the current project and the
logger. Refresh the panel from events ([Events](EVENTS.md)) rather than timers: the example refreshes on every
event it receives.

## Qt: always qtpy

Import Qt through **qtpy**, never PySide2, PySide6 or PyQt directly:

```python
from qtpy.QtWidgets import QLabel, QPushButton, QVBoxLayout, QWidget
from qtpy.QtCore import Qt, Signal
```

The Conflux app runs on PyQt6 or PySide6. Inside a DCC, Conflux uses that DCC's Qt: Houdini ships its own
PySide (Qt 5 or Qt 6, depending on the version), and Blender uses the one Conflux installs for it. qtpy picks the
right binding everywhere; a direct import breaks the plugin in some apps.

Use `Signal` and `Slot` from `qtpy.QtCore` (not `pyqtSignal`), and fully scoped enums
(`Qt.AlignmentFlag.AlignLeft`, `QLineEdit.EchoMode.Password`): they work in Qt 5.15 and Qt 6.

## Looking like Conflux

Conflux has one look everywhere. Use its building blocks instead of your own colours, fonts and margins, so your
plugin matches today and keeps matching when the theme changes.

**Text roles** (`ui.theme.set_role(label, role)`):

| Role | For |
| --- | --- |
| `title` | The panel's title |
| `heading` | A heading inside a panel |
| `section` | A section heading (used by `Section`) |
| `hint` | Secondary text explaining something |
| `error` | An error next to a field |

**Widgets:**

| Widget | From | For |
| --- | --- | --- |
| `Section(title, note=None)` | `ui.settings_widgets` | A titled card; `addWidget`, `addLayout`. Use on tabs and settings pages. |
| `Callout(text, kind="info")` | `ui.settings_widgets` | A note box (`info`, `warning`) |
| `ToggleSwitch(text)` | `components.toggle` | On/off settings (instead of a checkbox) |
| `CheckBox(text)` | `components.toggle` | Choices in a list |

**Dialogs** (`ui.dialogs`), styled and centred like Conflux's own:

| Function | For |
| --- | --- |
| `info(parent, title, text)` | Something happened |
| `warn(parent, title, text)` | Something needs attention |
| `error(parent, title, text)` | Something failed |
| `confirm(parent, title, text, default_yes=False)` | A yes/no question, returns `True` for yes |
| `ask_text(parent, title, label, text="")` | One line of text |
| `ask_item(parent, title, label, items, current=0)` | Pick one of a list |

Pass `None` as the parent from tools and actions; pass your widget from inside a panel.

## Writing for people

Write labels and messages the way Conflux does:

- **Say what happened and what to do:** "Open a project first." rather than "Error: project is None".
- **Use the same names as Conflux:** shot, asset, version, published file, project, department, task.
- **Title case for buttons and tab titles**, sentence case for messages and hints.
- **No technical ids in the UI** (`version_id 42`); show the product and version (`plate_main v003`).

## Settings pages

Pages under Preferences > Plugins are widgets too; see [Settings and secrets](SETTINGS.md#settings-pages). They
follow the same look: a column of `Section`s, no outer margins (Preferences adds them), and `addStretch(1)` at the
end.
