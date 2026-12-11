"""
Tests for the example plugin. They load the plugin the way Conflux does (PluginManager) and check each feature.
Keep this shape for your own plugin: one test per feature, plus one that loads it everywhere it's meant to run.
"""

import json
import os
import shutil
import subprocess
import sys

import pytest

# "tests" below is Conflux's own tests package (conftest.py puts Conflux first), so these are worked out here
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLUGIN_ID = "example_plugin"  # tools/new_plugin.py renames this
PLUGIN_DIR = os.path.join(REPO, PLUGIN_ID)

pytestmark = pytest.mark.usefixtures("qapp")  # the plugin makes widgets, which need a QApplication


class TabHost:
    """Records the tabs a plugin adds, like Conflux's main window."""

    def __init__(self):
        self.tabs = []

    def add_tab(self, name, widget, icon=None):
        self.tabs.append((name, widget))

    def remove_tab(self, widget):
        self.tabs = [(name, w) for name, w in self.tabs if w is not widget]


def load(dcc="standalone", user_manager=None, host=None, event_bus=None, project_manager=None, plugin_dir=REPO):
    """Loads the plugin like Conflux does, and checks it loaded."""
    from core.plugin_manager import LOADED, PluginManager
    window = TabHost() if dcc != "service" else None
    manager = PluginManager(plugin_dir=plugin_dir, main_window=window, dcc_name=dcc, user_manager=user_manager,
                            host=host, event_bus=event_bus, project_manager=project_manager)
    manager.load_plugins()
    info = manager.plugins[PLUGIN_ID]
    assert info.state == LOADED, info.error
    return manager, info, window


def ids():
    from example_plugin_lib import ids as plugin_ids
    return plugin_ids


def fake_host(name):
    from integrations.host import Host

    class FakeHost(Host):
        is_standalone = False

    FakeHost.name = name
    return FakeHost(dcc_definitions={})


# ==================== The manifest ====================

def test_manifest():
    manifest = json.load(open(os.path.join(PLUGIN_DIR, "plugin.json"), encoding="utf-8"))
    assert manifest["id"] == PLUGIN_ID == ids().PLUGIN_ID
    for key in ("name", "version", "summary", "description", "author", "dccs", "entry", "min_conflux", "license"):
        assert manifest.get(key), f"plugin.json needs '{key}'"
    assert "service" in manifest["dccs"]  # the job kind and the notification channel run headless too
    assert os.path.isfile(os.path.join(PLUGIN_DIR, manifest["icon"]))


# ==================== Loading everywhere ====================

def test_loads_standalone_with_everything(studio, login, event_bus):
    from core import dcc_launcher, notifications, permissions
    from jobs import executors, run
    from publishing import pipeline
    i = ids()
    manager, info, window = load(user_manager=login("boss"), event_bus=event_bus)

    assert [tool.id for tool in manager.available_tools()] == [i.TOOL_HELLO]
    assert [name for name, _ in window.tabs] == ["Example Plugin"]
    assert [page.title for _info, page in manager.settings_pages()] == [
        "Example Plugin", "Example Plugin (project)", "Example Plugin (me)"]
    assert [a.id for a in manager.actions_for("published_file")] == [i.ACTION_COPY_PATH]
    assert [a.id for a in manager.actions_for("version")] == [i.ACTION_CHECKSUMS]
    assert [a.id for a in manager.actions_for("shot")] == [i.ACTION_FRAME_RANGE]
    assert i.PERMISSION_CHECKSUMS in permissions.PLUGIN_PERMISSIONS
    assert {i.KIND_CHECKSUMS_QUEUED, i.KIND_CHECKSUMS_DONE, i.KIND_TEST} <= set(notifications.KINDS)
    assert i.CHANNEL_LOG_FILE in notifications.channels()
    assert i.JOB_KIND_CHECKSUMS in run.job_kinds()
    assert i.EXECUTOR_PROCESS in executors.executor_names()
    assert any(owner == PLUGIN_ID for _folder, owner in pipeline.EXTRA_FOLDERS)
    assert {owner for _dcc, _f, owner in dcc_launcher.BEFORE_LAUNCH_FUNCTIONS} == {PLUGIN_ID}


@pytest.mark.parametrize("dcc, extra_tool", [("houdini", "houdini_note"), ("blender", "blender_note")])
def test_dcc_only_tools(studio, dcc, extra_tool):
    from jobs import executors
    manager, _info, _window = load(dcc=dcc, host=fake_host(dcc))
    assert {tool.id for tool in manager.available_tools()} == {ids().TOOL_HELLO, f"{PLUGIN_ID}.{extra_tool}"}
    assert ids().EXECUTOR_PROCESS not in executors.executor_names()  # sys.executable is the DCC in there


