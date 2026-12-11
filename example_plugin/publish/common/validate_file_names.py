"""
A publish check used in every host: warns about spaces in published file names.

A Validator's process(context, instance) runs once per thing being published (an "instance"). Raise
PublishError to stop the publish with a message, or PublishWarning to report a problem the artist may publish
anyway. Leave silently when everything is fine.

Publish plugins aren't given the plugin's `conflux` context, so read settings from the database by plugin id. This
check can be switched off per project in Preferences > Plugins > Example Plugin (project).
"""

import os

from publishing.pipeline import PublishWarning, Validator

from example_plugin_lib import ids


class ValidateNoSpacesInFileNames(Validator):
    label = "File names without spaces (Example Plugin)"
    order = 20               # after Conflux's own basic checks (0-10)
    hosts = ["*"]            # or e.g. ["houdini", "blender"]
    product_types = ["*"]    # or e.g. ["render", "plate"]

    def process(self, context, instance=None):
        if not _enabled(context):
            return
        names = sorted({os.path.basename(path) for item in instance.items for path in item.files
                        if " " in os.path.basename(path)})
        if names:
            more = f" and {len(names) - 1} more" if len(names) > 1 else ""
            raise PublishWarning(f"Spaces in file names break some tools: '{names[0]}'{more}")


def _enabled(context):
    project_id = getattr(context.target, "project_id", None)
    if not project_id:
        return ids.DEFAULTS[ids.Settings.WARN_SPACES]
    from database import db_manager
    value = db_manager.get_plugin_setting(ids.PLUGIN_ID, ids.Settings.WARN_SPACES, project_id=project_id)
    return ids.DEFAULTS[ids.Settings.WARN_SPACES] if value is None else bool(value)
