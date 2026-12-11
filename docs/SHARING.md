# Sharing

To install a plugin, copy its folder where Conflux looks. Nothing needs building or signing. This guide covers
installing for a studio or a project, versions, and Conflux compatibility. Signed packages and Conflux Exchange are
optional extras, covered at the end.

## Where Conflux looks

Conflux searches these folders in order. Each one holds plugin folders (folders with a `plugin.json`). When two
plugins share an id, the later folder wins:

| Order | Folder | Source shown | Use it for |
| --- | --- | --- | --- |
| 1 | `plugins/` inside Conflux | Built in | Conflux's own (none ship today) |
| 2 | `plugin_paths:` in `config/global_config.yaml`, then `CONFLUX_PLUGIN_PATH` | Studio | Your studio's plugins, and development |
| 3 | The studio's supplied plugins folder (Preferences > Studio > Supplied plugins) | Supplied | Signed packages installed from the Plugin Manager |
| 4 | `<project>/_pipeline/plugins` | Project | Plugins only one project uses |

## Installing for a studio

1. Put the plugin folder (`my_tool/`, not the whole repository) in a folder on shared storage, e.g.
   `S:\pipeline\conflux_plugins\my_tool`. Several plugins can share the parent folder.
2. Add the parent folder to `plugin_paths:` in Conflux's `config/global_config.yaml`:
   ```yaml
   plugin_paths:
     - "S:/pipeline/conflux_plugins"
   ```
   For a studio with Windows, Linux and macOS computers, set `CONFLUX_PLUGIN_PATH` per computer instead (e.g. through
   your machine setup), since each OS mounts the share at a different place.
3. Restart Conflux (or press **Reload Plugins**). The plugin shows as **Studio** in the Plugin Manager.
4. It's on in every project unless `enabled_by_default` is `false`. Projects switch it on or off in the Plugin
   Manager (saved in the project's config).

The notification sender and farm nodes find plugins the same way: the sender's `config/sender.yaml` also takes
`plugin_paths:`.

**Updating:** replace the folder's contents and ask people to press Reload Plugins or restart. For careful updates,
put each version in its own folder (`my_tool_1.2.0/`) and switch `plugin_paths` once it's tested, or use a signed
package (below), which keeps every version and can roll back.

## Installing for one project

Put the plugin folder in `<project>/_pipeline/plugins/`. Only that project sees it. Useful for show-specific tools,
or for trying a new version on one project before the studio.

## Versions

Use `MAJOR.MINOR.PATCH` in `plugin.json`:

| Change | Bump | Example |
| --- | --- | --- |
| Something that breaks how people or other plugins use it: a removed tool, a renamed setting, a changed job kind | MAJOR | 1.4.2 → 2.0.0 |
| New features that don't break anything | MINOR | 1.4.2 → 1.5.0 |
| Fixes only | PATCH | 1.4.2 → 1.4.3 |

Write each release in `CHANGELOG.md`, and tag it in git (`git tag v1.5.0`). When several versions of a plugin are
found, a project can pin one in the Plugin Manager (**Versions**).

## Conflux compatibility

- Set `min_conflux` to the oldest Conflux you've tested with. Older Conflux shows **Needs Conflux X** instead of
  loading a plugin that would fail.
- Test against that version and the newest (`CONFLUX_REFS` in CI, see [Testing](TESTING.md#ci)).
- Use only what the plugin API (`conflux.*`) and the modules these guides show give you. Other Conflux internals
  can change between versions.
- When Conflux adds something new you want to use, raise `min_conflux` in the same release.

## Optional: signed packages

A signed package (`.cfxp`) is one file per version that the Plugin Manager can **install**, **roll back** and
**remove**, and that projects can pin. Conflux checks the signature before installing, so nobody can slip changed
files in. You'll want this when a plugin is installed in many studios, or when admins want installs and roll-backs
from the Plugin Manager rather than copying folders.

From a Conflux checkout:

```
python -m core.plugin_packages keygen --out my_signing_key.pem      # once; prints your PUBLIC key
python -m core.plugin_packages build path/to/my_tool --key my_signing_key.pem --out dist
python -m core.plugin_packages verify dist/my_tool-1.0.0.cfxp --trust <your public key>
```

Keep the `.pem` private (never commit it; `.gitignore` already excludes `*.pem` and `*.cfxp`). A studio adds your
**public** key under Preferences > Studio > Supplied plugins > trusted keys, then installs the package with
**Install from File...** in the Plugin Manager.

## Optional: Conflux Exchange

Conflux Exchange is the plugin store inside the Plugin Manager. Studios can add their own Exchange source (a web
address or a shared folder with an `exchange.json`), to offer their in-house plugins with icons, screenshots and
versions; see Conflux's `Documentation/EXCHANGE.md`. For a release workflow that builds, signs and publishes a
package on every version tag, see the conflux-notify plugin's `.github/workflows/release.yml`.
