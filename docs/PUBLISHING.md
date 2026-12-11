# Publish plugins

Code: [`publishing.py`](../example_plugin/example_plugin_lib/publishing.py),
[`publish/common/validate_file_names.py`](../example_plugin/publish/common/validate_file_names.py),
[`publish/houdini/validate_scene_saved.py`](../example_plugin/publish/houdini/validate_scene_saved.py).

## The publish pipeline

Every publish, from the Conflux app or a DCC, runs four stages:

| Stage | Base class | Runs | Does |
| --- | --- | --- | --- |
| collect | `Collector` | Once per publish | Finds what to publish and creates **instances** (`context.create_instance(...)`) |
| validate | `Validator` | Once per instance | Checks it; an error stops the publish |
| extract | `Extractor` | Once per instance | Writes files that don't exist yet (a cache, a movie) |
| integrate | `Integrator` | Once per instance | Copies files into the project and records the publish |

Within a stage, plugins run by `order` (lower first). Conflux's own basic checks use orders 0 to 10.

## Adding your own

```python
conflux.add_publish_plugins("publish")      # a folder in your plugin
```

The folder holds plugin files directly (used in every host), or is split into `common/` (every host) and one folder
per host (`houdini/`, `blender/`, `standalone/`, ...). Conflux loads every class based on a publish base class from
those files. The example uses the split layout.

```python
from publishing.pipeline import PublishError, PublishWarning, Validator

class ValidateNoSpacesInFileNames(Validator):
    label = "File names without spaces (Example Plugin)"    # shown in the publisher's results
    order = 20
    hosts = ["*"]                # or ["houdini", "blender"]
    product_types = ["*"]        # or ["render", "plate", "workfile"]

    def process(self, context, instance=None):
        ...
        raise PublishWarning("Spaces in file names break some tools: 'my plate_v001.mov'")
```

| To | Do |
| --- | --- |
| Stop the publish | `raise PublishError("what's wrong and how to fix it")` |
| Report a problem but allow publishing | `raise PublishWarning("...")` |
| Pass | Return |
| Offer a fix | Add `repair(self, context, instance)`: the publisher shows a Repair button |

What `process()` gets:

| | |
| --- | --- |
| `context.target` | Where it's published (a `PipelineContext`: `project_id`, `entity_type`, `entity_name`, `department`, `task`, `label()`) |
| `context.project`, `context.host`, `context.user`, `context.comment` | The project, the host (scene operations), the user, the artist's comment |
| `context.data` | A dict shared by every plugin in this publish |
| `instance.name`, `instance.product_type` | The product being published |
| `instance.items` | Its files: each item has `files` (paths), `ext`, `pattern` (for sequences) |
| `instance.data` | A dict for this instance |

## Rules for publish plugins

- **Label it with your plugin's name** in brackets, so artists know where a check comes from.
- **Explain the fix** in every error and warning.
- **Warn rather than fail** unless publishing would really break something. Let projects turn a check off with a
  project setting, as the example does (`warn_spaces_in_file_names`).
- **Read settings by plugin id** (`db_manager.get_plugin_setting(...)`): publish plugins aren't given `conflux`.
- **Import DCC modules inside `process()`**, and put DCC-only plugins in that host's folder.
- **Import your helpers as `from example_plugin_lib import ...`**: the plugin folder is on `sys.path` while it's
  loaded.
- **Be quick.** Validators run every time an artist presses Validate.

A studio can also drop publish plugins into a project's `_pipeline/publish_plugins` folder without writing a
Conflux plugin. Use a plugin when the checks should be shared, versioned and tested.
