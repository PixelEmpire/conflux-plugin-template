"""
An executor: where media jobs run (conflux.add_executor).

Conflux has "local" (a background thread in this Conflux). A render farm plugin adds its own: submit(job) hands the
job to the farm as `python -m jobs.run <job id>` and returns straight away. The job claims itself when it starts, so
a job submitted twice still runs once.

This one runs each job in its own process on this computer, so a long job keeps going after Conflux is closed. It's
the smallest real executor: copy it and replace submit() with your farm's submission. Studios pick it in
Preferences > Plugins > Example Plugin (for this plugin's jobs) or with the studio setting review_media.executor
(for review media).
"""

import os
import subprocess
import sys

from jobs.executors import APP_ROOT, Executor, command

from example_plugin_lib import ids


class SeparateProcessExecutor(Executor):
    name = ids.EXECUTOR_PROCESS
    label = "Example Plugin: a separate process on this computer"

    def submit(self, job):
        from core.processes import NO_WINDOW
        from database import db_manager

        options = {"cwd": APP_ROOT, "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL}
        if os.name == "nt":
            options["creationflags"] = NO_WINDOW  # no console window flashing up
        else:
            options["start_new_session"] = True  # keeps running after Conflux closes
        process = subprocess.Popen(command(job["id"], python=_python()), **options)
        db_manager.set_media_job_external_id(job["id"], f"pid {process.pid}")  # shown in the job's details
        return process


def _python():
    """The Python to run jobs with: python.exe rather than pythonw.exe on Windows, so the job can write its log."""
    executable = sys.executable
    if os.name == "nt" and os.path.basename(executable).lower() == "pythonw.exe":
        candidate = os.path.join(os.path.dirname(executable), "python.exe")
        if os.path.isfile(candidate):
            return candidate
    return executable


def register(conflux):
    # Only in the Conflux app: inside a DCC, sys.executable is the DCC itself (houdini, blender), not Conflux's
    # Python. Jobs queued from a DCC fall back to "local" (job_kinds.queue_checksums).
    if conflux.dcc == "standalone":
        conflux.add_executor(SeparateProcessExecutor)
