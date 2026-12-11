"""
A tab: a panel of your own (conflux.add_tab(title, widget, icon=None)).

In the Conflux app it's a tab in the main window; inside a DCC it's a tab in the Conflux window. Build it with
qtpy (never PySide2/PySide6/PyQt directly), so the same code runs on whatever Qt binding the DCC ships.

Match the Conflux look with the theme's roles rather than your own colours or fonts:
    set_role(label, "title" | "heading" | "section" | "hint" | "error")
and Conflux's own widgets: ui.settings_widgets.Section / Callout, components.toggle.ToggleSwitch, ui.dialogs.
"""

from qtpy.QtWidgets import QHBoxLayout, QLabel, QLineEdit, QListWidget, QPushButton, QVBoxLayout, QWidget

from example_plugin_lib import ids, notifications, tools
from example_plugin_lib.context import current_context_label, current_user_id


def register(conflux):
    panel = ExamplePanel(conflux)
    conflux.add_tab("Example Plugin", panel, icon=conflux.resource("icon.svg"))
    return panel


class ExamplePanel(QWidget):
    """Where Conflux is running, a remembered per-user setting, a test notification and recent events."""

    MAX_EVENTS = 200

    def __init__(self, conflux):
        super().__init__()
        from ui.settings_widgets import Section
        from ui.theme import set_role

        self.conflux = conflux
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        title = QLabel("Example Plugin")
        set_role(title, "title")
        hint = QLabel("A template for your own plugins. Each part of this tab lives in example_plugin_lib/tabs.py.")
        set_role(hint, "hint")
        hint.setWordWrap(True)
        layout.addWidget(title)
        layout.addWidget(hint)

        where = Section("Where you are")
        self.project_label = QLabel()
        self.context_label = QLabel()
        where.addWidget(self.project_label)
        where.addWidget(self.context_label)
        layout.addWidget(where)

        greeting = Section("Greeting", "A per-user setting: everyone has their own (conflux.settings.get/set).")
        row = QHBoxLayout()
        self.greeting_edit = QLineEdit(tools.greeting(conflux))
        save = QPushButton("Remember")
        save.clicked.connect(self.remember_greeting)
        hello = QPushButton("Say Hello")
        hello.clicked.connect(lambda: tools.say_hello(conflux))
        row.addWidget(self.greeting_edit, 1)
        row.addWidget(save)
        row.addWidget(hello)
        greeting.addLayout(row)
        layout.addWidget(greeting)

        notify = Section("Notifications", "Sends you a test notification: it shows in your bell, and in any outside "
                                          "channel the studio switched on.")
        test = QPushButton("Send Me a Test Notification")
        test.clicked.connect(self.send_test)
        notify.addWidget(test)
        layout.addWidget(notify)

        events = Section("Events", "What this Conflux reported while the plugin was loaded (events.py).")
        self.events = QListWidget()
        events.addWidget(self.events)
        layout.addWidget(events, 1)
        self.refresh()

    def refresh(self):
        project = self.conflux.project
        name = project.name if project else "none"
        self.project_label.setText(f"Project: {name}   ·   running in {self.conflux.dcc}")
        self.context_label.setText(f"Context: {current_context_label()}")

    def remember_greeting(self):
        self.conflux.settings.set(ids.Settings.GREETING, self.greeting_edit.text().strip() or "Hello")

    def send_test(self):
        from ui import dialogs
        user_id = current_user_id(self.conflux)
        if user_id is None:
            dialogs.warn(self, "Example Plugin", "Sign in to get notifications.")
            return
        sent = notifications.send_from_plugin(ids.KIND_TEST, "Test from the Example Plugin",
                                              body=f"{tools.greeting(self.conflux)}! Notifications work.",
                                              recipients=[user_id])
        if sent is None:
            dialogs.info(self, "Example Plugin", "Nothing was sent: you may have muted Example Plugin test "
                                                 "notifications in Preferences > Notifications.")

    def add_event(self, text):
        """Called by events.py for every event; also keeps the labels up to date."""
        self.events.insertItem(0, text)
        while self.events.count() > self.MAX_EVENTS:
            self.events.takeItem(self.events.count() - 1)
        self.refresh()