def test_loads_headless_without_widgets(studio):
    from core import notifications
    from jobs import run
    manager, info, _window = load(dcc="service")
    assert manager.available_tools() == [] and manager.settings_pages() == [] and info.tabs == []
    assert ids().JOB_KIND_CHECKSUMS in run.job_kinds()
    assert ids().CHANNEL_LOG_FILE in notifications.channels()


def test_reload_picks_up_fresh_modules(studio, login):
    manager, _info, window = load(user_manager=login("boss"))
    import example_plugin_lib.ids as first
    manager.reload_plugins()
    import example_plugin_lib.ids as second
    assert first is not second  # edited files are read again on Reload Plugins
    assert [name for name, _ in window.tabs] == ["Example Plugin"]  # the old tab was removed


# ==================== Permissions and actions ====================

def test_checksum_action_needs_the_permission(studio, login):
    manager, _info, _window = load(user_manager=login("boss"))
    allowed = {name: [a.id for a in manager.actions_for("version", user_manager=login(name))]
               for name in ("boss", "leah", "artie")}
    assert allowed == {"boss": [ids().ACTION_CHECKSUMS], "leah": [ids().ACTION_CHECKSUMS], "artie": []}


def test_frame_range_action(studio, messages):
    from example_plugin_lib import actions
    shot = studio.project_manager.add_shot(studio.project, studio.project_manager.add_sequence(studio.project, "S"),
                                           "SH010")
    shot.cut_in, shot.cut_out, shot.handles_head, shot.handles_tail = 1001, 1048, 8, 8
    actions.show_frame_range([shot])
    assert messages[-1][2] == "Cut: 1001-1048 (48 frames)\nWith handles: 993-1056"


def test_copy_path(studio, login, qapp):
    from example_plugin_lib import actions
    manager, _info, _window = load(user_manager=login("boss"))
    actions.copy_paths(manager.context(PLUGIN_ID), [{"path": "/a/b.exr"}, {"path": "/a/c.exr"}])
    assert qapp.clipboard().text() == "/a/b.exr\n/a/c.exr"


# ==================== Jobs and notifications ====================

def _publish(setup, names):
    from tests.test_media import publish
    from tests.conftest import touch
    files = [touch(str(setup["tmp"] / "src" / name), f"data {name}") for name in names]
    return publish(setup, files)[0]["record"]["version_id"]


def test_checksum_job_writes_the_log_and_notifies(shot_setup, login, users, monkeypatch, messages):
    import hashlib
    from database import db_manager
    from jobs.run import run_job
    import jobs
    version_id = _publish(shot_setup, ["plate_v001.mov"])
    manager, _info, _window = load(user_manager=login("leah"))
    started = []
    monkeypatch.setattr(jobs, "start_job", lambda job_id: started.append(job_id))

    from example_plugin_lib import actions
    actions.write_checksums(manager.context(PLUGIN_ID), [{"id": version_id}])
    assert len(started) == 1 and "Queued 1 checksum job" in messages[-1][2]

    assert run_job(started[0]) == "done"
    job = db_manager.get_media_job(started[0])
    assert job["message"] == "1 file(s) checked (sha256)"
    representation = [r for r in db_manager.get_representations(version_id) if r["role"] == "original"][0]
    digest = hashlib.sha256(open(representation["path"], "rb").read()).hexdigest()
    assert digest in job["log"] and "{probe}/" in job["log"]  # portable paths in the log

    kinds = [n["kind"] for n in db_manager.get_user_notifications(users["leah"])]
    assert ids().KIND_CHECKSUMS_DONE in kinds  # sent with no actor, so the person who asked gets it
    published_by_artie = [n["kind"] for n in db_manager.get_user_notifications(users["artie"])]
    assert ids().KIND_CHECKSUMS_QUEUED in published_by_artie


def test_checksum_job_skips_a_version_without_files(shot_setup):
    from example_plugin_lib import job_kinds
    from database import db_manager
    version_id = _publish(shot_setup, ["notes_v001.mov"])
    for representation in db_manager.get_representations(version_id):
        if os.path.isfile(representation["path"]):
            os.remove(representation["path"])
    state, message, _log = job_kinds.run_checksums({"version_id": version_id, "settings": {}})
    assert (state, message) == ("skipped", "No files to check")


