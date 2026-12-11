"""
Every name this plugin registers, in one place.

Ids are shared with the rest of the studio (other plugins, the database, people's preferences), so each one starts
with the plugin's id. tools/new_plugin.py renames them all when you start your own plugin. Once a plugin is in use,
treat these as permanent: renaming a setting or kind later loses what people saved under the old name.
"""

PLUGIN_ID = "example_plugin"  # must match "id" in plugin.json

# Tools (conflux.add_tool). Houdini shelf tools are named "conflux_" + the id with dots made underscores.
TOOL_HELLO = f"{PLUGIN_ID}.hello"
TOOL_HOUDINI_NOTE = f"{PLUGIN_ID}.houdini_note"
TOOL_BLENDER_NOTE = f"{PLUGIN_ID}.blender_note"

# Right-click actions (conflux.add_action)
ACTION_COPY_PATH = f"{PLUGIN_ID}.copy_path"
ACTION_CHECKSUMS = f"{PLUGIN_ID}.checksums"
ACTION_FRAME_RANGE = f"{PLUGIN_ID}.frame_range"

# A permission (conflux.add_permission): upper case, and not one of Conflux's own
PERMISSION_CHECKSUMS = "EXAMPLE_PLUGIN_WRITE_CHECKSUMS"

# Notification kinds (conflux.add_notification_kind): people can mute each one in Preferences > Notifications
KIND_CHECKSUMS_QUEUED = f"{PLUGIN_ID}.checksums_queued"
KIND_CHECKSUMS_DONE = f"{PLUGIN_ID}.checksums_done"
KIND_TEST = f"{PLUGIN_ID}.test"

# A notification channel (conflux.add_notification_channel)
CHANNEL_LOG_FILE = f"{PLUGIN_ID}_log_file"

# A media job kind (conflux.register_job_kind) and an executor (conflux.add_executor)
JOB_KIND_CHECKSUMS = f"{PLUGIN_ID}.checksums"
EXECUTOR_PROCESS = f"{PLUGIN_ID}_process"

# Environment variables set before a DCC starts (conflux.before_launch)
ENV_CONTEXT = "CONFLUX_EXAMPLE_PLUGIN_CONTEXT"
ENV_PROJECT = "CONFLUX_EXAMPLE_PLUGIN_PROJECT"


class Settings:
    """Setting keys. Where each one lives decides who can change it (docs/SETTINGS.md)."""

    # Per user (conflux.settings.get/set): everyone, for themselves
    GREETING = "greeting"

    # Studio (conflux.settings.studio): EDIT_STUDIO_SETTINGS
    ALGORITHM = "checksum_algorithm"
    EXECUTOR = "checksum_executor"
    LOG_FILE = "log_file"  # stored portable ({root}/...), see paths.py

    # Current project (conflux.settings.project): EDIT_PROJECT_SETTINGS
    WARN_SPACES = "warn_spaces_in_file_names"

    # A secret (conflux.settings.secret): never in the database, only in the studio's secrets file
    API_TOKEN = "api_token"


DEFAULTS = {
    Settings.GREETING: "Hello",
    Settings.ALGORITHM: "sha256",
    Settings.EXECUTOR: "local",
    Settings.LOG_FILE: "",
    Settings.WARN_SPACES: True,
}

ALGORITHMS = ("sha256", "sha1", "md5")
