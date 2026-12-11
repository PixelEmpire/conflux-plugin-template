"""
The example plugin's own modules, one per feature (see plugin.py for the list).

This package name must be unique across every plugin a studio loads: Conflux puts each plugin's folder on sys.path,
so two plugins with a package called "lib" or "utils" would get each other's code. tools/new_plugin.py renames it
to <your id>_lib.
"""
