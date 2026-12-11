# Permissions

Code: [`permissions.py`](../example_plugin/example_plugin_lib/permissions.py).

## Conflux's roles

Every user has one role: **admin**, **supervisor**, **lead**, **producer** or **artist**. Each role has a set of
Conflux permissions (PUBLISH, SET_STATUS, APPROVE_VERSIONS, EDIT_STUDIO_SETTINGS, MANAGE_PLUGINS, ...). Admins always
have every permission.

## Your own permission

```python
conflux.add_permission("MY_TOOL_SUBMIT", roles=["supervisor", "lead"], description="Submit renders to the farm")
```

- **Name:** upper case, starting with your plugin id, and not one of Conflux's own (Conflux refuses those).
- **roles:** the roles that get it. Admins are added for you.
- **description:** shown wherever permissions are listed.

Then use it in two places:

```python
# 1. Hide the entry from people without it
conflux.add_action("version", ids.ACTION_CHECKSUMS, "Write Checksums", callback, permission=ids.PERMISSION_CHECKSUMS)

# 2. Check before doing the work: tools can also be run from shelves and scripts
if not conflux.has_permission(ids.PERMISSION_CHECKSUMS):
    dialogs.warn(None, "Write Checksums", "You don't have permission to write checksums.")
    return
```

Conflux's own permissions work the same way: `permission="PUBLISH"`, `conflux.has_permission("APPROVE_VERSIONS")`.

## When to add one

Add a permission when an action costs something (farm time, storage, a client email) or changes shared data in a
way that's hard to undo. Don't add one for things everyone may do: every permission is something an admin has to
think about.

Permissions only exist while the plugin is loaded. A plugin that's disabled for a project also takes its
permission away there.
