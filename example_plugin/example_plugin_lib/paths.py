"""
Paths that work on every computer in the studio, whatever its operating system.

Studios mount the same storage at different places: S:\\Projects on Windows, /mnt/projects on Linux,
/Volumes/projects on macOS. Conflux's storage roots (global_config.yaml `storage_roots`) name each place, so a path
under a root can be stored as "{root_a}/Projects/ALPHA/plate_v001.exr" and turned back into this computer's own path
when it's read. Do the same whenever your plugin saves a path somewhere other computers read it (studio or project
settings, the database, a file next to a publish):

    stored = to_portable(path)      # before saving
    path = to_local(stored)         # after reading

Paths Conflux gives you (representations, versions, the project folder) are already local to this computer.
Rules of thumb (docs/CROSS_OS.md): build paths with os.path.join, never hard-code a drive letter or "/mnt", compare
paths with same_path(), and open text files with encoding="utf-8".
"""

import os


def to_portable(path):
    """A path any computer can read back ({root}/rest), or the path unchanged when it isn't under a storage root."""
    if not path:
        return path
    from database.storage_paths import to_portable as conflux_to_portable
    return conflux_to_portable(path)


def to_local(stored):
    """This computer's path for a stored (portable or plain) path."""
    if not stored:
        return stored
    from database.storage_paths import to_local as conflux_to_local
    return conflux_to_local(stored)


def has_storage_roots():
    """Whether the studio set up storage roots (studios on one OS may not have any)."""
    from database.storage_paths import get_root_map
    try:
        return bool(get_root_map())
    except Exception:
        return False


def same_path(a, b):
    """True when two paths name the same place (case-insensitive on Windows, slashes either way)."""
    return os.path.normcase(os.path.normpath(a)) == os.path.normcase(os.path.normpath(b))
