"""
Events: reacting to what happens in this Conflux (conflux.on(event, callback)).

callback(payload) gets a dict. Common events (the full list is in Conflux's Documentation/PLUGINS.md#events):

| Event                                     | Payload                                                     |
| ----------------------------------------- | ----------------------------------------------------------- |
| project_changed, project_updated          | project                                                     |
| context_changed                           | context (PipelineContext)                                   |
| status_changed                            | kind, status, and the entity or version                     |
| product_published                         | publish (product, version, folder, representations)         |
| publish_started, publish_failed           | instances, target; failed also results, stage               |
| review_note_added, review_note_changed    | note                                                        |
| dcc_launched                              | dcc, project, context, file_path, pid                       |
| scene_opened, scene_saved                 | path, dcc, context (inside a DCC)                           |
| media_job_finished                        | job (with state and message), for jobs this Conflux ran     |
| user_logged_in, user_logged_out           | user                                                        |

Keep callbacks quick (they run on the UI thread) and read the payload with .get(): a new Conflux may add keys, and
an older one may not send every key. Conflux removes the plugin's callbacks when it's reloaded or disabled.

Events never leave this Conflux. To tell other people or computers, raise a notification (notifications.py).
"""

from example_plugin_lib import ids

EVENTS = ("project_changed", "context_changed", "status_changed", "product_published", "publish_failed",
          "review_note_added", "dcc_launched", "scene_opened", "scene_saved", "media_job_finished")


def register(conflux, on_event=None):
    """Subscribes to EVENTS. on_event(text), if given, gets a one-line description of each (the tab shows them)."""
    for name in EVENTS:
        conflux.on(name, lambda payload, name=name: handle(conflux, name, payload or {}, on_event))


def handle(conflux, name, payload, on_event=None):
    try:
        text = describe(name, payload)
    except Exception as e:  # a payload we didn't expect: never let a plugin's handler break Conflux
        text = f"{name} ({e.__class__.__name__} reading it)"
    conflux.logger.debug(f"Example plugin saw {text}")
    if name == "media_job_finished" and (payload.get("job") or {}).get("kind") == ids.JOB_KIND_CHECKSUMS:
        conflux.logger.info(f"Checksum job finished: {payload['job'].get('message')}")
    if on_event is not None:
        on_event(text)


def describe(name, payload):
    """A short line for an event, e.g. "Published plate_main v003"."""
    if name == "product_published":
        publish = payload.get("publish") or {}
        return f"Published {publish.get('product')} v{int(publish.get('version') or 0):03}"
    if name == "project_changed":
        project = payload.get("project")
        return f"Project changed to {getattr(project, 'name', None) or 'none'}"
    if name == "context_changed":
        context = payload.get("context")
        return f"Context: {context.label() if context is not None else 'none'}"
    if name == "status_changed":
        return f"{payload.get('kind', 'Something')} status set to {payload.get('status')}"
    if name == "publish_failed":
        return f"A publish failed at {payload.get('stage', 'some stage')}"
    if name == "review_note_added":
        return "A review note was added"
    if name == "dcc_launched":
        return f"Launched {payload.get('dcc')}"
    if name in ("scene_opened", "scene_saved"):
        return f"{'Opened' if name == 'scene_opened' else 'Saved'} {payload.get('path')}"
    if name == "media_job_finished":
        job = payload.get("job") or {}
        return f"Job {job.get('id')} ({job.get('kind')}) {job.get('state')}: {job.get('message') or ''}".strip()
    return name
