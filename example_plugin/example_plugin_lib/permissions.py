"""
A permission of the plugin's own: conflux.add_permission(name, roles, description).

Conflux's roles are admin, supervisor, lead, producer and artist; admin always gets every permission. Use the name
as a tool's or action's `permission` (people without it don't see the entry) and check it with
conflux.has_permission(name) before doing the work, since a tool can also be run from a shelf or a script.
"""

from example_plugin_lib import ids


def register(conflux):
    conflux.add_permission(ids.PERMISSION_CHECKSUMS, roles=["supervisor", "lead"],
                           description="Write checksums for published versions (Example Plugin)")