def test_unknown_executor_falls_back_to_local(shot_setup, login, monkeypatch):
    import jobs
    from database import db_manager
    from example_plugin_lib import job_kinds
    version_id = _publish(shot_setup, ["a_v001.mov"])
    manager, _info, _window = load(user_manager=login("boss"))
    conflux = manager.context(PLUGIN_ID)
    conflux.settings.studio.set(ids().Settings.EXECUTOR, "deadline")
    monkeypatch.setattr(jobs, "start_job", lambda job_id: True)
    job_id, = job_kinds.queue_checksums(conflux, [version_id])
    assert db_manager.get_media_job(job_id)["executor"] == "local"


def test_log_file_channel(studio, tmp_path):
    from core.plugin_api import PluginSettings
    from example_plugin_lib.notifications import LogFileChannel
    settings = PluginSettings(PLUGIN_ID)
    channel = LogFileChannel(settings=settings)
    notification = {"kind": "note.added", "title": "A note", "link": {"version_id": 4}, "project_id": 1}
    assert not channel.wants(notification)  # no file set yet

    from database import db_manager
    log = os.path.join(studio.global_config["storage_roots"][0]["linux"], "logs", "n.jsonl")
    from database.storage_paths import to_portable
    db_manager.set_plugin_setting(PLUGIN_ID, ids().Settings.LOG_FILE, to_portable(log), project_id=0)
    assert channel.wants(notification)
    channel.deliver(notification)
    record = json.loads(open(log, encoding="utf-8").read().splitlines()[0])
    assert record["title"] == "A note" and record["link"] == "conflux://version/4"


def test_test_notification_reaches_you(studio, login, users):
    from database import db_manager
    manager, info, window = load(user_manager=login("leah"))
    panel = window.tabs[0][1]
    panel.send_test()
    assert ids().KIND_TEST in [n["kind"] for n in db_manager.get_user_notifications(users["leah"])]


# ==================== Publish checks ====================

def test_spaces_warning_and_its_project_switch(shot_setup, login):
    from database import db_manager
    from tests.conftest import touch
    from tests.test_publisher import make_context, run_publish, target_for
    load(user_manager=login("artie"))

    def publish(name):
        context = make_context(shot_setup, target_for(shot_setup, department="Comp", task="comp"))
        context.dropped_paths = [touch(str(shot_setup["tmp"] / "src" / name))]
        _success, results, _pipeline = run_publish(context)
        return [r for r in results if r.plugin.label.startswith("File names without spaces")]

    warned, = publish("my plate_v001.mov")
    assert warned.status == "warning" and "my plate_v001.mov" in warned.message
    db_manager.set_plugin_setting(PLUGIN_ID, ids().Settings.WARN_SPACES, False,
                                  project_id=shot_setup["project"].id)
    assert all(r.status != "warning" for r in publish("my plate_v002.mov"))


# ==================== Launching DCCs ====================

def test_before_launch_steps(shot_setup, monkeypatch):
    from core.context import PipelineContext
    from example_plugin_lib import launch
    context = PipelineContext.from_selection(shot_setup["project"], shot=shot_setup["shot"], department="Lighting",
                                             task="light")
    env = {}
    launch.add_context(env, "nuke", context)
    assert env[ids().ENV_CONTEXT] == context.label() and env[ids().ENV_PROJECT] == "ALPHA"

    folder = os.path.join(PLUGIN_DIR, "dcc", "houdini")
    env = {"HOUDINI_PATH": os.pathsep.join(["/conflux/startup", "&"])}
    launch.add_houdini_folder(env, "houdini", context)
    assert env["HOUDINI_PATH"].split(os.pathsep) == ["/conflux/startup", folder, "&"]


# ==================== Settings pages ====================

def test_studio_page_saves_settings_and_a_secret(studio, login, tmp_path, monkeypatch):
    from core import secret_store
    from database import db_manager
    from example_plugin_lib import settings_pages
    monkeypatch.setenv(secret_store.PATH_ENV, str(tmp_path / "secrets.yaml"))
    manager, _info, _window = load(user_manager=login("boss"))
    page = settings_pages.StudioPage(manager.context(PLUGIN_ID))
    page.algorithm.setCurrentText("md5")
    outside = str(tmp_path / "not_shared.jsonl")
    page.log_file.setText(outside)
    assert "storage root" in page.validate()
    shared = os.path.join(studio.global_config["storage_roots"][0]["linux"], "n.jsonl")
    page.log_file.setText(shared)
    page.token.setText("s3cret")
    assert page.validate() is None
    page.save()
    S = ids().Settings
    assert db_manager.get_plugin_setting(PLUGIN_ID, S.ALGORITHM, project_id=0) == "md5"
    assert db_manager.get_plugin_setting(PLUGIN_ID, S.LOG_FILE, project_id=0) == "{probe}/n.jsonl"
    assert secret_store.get(PLUGIN_ID, S.API_TOKEN) == "s3cret"
    assert "s3cret" not in json.dumps(db_manager.get_plugin_settings(PLUGIN_ID, project_id=0))


