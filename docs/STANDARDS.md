# Standards

The checklist a good Conflux plugin meets. The example plugin meets all of it; use this list to review your own
before you share it with a studio.

## Identity

- [ ] `id` is lower case with underscores, unique, and won't change. Everything the plugin registers starts with
      it: tools, actions, kinds, channels, job kinds, executors, permissions (upper case), environment variables.
- [ ] Every id, setting key and default is in one place (`ids.py`).
- [ ] The helper package is named `<id>_lib` (or something equally unique), never `utils`, `lib` or `helpers`.

## Manifest

- [ ] `name`, `version`, `summary`, `description`, `author`, `license` are filled in.
- [ ] `dccs` lists only the apps it's been tried in. `service` only if it has a job kind or notification channel.
- [ ] `min_conflux` is the oldest Conflux it's tested with.
- [ ] Every program it runs is in `requires_tools`; every non-standard Python package is in `requires_packages`.
- [ ] `enabled_by_default` is `false` if only some projects want it.

## Loading

- [ ] `register()` only registers: no network, no folder scans, nothing slow.
- [ ] Nothing that makes widgets runs when `conflux.dcc == "service"`.
- [ ] DCC modules (`hou`, `bpy`, `nuke`, `maya`) are imported inside the functions that use them.
- [ ] Qt is imported through `qtpy`.
- [ ] Reload Plugins works: no leftover tabs, tools, timers or threads; edited files are picked up.

## Behaviour

- [ ] Tools and actions say what happened, and what to do when they can't run.
- [ ] Anything that takes more than a couple of seconds runs as a job.
- [ ] Permissions are checked in the callback as well as on the entry.
- [ ] Event handlers are quick, read payloads with `.get()` and catch their own errors.
- [ ] Notifications use the plugin's own kinds, each with a clear label, and never contain secrets.
- [ ] Publish checks say how to fix what they report, warn rather than fail where they can, and can be turned off
      per project if they're opinionated.

## Settings and secrets

- [ ] Each setting is at the right level: user, project or studio.
- [ ] Every read has a default, so a fresh studio works with no settings at all.
- [ ] Secrets go through `set_secret`/`secret`, are never shown, logged or stored in settings, and the plugin copes
      with workstations that can't read them.
- [ ] Settings pages validate before saving and only write in `save()`.

## Every OS

- [ ] Paths saved for other computers are portable (`to_portable`/`to_local`).
- [ ] No hard-coded drive letters, mount points, path separators or program locations.
- [ ] Text files are opened with `encoding="utf-8"`.
- [ ] Background programs start without a shell and without a console window on Windows.
- [ ] Tests pass on Windows, Linux and macOS.

## Look and language

- [ ] Conflux's widgets, text roles and dialogs, not custom colours or fonts.
- [ ] Conflux's words: shot, asset, version, published file, department, task.
- [ ] Title case on buttons and tabs; plain sentences in messages; no ids or tracebacks shown to artists.

## Quality

- [ ] Tests cover loading in every app it supports, and each feature.
- [ ] Lint passes (`ruff check .`).
- [ ] The README says what the plugin does, what it needs, how to install and configure it, and lists its settings.
- [ ] The changelog has an entry for every release.
