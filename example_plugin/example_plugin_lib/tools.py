"""
Tools: commands people run (conflux.add_tool).

They appear in the Tools panel (Conflux app), the Conflux Tools window inside DCCs, and on the Houdini shelf.

    conflux.add_tool(id, label, callback, icon=None, tooltip="", dccs=None, shelf=True, permission=None)

- dccs limits where it's offered (None: wherever the plugin loads), e.g. ["houdini"].
- shelf=False keeps it off DCC shelves.
- permission hides it from people without that permission.
- icon is a file in the plugin folder (or an absolute path).

A failing tool is logged and shown to the user; it never stops Conflux. Import a DCC's module (hou, bpy, nuke)
inside the function that uses it, so the plugin still loads everywhere else.
"""

from example_plugin_lib import ids
from example_plugin_lib.context import current_context_label


def register(conflux):
    conflux.add_tool(ids.TOOL_HELLO, "Say Hello", lambda: say_hello(conflux), icon="icon.svg",
                     tooltip="Shows where Conflux is running and the current context: the simplest possible tool")

    # Only offered inside Houdini, and put on the Houdini shelf there
    conflux.add_tool(ids.TOOL_HOUDINI_NOTE, "Context Note", lambda: add_houdini_note(conflux), icon="icon.svg",
                     tooltip="Adds a sticky note with the current Conflux context to /obj", dccs=["houdini"])

    # Only offered inside Blender
    conflux.add_tool(ids.TOOL_BLENDER_NOTE, "Context Note", lambda: add_blender_note(conflux), icon="icon.svg",
                     tooltip="Adds a text block with the current Conflux context to the Blender file",
                     dccs=["blender"])


def greeting(conflux):
    return conflux.settings.get(ids.Settings.GREETING, ids.DEFAULTS[ids.Settings.GREETING])


def say_hello(conflux):
    from ui import dialogs  # Conflux's message boxes, in the Conflux look
    project = conflux.project.name if conflux.project else "no project loaded"
    dialogs.info(None, "Example Plugin", f"{greeting(conflux)} from {conflux.dcc}!\n\n"
                                         f"Project: {project}\nContext: {current_context_label()}")


def add_houdini_note(conflux):
    import hou  # only imported inside Houdini, where this tool is offered
    note = hou.node("/obj").createStickyNote("conflux_context")
    note.setText(f"Conflux\n{current_context_label()}")
    conflux.logger.info("Added a context note to /obj")


def add_blender_note(conflux):
    import bpy  # only imported inside Blender, where this tool is offered
    text = bpy.data.texts.get("conflux_context") or bpy.data.texts.new("conflux_context")
    text.clear()
    text.write(f"Conflux\n{current_context_label()}\n")
    conflux.logger.info("Added a context note to the Blender file (Text Editor: conflux_context)")
