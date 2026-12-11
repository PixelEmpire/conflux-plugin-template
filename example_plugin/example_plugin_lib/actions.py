"""
Right-click actions (conflux.add_action).

    conflux.add_action(target, id, label, callback, permission=None, dccs=None, enabled=None)

| target          | Shown in                                              | callback(items) gets       |
| --------------- | ----------------------------------------------------- | -------------------------- |
| shot            | Shot tree                                             | [ShotItem]                 |
| asset           | Asset tree                                            | [asset dict]               |
| version         | Media tab cards, Published Files versions             | [version dict]             |
| published_file  | Published Files file list                             | [representation dict]      |
| playlist        | Media tab Playlists menu                              | [playlist dict]            |

items is a list (several cards can be selected). enabled(items) -> bool greys the entry out for items it doesn't
apply to. A failing action is logged and shown in a message; it never stops Conflux.
"""

from example_plugin_lib import ids, job_kinds, notifications, paths


def register(conflux):
    conflux.add_action("published_file", ids.ACTION_COPY_PATH, "Copy Path", lambda files: copy_paths(conflux, files))

    # conflux.licence.check() always allows today; wrap features that may become paid later in it, so nothing
    # changes in the plugin when paid plugins arrive.
    if conflux.licence.check("checksums"):
        conflux.add_action("version", ids.ACTION_CHECKSUMS, "Write Checksums",
                           lambda versions: write_checksums(conflux, versions),
                           permission=ids.PERMISSION_CHECKSUMS)

    conflux.add_action("shot", ids.ACTION_FRAME_RANGE, "Show Frame Range", lambda shots: show_frame_range(shots),
                       enabled=lambda shots: len(shots) == 1)


def copy_paths(conflux, files):
    """Copies the files' paths on THIS computer. The log also shows the portable form other computers can read."""
    from qtpy.QtWidgets import QApplication
    local = [item["path"] for item in files if item.get("path")]
    QApplication.clipboard().setText("\n".join(local))
    for path in local:
        conflux.logger.info(f"Copied {path}  (stored as {paths.to_portable(path)})")


def write_checksums(conflux, versions):
    from ui import dialogs

    # The action is hidden without the permission, but check anyway before doing the work
    if not conflux.has_permission(ids.PERMISSION_CHECKSUMS):
        dialogs.warn(None, "Write Checksums", "You don't have permission to write checksums.")
        return
    job_ids = job_kinds.queue_checksums(conflux, [version["id"] for version in versions])

    # Tell each version's publisher (conflux.notify leaves you out when it's your own version)
    from database import db_manager
    for version in versions:
        full = db_manager.get_product_version(version["id"])
        if full is not None:
            notifications.tell_publisher(conflux, full, ids.KIND_CHECKSUMS_QUEUED,
                                         f"Checksums requested for {full['product']} v{int(full['version']):03}")
    dialogs.info(None, "Write Checksums", f"Queued {len(job_ids)} checksum job(s). You'll get a notification when "
                                          "each one finishes.")


def show_frame_range(shots):
    from ui import dialogs
    shot = shots[0]
    first, last = shot.cut_in - shot.handles_head, shot.cut_out + shot.handles_tail
    dialogs.info(None, shot.name, f"Cut: {shot.cut_in}-{shot.cut_out} ({shot.cut_out - shot.cut_in + 1} frames)\n"
                                  f"With handles: {first}-{last}")
