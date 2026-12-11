"""
A job kind: work that runs in the background, on this computer or on a render farm.

conflux.register_job_kind(kind, runner) teaches Conflux a kind of media job. A job is a row in the database
(media_jobs) for one published version; whichever machine runs it calls

    runner(job, heartbeat) -> (state, message, log)

where state is "done" or "skipped", message is one line for the job list and log is the full text. Raise to fail the
job (Conflux records the error, notifies the person who queued it and lets them retry). heartbeat(text) reports
progress, shown in the logger.

Every executor runs the same command, `python -m jobs.run <job id>`, so the runner must not depend on anything only
the queuing computer has: read what you need from the job and the database, and use storage-root paths. A farm
node loads plugins with dccs "service" before running a kind it doesn't know.

This kind writes checksums of a version's files, so a later copy (a delivery, an archive restore) can be checked.
"""

import hashlib
import os

from example_plugin_lib import ids, notifications, paths


def register(conflux):
    conflux.register_job_kind(ids.JOB_KIND_CHECKSUMS, lambda job, heartbeat=None: run_checksums(job, heartbeat))


def queue_checksums(conflux, version_ids):
    """
    Queues a checksum job for each version and hands it to the studio's chosen executor.

    :return: The new job ids
    """
    import jobs
    from database import db_manager

    from example_plugin_lib.context import current_user_id

    algorithm = conflux.settings.studio.get(ids.Settings.ALGORITHM, ids.DEFAULTS[ids.Settings.ALGORITHM])
    executor = conflux.settings.studio.get(ids.Settings.EXECUTOR, ids.DEFAULTS[ids.Settings.EXECUTOR])
    from jobs.executors import executor_names
    if executor not in executor_names():
        conflux.logger.warning(f"Executor '{executor}' isn't available here; running checksums locally")
        executor = "local"
    job_ids = []
    for version_id in version_ids:
        version = db_manager.get_product_version(version_id)
        if version is None:
            continue
        job_id = db_manager.create_media_job(version["project_id"], version_id, ids.JOB_KIND_CHECKSUMS,
                                             settings={"algorithm": algorithm}, executor=executor,
                                             created_by=current_user_id(conflux))
        jobs.start_job(job_id)  # an executor that isn't on this computer leaves it queued, and says why
        job_ids.append(job_id)
    conflux.logger.info(f"Queued checksums for {len(job_ids)} version(s) ({executor})")
    return job_ids


def files_of(representation):
    """Every file of a representation: one file, or each frame of an image sequence (path with ####)."""
    path = representation["path"]
    if "#" in os.path.basename(path) and representation.get("frame_start") is not None:
        from jobs.review import frame_files
        return list(dict.fromkeys(frame_files(representation)))  # a missing frame repeats the previous one
    return [path] if os.path.isfile(path) else []


def checksum(path, algorithm="sha256", chunk_size=1024 * 1024):
    digest = hashlib.new(algorithm)
    with open(path, "rb") as file:
        for chunk in iter(lambda: file.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()


def run_checksums(job, heartbeat=None):
    """The runner: checksums every file of the job's version. Runs on whichever computer took the job."""
    from database import db_manager

    heartbeat = heartbeat or (lambda text: None)
    algorithm = (job.get("settings") or {}).get("algorithm") or "sha256"
    if algorithm not in ids.ALGORITHMS:
        raise ValueError(f"Unknown checksum algorithm '{algorithm}'")
    files = [path for representation in db_manager.get_representations(job["version_id"])
             if representation.get("role") == "original" for path in files_of(representation)]
    if not files:
        return "skipped", "No files to check", ""

    lines = []
    for number, path in enumerate(files, 1):
        if number == 1 or number % 50 == 0:
            heartbeat(f"{number} of {len(files)}")
        # Portable paths in the log, so it reads the same on every OS
        lines.append(f"{checksum(path, algorithm)}  {paths.to_portable(path)}")
    message = f"{len(files)} file(s) checked ({algorithm})"

    version = db_manager.get_product_version(job["version_id"]) or {}
    name = f"{version.get('product', 'version')} v{int(version.get('version') or 0):03}"
    notifications.send_from_plugin(ids.KIND_CHECKSUMS_DONE, f"Checksums written for {name}", body=message,
                                   recipients=[job["created_by"]] if job.get("created_by") else (),
                                   link={"version_id": job["version_id"]}, project_id=job.get("project_id"))
    return "done", message, "\n".join(lines)
