# Jobs and executors

Code: [`job_kinds.py`](../example_plugin/example_plugin_lib/job_kinds.py),
[`executors.py`](../example_plugin/example_plugin_lib/executors.py).

Long work (making movies, checking files, submitting renders, copying deliveries) shouldn't run in a tool, where it
would freeze Conflux. Queue a **job** instead. Conflux's own review media uses the same system.

## How jobs work

1. Something **queues** a job: a row in the database (`media_jobs`) with a **kind**, a **version**, settings, and an
   **executor** that decides where it runs.
2. The executor **starts** it: on this computer in the background (`local`), in its own process, or on a render
   farm. Every executor runs the same command: `python -m jobs.run <job id>` from the Conflux folder.
3. The machine that runs it **claims** the job (only one ever can), calls the kind's **runner**, and records the
   outcome. People see jobs and their logs in Conflux, and can retry failed ones.

## A job kind

```python
conflux.register_job_kind("my_tool.checksums", runner)

def runner(job, heartbeat):
    heartbeat("12 of 400")              # progress, shown in the logger
    ...
    return "done", "400 file(s) checked", full_log_text      # or ("skipped", "Nothing to check", "")
```

| | |
| --- | --- |
| `job` | A dict: `id`, `kind`, `version_id`, `project_id`, `settings` (what you queued it with), `created_by`, ... |
| Return | `(state, message, log)`: state `"done"` or `"skipped"`, a one-line message, the full log |
| Raise | Fails the job. Conflux records the error and traceback, notifies the person who queued it, and lets them retry |

**Write the runner for any machine.** It may run on a farm node, under another OS, with nobody signed in. So:

- Read everything from the job and the database, never from the queuing computer's memory or files.
- Use paths from the database (already local to the running machine) or portable paths ([Cross-OS
  paths](CROSS_OS.md)).
- Don't touch Qt or show dialogs.
- Make it safe to run twice: a retry runs it again.
- Load the plugin in `service`: farm nodes load plugins with `dccs` including `service` before running a kind they
  don't know. Register the kind before the `service` early return in `plugin.py`.

## Queuing

```python
import jobs
from database import db_manager

job_id = db_manager.create_media_job(project_id, version_id, "my_tool.checksums",
                                     settings={"algorithm": "sha256"}, executor="local", created_by=user_id)
jobs.start_job(job_id)
```

`start_job` hands it to the executor. If the executor isn't registered on this computer, the job stays queued and
the job says why. The example's `queue_checksums()` falls back to `local` instead, so a studio setting naming an
executor that only exists in the Conflux app still works from inside a DCC.

Jobs belong to a version today (`version_id` is required), which suits anything done to published work.

## An executor

```python
from jobs.executors import APP_ROOT, Executor, command

class MyFarmExecutor(Executor):
    name = "my_farm"
    label = "My farm"

    def submit(self, job):
        # Submit command(job["id"]) to the farm, to run with the Conflux folder (APP_ROOT) as working directory.
        # Return straight away: never wait for the job.
        farm_id = my_farm.submit(command(job["id"]), cwd=APP_ROOT, name=f"Conflux job {job['id']}")
        db_manager.set_media_job_external_id(job["id"], farm_id)   # shown in the job's details

conflux.add_executor(MyFarmExecutor)
```

The example's `SeparateProcessExecutor` starts each job as its own process on this computer, so the job keeps going
after Conflux closes. It shows the details that matter on every OS: no console window on Windows (`NO_WINDOW`), a
new session on Linux and macOS, and `python.exe` rather than `pythonw.exe`. It registers only in the Conflux app,
since inside a DCC `sys.executable` is the DCC.

Studios choose executors per use: this plugin's studio page has **Run on** for checksum jobs, and Conflux's
`review_media.executor` studio setting chooses for review media. A farm plugin's executor is how Conflux's review
media moves to the farm.

## Following a job

- `media_job_finished` ([Events](EVENTS.md)) fires in the Conflux that ran the job (local jobs).
- For jobs that may run elsewhere, notify from the runner ([Notifications](NOTIFICATIONS.md)), like the example's
  checksum job does.