def test_project_and_user_pages(studio, login):
    from example_plugin_lib import settings_pages
    studio.project_manager.current_project = studio.project
    manager, _info, _window = load(user_manager=login("boss"), project_manager=studio.project_manager)
    conflux = manager.context(PLUGIN_ID)
    project_page = settings_pages.ProjectPage(conflux)
    project_page.warn_spaces.setChecked(False)
    project_page.save()
    assert conflux.settings.project.get(ids().Settings.WARN_SPACES) is False

    user_page = settings_pages.UserPage(conflux)
    user_page.greeting.setText("")
    assert user_page.validate() == "Enter a greeting"
    user_page.greeting.setText("Kia ora")
    user_page.save()
    assert conflux.settings.get(ids().Settings.GREETING) == "Kia ora"


# ==================== Events ====================

def test_events_are_described_and_never_break_conflux(studio, login, event_bus):
    from example_plugin_lib import events
    manager, info, window = load(user_manager=login("boss"), event_bus=event_bus)
    panel = window.tabs[0][1]
    event_bus.emit_event("product_published", {"publish": {"product": "plate_main", "version": 3}})
    assert panel.events.item(0).text() == "Published plate_main v003"
    seen = []
    events.handle(manager.context(PLUGIN_ID), "context_changed", {"context": object()}, seen.append)
    assert seen == ["context_changed (AttributeError reading it)"]


# ==================== Making it your own ====================

def test_new_plugin_script_renames_everything(tmp_path, studio):
    copy = tmp_path / "my-tool"
    shutil.copytree(REPO, copy, ignore=shutil.ignore_patterns(".git", "__pycache__", ".pytest_cache"))
    result = subprocess.run([sys.executable, str(copy / "tools" / "new_plugin.py"), "my_tool", "My Tool",
                             "--author", "My Studio"], capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    assert (copy / "my_tool" / "my_tool_lib" / "ids.py").is_file() and not (copy / PLUGIN_ID).exists()
    leftovers = []
    for folder, _dirs, files in os.walk(copy):
        for name in files:
            path = os.path.join(folder, name)
            if name.endswith((".py", ".json", ".md", ".yml")) and not path.endswith("new_plugin.py"):
                text = open(path, encoding="utf-8").read()
                if PLUGIN_ID in text or "EXAMPLE_PLUGIN" in text:
                    leftovers.append(os.path.relpath(path, copy))
    assert leftovers == []
    manifest = json.load(open(copy / "my_tool" / "plugin.json", encoding="utf-8"))
    assert (manifest["id"], manifest["name"], manifest["version"], manifest["author"]) == \
        ("my_tool", "My Tool", "0.1.0", "My Studio")

    # The renamed plugin loads, with its own ids
    from core.plugin_manager import LOADED, PluginManager
    sys.path.insert(0, str(copy / "my_tool"))
    try:
        manager = PluginManager(plugin_dir=str(copy), main_window=TabHost(), dcc_name="standalone")
        manager.load_plugins()
        assert manager.plugins["my_tool"].state == LOADED, manager.plugins["my_tool"].error
        assert [tool.id for tool in manager.available_tools()] == ["my_tool.hello"]
    finally:
        sys.path.remove(str(copy / "my_tool"))


def test_houdini_check_only_loads_in_houdini(studio, monkeypatch):
    import types
    from publishing.pipeline import PublishWarning, discover_plugins
    load()
    labels = lambda host: [p.label for p in discover_plugins(host)[0]]  # noqa: E731
    assert "Scene saved (Example Plugin)" not in labels("standalone")
    houdini_checks = [p for p in discover_plugins("houdini")[0] if p.label == "Scene saved (Example Plugin)"]
    assert len(houdini_checks) == 1

    hip = types.SimpleNamespace(hasUnsavedChanges=lambda: True)
    monkeypatch.setitem(sys.modules, "hou", types.SimpleNamespace(hipFile=hip))
    with pytest.raises(PublishWarning):
        houdini_checks[0].process(None, None)
