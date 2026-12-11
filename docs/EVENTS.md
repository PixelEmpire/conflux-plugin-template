# Events

Code: [`events.py`](../example_plugin/example_plugin_lib/events.py).

Conflux posts events on its event bus as things happen. Subscribe with:

```python
conflux.on("product_published", lambda payload: ...)
```

## The events

| Event | When | Payload |
| --- | --- | --- |
| `project_changed` | The user opened another project | `project` |
| `project_updated` | The open project's settings changed | `project` |
| `context_changed` | The user picked another shot, asset, department or task | `context` (PipelineContext) |
| `status_changed` | A shot's, asset's or version's status changed | `kind`, `status`, and the entity or `version` |
| `product_published` | A publish finished | `publish`: `product`, `version`, `folder`, `representations` |
| `publish_started` | A publish started | `instances`, `target` |
| `publish_failed` | A publish failed | `instances`, `target`, `results`, `stage` |
| `review_note_added`, `review_note_changed` | A review note was added or changed | `note` |
| `dcc_launched` | Conflux started a DCC | `dcc`, `project`, `context`, `file_path`, `pid` |
| `scene_opened`, `scene_saved` | Inside a DCC: a scene was opened or saved | `path`, `dcc`, `context` |
| `media_job_finished` | A job this Conflux ran finished | `job` (with `state` and `message`) |
| `user_logged_in`, `user_logged_out` | Sign in, sign out | `user` |

Conflux's `Documentation/PLUGINS.md` has the current list.

## Writing handlers

- **Be quick.** Handlers run on the UI thread, one after another. Queue a job for slow work.
- **Read payloads with `.get()`.** Newer Conflux versions may add keys; older ones may not send every key.
- **Catch your own errors.** The example's `handle()` wraps its work, so one unexpected payload can't interrupt
  Conflux or other plugins.
- **Don't unsubscribe yourself.** Conflux removes your handlers when the plugin is reloaded or disabled.
- **Events stay in this Conflux.** The app, each DCC's Conflux, the sender and farm nodes each have their own events.
  To tell other people or computers, raise a notification ([Notifications](NOTIFICATIONS.md)).

## Example

The example subscribes to ten events, writes each to the log at debug level, and passes a one-line description to
its tab, which lists them and refreshes its labels:

```python
def register(conflux, on_event=None):
    for name in EVENTS:
        conflux.on(name, lambda payload, name=name: handle(conflux, name, payload or {}, on_event))
```

Note `name=name` in the lambda: without it, every handler would see the last name in the loop.
