"""
Notifications: telling people (and outside apps) that something happened.

Three parts of the API:

- conflux.add_notification_kind(kind, label): names a kind this plugin raises, so people can mute it in
  Preferences > Notifications. Kinds start with the plugin id.
- conflux.notify(kind, title, body, recipients, link, data): raises one. It shows in the recipients' bell and goes
  to the studio's outside channels (Slack, Discord... from conflux-notify). The signed-in user is the "actor", and
  the actor never gets their own notification, so use it to tell OTHER people about something you did.
- conflux.add_notification_channel(cls): an outside place notifications go to. Channels are sent by the Conflux
  sender (python -m core.sender), which is why plugin.json's "dccs" includes "service".

Events (events.py) only reach this one Conflux; notifications reach other people and other computers.
"""

import datetime
import json
import os

from core.notifications import NotificationChannel

from example_plugin_lib import ids, paths


def register(conflux):
    conflux.add_notification_kind(ids.KIND_CHECKSUMS_QUEUED, "Example Plugin: checksums requested for my versions")
    conflux.add_notification_kind(ids.KIND_CHECKSUMS_DONE, "Example Plugin: checksums finished")
    conflux.add_notification_kind(ids.KIND_TEST, "Example Plugin: test notifications")
    conflux.add_notification_channel(LogFileChannel)


def tell_publisher(conflux, version, kind, title, body=None):
    """
    conflux.notify: tells the person who published a version that you did something to it. Nothing is sent when
    that person is you.
    """
    publisher = version.get("user_id")
    if publisher is None:
        return None
    return conflux.notify(kind, title, body=body, recipients=[publisher],
                          link={"version_id": version["id"]}, project_id=version.get("project_id"))


def send_from_plugin(kind, title, body=None, recipients=(), link=None, project_id=None, data=None):
    """
    Raises a notification with no actor: for things the plugin did on its own (a finished job, a test), so the person
    who started it gets it too. Jobs may run on a farm node, where nobody is signed in.
    """
    from core import notifications
    return notifications.safe_send(kind, title, body=body, recipients=recipients, project_id=project_id,
                                   link=link, actor_id=None, source=ids.PLUGIN_ID, data=data)


class LogFileChannel(NotificationChannel):
    """
    An outside channel that appends every notification to a JSON-lines file, e.g. for a studio dashboard or an audit
    trail. It's a model for real channels (a chat app, a tracker): copy it, change deliver().

    An administrator switches it on in Preferences > Notifications > Outside channels and sets the file in
    Preferences > Plugins > Example Plugin (studio). It needs no secrets; a channel that does (a webhook URL, a token)
    lists them in required_secrets, so only the computer that can read the secrets file sends for it.
    """

    name = ids.CHANNEL_LOG_FILE
    label = "Example Plugin: log file"
    required_secrets = ()

    def log_file(self):
        stored = self.settings.studio.get(ids.Settings.LOG_FILE) if self.settings is not None else None
        return paths.to_local(stored) if stored else None

    def wants(self, notification):
        """Routing rules: return False to skip a notification. This channel skips everything until a file is set."""
        return bool(self.log_file())

    def deliver(self, notification):
        """
        Sends one notification. Keep it quick (the sender sends one at a time), use timeouts on network calls, and
        raise to fail: the sender retries after 1, 5, 15 and 60 minutes.
        """
        path = self.log_file()
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        record = {
            "time": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
            "kind": notification.get("kind"),
            "title": notification.get("title"),
            "body": notification.get("body"),
            "project_id": notification.get("project_id"),
            "source": notification.get("source"),
            "link": _link(notification.get("link")),
        }
        with open(path, "a", encoding="utf-8") as file:
            file.write(json.dumps(record) + "\n")


def _link(link):
    """The conflux:// URL of a notification's link, e.g. conflux://version/42, or None."""
    try:
        from core.links import link_for
        return link_for(link)
    except Exception:
        return None
