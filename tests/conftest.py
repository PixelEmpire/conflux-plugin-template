"""
Runs the plugin's tests inside a Conflux checkout, with Conflux's own test fixtures: a fresh database per test, the
users boss (admin), leah (lead) and artie (artist), a project ALPHA with a storage root, and helpers to publish.

    python -m pytest                              (looks for a Conflux folder next to this repository)
    CONFLUX_ROOT=/path/to/Conflux python -m pytest
"""

import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLUGIN_ID = "example_plugin"  # tools/new_plugin.py renames this
PLUGIN_DIR = os.path.join(REPO, PLUGIN_ID)
CONFLUX_ROOT = os.path.abspath(os.environ.get("CONFLUX_ROOT") or os.path.join(REPO, "..", "Conflux"))
if not os.path.isfile(os.path.join(CONFLUX_ROOT, "core", "plugin_api.py")):
    raise SystemExit(f"These tests need a Conflux checkout: set CONFLUX_ROOT (looked in {CONFLUX_ROOT})")
for path in (PLUGIN_DIR, CONFLUX_ROOT):
    if path not in sys.path:
        sys.path.insert(0, path)
os.chdir(CONFLUX_ROOT)  # Conflux finds its config, templates and publish plugins relative to its folder

from tests.conftest import *  # noqa: E402,F401,F403  Conflux's fixtures (db, users, login, studio, messages, ...)
from tests.test_publisher import shot_setup  # noqa: E402,F401
