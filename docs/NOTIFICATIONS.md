# Notifications

Code: [`notifications.py`](../example_plugin/example_plugin_lib/notifications.py).

Events ([Events](EVENTS.md)) only reach the Conflux they happen in. Notifications reach **people** (their bell, on
any computer) and **outside apps** (Slack, Discord, a tracker) through channels.

## Kinds

Name each kind of notification your plugin raises, so people can mute it in Preferences > Notifications:

```python
conflux.add_notification_kind("my_tool.render_done", "My Tool: my renders finished")
```

Start kinds with your plugin id. Start labels with your plugin's name, and write them from the reader's side ("my
renders finished").

## Raising one

```python
conflux.notify(kind, title, body=None, recipients=(), link=None, data=None, project_id=None)
```

| Argument | Meaning |
| --- | --- |
| `kind` | One of your kinds |
| `title` | One line: what happened. "Checksums written for plate_main v003". |
| `body` | Optional detail |
| `recipients` | User ids whose bell gets it. Empty: only outside channels (if the studio routes it there). |
| `link` | What it's about, so clicking opens it: `{"version_id": 42}`, `{"shot_id": 7}`, `{"asset_id": 3}`, `{"project_id": 1}`; `{"version_id": 42, "note_id": 9}` for a note |
| `data` | Extra JSON for channels (e.g. a render's frame count) |
| `project_id` | Defaults to the current project |

**The actor.** `conflux.notify` records the signed-in user as the actor, and the actor never gets their own
notification. That's right for "Leah approved your version" (Leah doesn't need telling), but wrong for "your job
finished" when you started the job. For things the plugin did on its own, raise it with no actor, like the
example's `send_from_plugin()`:

```python
from core import notifications
notifications.safe_send(kind, title, body=body, recipients=[user_id], link=link, project_id=project_id,
                        actor_id=None, source=ids.PLUGIN_ID)
```

`safe_send` never raises: a notification must never break the work that raised it.

The example raises three kinds:

| Kind | Raised by | To |
| --- | --- | --- |
| `example_plugin.checksums_queued` | Write Checksums (`conflux.notify`) | Each version's publisher, unless that's you |
| `example_plugin.checksums_done` | The checksum job, on whichever computer ran it (no actor) | The person who queued it |
| `example_plugin.test` | The tab's test button (no actor) | You |

## Channels

A channel sends notifications somewhere outside Conflux. The Conflux **sender** (`python -m core.sender`, running on
one always-on computer) delivers them, one at a time, retrying failures. Workstations only queue.

```python
from core.notifications import NotificationChannel

class LogFileChannel(NotificationChannel):
    name = "example_plugin_log_file"          # unique; start with your plugin id
    label = "Example Plugin: log file"       # shown in Preferences > Notifications
    required_secrets = ()                    # e.g. ("webhook",): computers that can't read them don't send

    def wants(self, notification):           # routing: False skips it
        return bool(self.log_file())

    def deliver(self, notification):         # send it; raise to fail (retried after 1, 5, 15 and 60 minutes)
        ...

conflux.add_notification_channel(LogFileChannel)
```

- The channel gets your plugin's settings as `self.settings` (`self.settings.studio.get(...)`,
  `self.settings.secret(...)`).
- `notification` is a dict: `kind`, `title`, `body`, `link`, `data`, `project_id`, `actor_id`, `source`,
  `recipients`. `core.links.link_for(notification["link"])` gives a `conflux://` URL.
- **Your plugin must load in the sender:** include `"service"` in `dccs`, and register the channel before the
  `service` early return in `plugin.py`.
- **Keep `deliver()` quick**, with a timeout on every network call: the sender sends one delivery at a time.
- An admin switches the channel on in **Preferences > Notifications > Outside channels**. Until then it gets
  nothing.

The example's channel appends each notification as a JSON line to a file on shared storage, which is useful for a
studio dashboard or an audit trail. For a real chat or tracker channel, see the conflux-notify plugin (Slack,
Discord, Teams, webhooks), which uses secrets, per-kind routing and per-project channels.
