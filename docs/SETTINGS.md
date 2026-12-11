# Settings and secrets

Code: [`settings_pages.py`](../example_plugin/example_plugin_lib/settings_pages.py), keys and defaults in
[`ids.py`](../example_plugin/example_plugin_lib/ids.py).

## Where a setting lives

Pick the level by **who decides** the value:

| Level | API | Stored in | Who can change it | Example |
| --- | --- | --- | --- | --- |
| Per user | `conflux.settings.get(key, default)` / `set(key, value)` | The user's preferences in the database | That user | The example's greeting |
| Studio | `conflux.settings.studio.get / set / all` | `plugin_settings`, project 0 | `EDIT_STUDIO_SETTINGS` (admins) | Checksum algorithm, executor, log file |
| Current project | `conflux.settings.project.get / set / all` | `plugin_settings`, that project | `EDIT_PROJECT_SETTINGS` | Warn about spaces in file names |
| Secret | `conflux.settings.secret(key)`, `set_secret(key, value)`, `has_secret(key)` | The studio's secrets file, **never the database** | `EDIT_STUDIO_SETTINGS`, on a computer that can write the file | API token |

Values are anything JSON can hold: text, numbers, true/false, lists, dicts. `set(key, None)` removes a value.
Writing a studio or project value without the permission raises `AccessDeniedError`; writing a project value with
no project open raises `ValueError`.

Settings are shared through the database, so every computer (and every OS) sees the same studio and project
values. Paths in them must be portable: see [Cross-OS paths](CROSS_OS.md).

### Keys and defaults

Keep every key in `ids.Settings` and every default in `ids.DEFAULTS`, and always read with the default:

```python
algorithm = conflux.settings.studio.get(ids.Settings.ALGORITHM, ids.DEFAULTS[ids.Settings.ALGORITHM])
```

A key is permanent once people have saved values under it. To rename one, read the old key as a fallback for a
release or two.

### Reading settings where there's no conflux

Publish plugins and job runners aren't given `conflux`. Read by plugin id from the database:

```python
from database import db_manager
value = db_manager.get_plugin_setting(ids.PLUGIN_ID, ids.Settings.WARN_SPACES, project_id=project_id)  # 0: studio
```

`None` means not set: fall back to your default.

## Secrets

Tokens, passwords and webhook URLs are **secrets**. Conflux never stores them in the database, which every
workstation can read. They live in the studio's secrets file (Conflux's `core/secret_store.py`), in a folder only
administrators and the notification sender can read.

- `conflux.settings.secret("api_token")` returns the value, or the default on computers that can't read the file.
  Plan for that: most workstations can't, so secrets are for code that runs on the sender or an admin's computer
  (notification channels, admin tools).
- `has_secret(key)` says whether it's set, without reading it. Use it to show "Saved" on a settings page.
- `set_secret(key, value)` writes it (admins only). It raises `core.secret_store.SecretsError` when this computer
  has no secrets file or can't write it.
- An environment variable `CONFLUX_SECRET_<PLUGIN>_<KEY>` (e.g. `CONFLUX_SECRET_EXAMPLE_PLUGIN_API_TOKEN`) wins
  over the file: use it on farm nodes and services.
- An admin can set a secret from the sender computer's command line:
  `python -m core.sender secret set example_plugin api_token <value>`.

**Never** show a saved secret, log it, put it in a notification or save it in a setting. The example's page shows
"Saved: type to replace" and only writes when something was typed.

## Settings pages

```python
conflux.add_settings_page("My Tool", StudioPage, scope="studio")     # or "project", "user"
```

The second argument is a **factory**: Conflux calls `StudioPage(conflux)` each time Preferences opens. The widget
can have:

| Method | Called | Return / raise |
| --- | --- | --- |
| `validate()` | Before saving | An error text to keep Preferences open and show it, or `None` |
| `save()` | When the user presses Save | Raise to report a failure; the other pages still save |

Conflux shows a page read-only (disabled) to people who can't change its scope, with a note saying so. Your page
doesn't need to check permissions itself.

The example's three pages:

| Page | Scope | Shows |
| --- | --- | --- |
| Example Plugin | studio | Combo boxes, a file path saved portable, validation, a secret |
| Example Plugin (project) | project | A toggle; what to show when no project is open |
| Example Plugin (me) | user | A per-user value with validation |

### A good settings page

- One `Section` per topic, with a note that says what the settings affect.
- Load current values in `__init__`, write them only in `save()`, so Cancel really cancels.
- Validate everything you can in `validate()`; `save()` should rarely fail.
- Name pages after the plugin. If you have several, add the scope: "My Tool (project)", "My Tool (me)".
- Only add a page for settings people really need to change. Good defaults beat many options.
