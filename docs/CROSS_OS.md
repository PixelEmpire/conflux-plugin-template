# Cross-OS paths

Code: [`paths.py`](../example_plugin/example_plugin_lib/paths.py).

One Conflux database can serve Windows, Linux and macOS computers at the same time. The same storage is mounted at
different places on each, so **a path written on one computer is often wrong on another**.

## Storage roots

Conflux's `global_config.yaml` names each shared storage location and says where it's mounted on each OS:

```yaml
storage_roots:
  - name: root_a
    windows: "S:\\Projects"
    linux: /mnt/projects
    darwin: /Volumes/projects
```

Conflux stores paths under a root as the root's name plus the rest, `{root_a}/ALPHA/plates/plate_v001.exr`, and turns
them back into the local path when it reads them. Do the same in your plugin:

```python
from example_plugin_lib import paths

stored = paths.to_portable(path)     # before saving it anywhere other computers read
path = paths.to_local(stored)        # after reading it back
```

| Function | Gives |
| --- | --- |
| `to_portable(path)` | `{root}/rest` for a path under a storage root; the path unchanged otherwise |
| `to_local(stored)` | This computer's path for a portable (or older plain) path |
| `has_storage_roots()` | Whether the studio set up storage roots |
| `same_path(a, b)` | Whether two paths name the same place (case-insensitive on Windows, either slash) |

**When to convert:**

- **Do** for paths you save in studio or project settings, the database, job settings, or files next to a publish.
  The example's log file setting is saved portable, its settings page refuses a path outside every storage root,
  and the checksum log lists portable paths.
- **Don't** for paths Conflux gives you: representations, versions, `conflux.project.path` and contexts are already
  local to this computer.
- **Don't** for per-user settings that only matter on one computer (a local cache folder), but name the setting so
  that's clear.

## Rules of thumb

- **Build paths with `os.path.join`** (or `pathlib`). Never glue them with `"\\"` or `"/"` yourself.
- **Never hard-code a drive letter, `/mnt` or `/Volumes`.** Ask Conflux (project paths, storage roots) or a setting.
- **Compare paths with `same_path()`**, not `==`: Windows ignores case and accepts both slashes.
- **Open text files with `encoding="utf-8"`**: Windows' default encoding isn't UTF-8.
- **Separate path lists with `os.pathsep`** (`;` on Windows, `:` elsewhere), or use `core.dcc_launcher.prepend_path`.
- **Start programs without a shell** (`subprocess.run([...])`, not a command string), and on Windows pass
  `creationflags=core.processes.NO_WINDOW` for background programs so no console window flashes up.
- **Find programs through Tributaries** (`core.tributaries.find_tool("ffmpeg")`) instead of assuming they're on
  `PATH` or at a fixed place.
- **Mind file name case:** Linux treats `Plate.exr` and `plate.exr` as different files; Windows and macOS usually
  don't.
- **Avoid characters Windows forbids** in file names you create: `< > : " / \ | ? *`.

## Testing

Conflux's test fixtures set up a storage root (`probe`) in a temporary folder, so tests can check that paths are
stored portable (`"{probe}/..."`), as the example's tests do. CI runs the tests on Windows, Linux and macOS
([Testing](TESTING.md)): run them on all three before you release.
