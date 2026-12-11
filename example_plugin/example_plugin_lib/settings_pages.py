"""
Settings pages under Preferences > Plugins (conflux.add_settings_page(title, factory, scope)).

factory(conflux) returns a widget. scope decides who may change the page; Conflux shows it read-only to everyone else:

| scope   | Who can change it        | Store values with                                   |
| ------- | ------------------------ | --------------------------------------------------- |
| user    | everyone, for themselves | conflux.settings.get / set                          |
| studio  | EDIT_STUDIO_SETTINGS     | conflux.settings.studio.get / set, and secrets      |
| project | EDIT_PROJECT_SETTINGS    | conflux.settings.project.get / set (open project)   |

The widget may have:
- validate() -> error text or None: called before saving; an error keeps Preferences open.
- save(): called when the user presses Save. Raise to report a failure (it's shown, the other pages still save).

Secrets (tokens, webhook URLs) are never stored in the database. set_secret() writes the studio's secrets file, which
only administrators' computers and the Conflux sender can read. Never show a saved secret: show that it's set.
"""

from qtpy.QtWidgets import (QComboBox, QFileDialog, QFormLayout, QHBoxLayout, QLineEdit, QPushButton, QVBoxLayout,
                            QWidget)

from example_plugin_lib import ids, paths

S = ids.Settings


def register(conflux):
    conflux.add_settings_page("Example Plugin", StudioPage, scope="studio")
    conflux.add_settings_page("Example Plugin (project)", ProjectPage, scope="project")
    conflux.add_settings_page("Example Plugin (me)", UserPage, scope="user")


class StudioPage(QWidget):
    """Studio-wide settings: checksum jobs, the log file channel and a secret."""

    def __init__(self, conflux):
        super().__init__()
        from ui.settings_widgets import Section
        self.conflux = conflux
        studio = conflux.settings.studio
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        jobs = Section("Checksum jobs", "Write Checksums (right-click a version) queues one job per version.")
        form = QFormLayout()
        self.algorithm = QComboBox()
        self.algorithm.addItems(ids.ALGORITHMS)
        self.algorithm.setCurrentText(studio.get(S.ALGORITHM, ids.DEFAULTS[S.ALGORITHM]))
        self.executor = QComboBox()
        for name, label in _executors():
            self.executor.addItem(label, name)
        current = self.executor.findData(studio.get(S.EXECUTOR, ids.DEFAULTS[S.EXECUTOR]))
        self.executor.setCurrentIndex(max(current, 0))
        form.addRow("Algorithm", self.algorithm)
        form.addRow("Run on", self.executor)
        jobs.addLayout(form)
        layout.addWidget(jobs)

        log = Section("Log file channel", "Switch the channel on in Preferences > Notifications > Outside channels. "
                                          "Pick a file on shared storage so the sender computer can write it.")
        row = QHBoxLayout()
        self.log_file = QLineEdit(paths.to_local(studio.get(S.LOG_FILE, "")) or "")
        self.log_file.setPlaceholderText("e.g. S:/pipeline/logs/notifications.jsonl")
        browse = QPushButton("Browse...")
        browse.clicked.connect(self.browse)
        row.addWidget(self.log_file, 1)
        row.addWidget(browse)
        log.addLayout(row)
        layout.addWidget(log)

        secret = Section("API token (secret)", "An example secret. It's saved in the studio's secrets file, never in "
                                                "the database, and only administrators' computers can read it.")
        self.token = QLineEdit()
        self.token.setEchoMode(QLineEdit.EchoMode.Password)
        self.token.setPlaceholderText("Saved: type to replace" if conflux.settings.has_secret(S.API_TOKEN)
                                      else "Not set")
        secret.addWidget(self.token)
        layout.addWidget(secret)
        layout.addStretch(1)

    def browse(self):
        path, _ = QFileDialog.getSaveFileName(self, "Notification log file", self.log_file.text(),
                                              "JSON lines (*.jsonl);;All files (*)")
        if path:
            self.log_file.setText(path)

    def validate(self):
        path = self.log_file.text().strip()
        if path and paths.has_storage_roots() and paths.to_portable(path) == path:
            return ("The log file isn't under a storage root, so other computers (and other operating systems) "
                    "can't find it. Pick a file on the studio's shared storage.")
        return None

    def save(self):
        studio = self.conflux.settings.studio
        studio.set(S.ALGORITHM, self.algorithm.currentText())
        studio.set(S.EXECUTOR, self.executor.currentData())
        path = self.log_file.text().strip()
        studio.set(S.LOG_FILE, paths.to_portable(path) if path else None)  # portable: readable on every OS
        if self.token.text():
            self.conflux.settings.set_secret(S.API_TOKEN, self.token.text())  # raises if there's no secrets file
            self.token.clear()


class ProjectPage(QWidget):
    """The open project's settings: used by the publish check in publish/common/validate_file_names.py."""

    def __init__(self, conflux):
        super().__init__()
        from components.toggle import ToggleSwitch
        from ui.settings_widgets import Callout, Section
        self.conflux = conflux
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)
        if conflux.project is None:
            layout.addWidget(Callout("Open a project to change its settings."))
            self.warn_spaces = None
            layout.addStretch(1)
            return
        checks = Section("Publish checks", f"For {conflux.project.name} only.")
        self.warn_spaces = ToggleSwitch("Warn about spaces in published file names")
        self.warn_spaces.setChecked(bool(conflux.settings.project.get(S.WARN_SPACES, ids.DEFAULTS[S.WARN_SPACES])))
        checks.addWidget(self.warn_spaces)
        layout.addWidget(checks)
        layout.addStretch(1)

    def save(self):
        if self.warn_spaces is not None:
            self.conflux.settings.project.set(S.WARN_SPACES, self.warn_spaces.isChecked())


class UserPage(QWidget):
    """Each person's own settings."""

    def __init__(self, conflux):
        super().__init__()
        from ui.settings_widgets import Section
        self.conflux = conflux
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)
        box = Section("Greeting", "Used by Say Hello and the Example Plugin tab.")
        self.greeting = QLineEdit(conflux.settings.get(S.GREETING, ids.DEFAULTS[S.GREETING]))
        box.addWidget(self.greeting)
        layout.addWidget(box)
        layout.addStretch(1)

    def validate(self):
        return None if self.greeting.text().strip() else "Enter a greeting"

    def save(self):
        self.conflux.settings.set(S.GREETING, self.greeting.text().strip())


def _executors():
    """[(name, label)] of the executors on this computer."""
    from jobs.executors import executor_names, get_executor
    found = []
    for name in executor_names():
        executor = get_executor(name)
        found.append((name, getattr(executor, "label", "") or name))
    return found
