"""
Before-launch steps: change a DCC's environment just before Conflux starts it (conflux.before_launch(dcc, function)).

function(env, dcc_name, context) gets the environment dict (change it in place, or return a new one), the DCC's name
and the PipelineContext it's opened in (may be None). Use "*" for every DCC, or a name ("houdini", "blender", "nuke",
"maya"). Typical uses: renderer and licence server variables, extra plugin paths, a studio's own startup scripts.
A failing step is logged and never stops the DCC from starting.

Use core.dcc_launcher.prepend_path(env, VARIABLE, path) for path lists (PYTHONPATH, NUKE_PATH...): it uses the
right separator on each OS (os.pathsep) and skips duplicates. HOUDINI_PATH is special: its "&" must stay last, as
add_houdini_folder() shows. The step runs on the computer that launches the DCC, before the DCC exists, so it can't
import hou or bpy.
"""

import os

from example_plugin_lib import ids

PLUGIN_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def register(conflux):
    conflux.before_launch("*", add_context)
    conflux.before_launch("houdini", add_houdini_folder)


def add_context(env, dcc_name, context):
    """Every DCC: tells scripts inside it where the artist is working."""
    if context is not None:
        env[ids.ENV_CONTEXT] = context.label()
        if getattr(context, "project_name", None):
            env[ids.ENV_PROJECT] = context.project_name


def add_houdini_folder(env, dcc_name, context):
    """
    Only Houdini: puts this plugin's dcc/houdini folder on HOUDINI_PATH, so Houdini loads the digital assets (otls/),
    shelves (toolbar/) and scripts kept there. "&" (Houdini's own default path) must stay last.
    """
    folder = os.path.join(PLUGIN_DIR, "dcc", "houdini")
    if not os.path.isdir(folder):
        return
    parts = [p for p in env.get("HOUDINI_PATH", "").split(os.pathsep) if p and p != "&"]
    if folder not in parts:
        parts.append(folder)  # after Conflux's own startup folder
    env["HOUDINI_PATH"] = os.pathsep.join(parts + ["&"])
