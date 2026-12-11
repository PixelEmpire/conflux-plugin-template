# Testing

Code: [`tests/`](../tests).

## Running the tests

The tests run inside a Conflux checkout, so they test your plugin against real Conflux code, a real (temporary)
database and real publishes.

1. Get Conflux next to your plugin, or anywhere you like. A checkout of the Conflux your studio runs is best:
   ```
   git clone https://github.com/PixelEmpire/Conflux.git
   ```
2. Install Conflux's requirements and the plugin's development tools, ideally in a virtual environment:
   ```
   pip install -r Conflux/requirements.txt -r my-tool/requirements-dev.txt
   ```
3. Run the tests from your plugin's folder:
   ```
   python -m pytest
   ```
   If Conflux isn't in a folder called `Conflux` next to your plugin, say where it is with `CONFLUX_ROOT`:
   ```
   CONFLUX_ROOT=/path/to/Conflux python -m pytest              (Linux, macOS)
   $env:CONFLUX_ROOT="C:\path\to\Conflux"; python -m pytest    (Windows PowerShell)
   ```

On a computer without a display (a server, CI on Linux), set `QT_QPA_PLATFORM=offscreen`.

Run one test with `python -m pytest -k checksum`. Lint with `ruff check .`.

## How the tests work

`tests/conftest.py` finds Conflux, puts it and the plugin folder on `sys.path`, and borrows Conflux's own test
fixtures. Each test gets a fresh database and clean global state.

| Fixture | Gives |
| --- | --- |
| `qapp` | A `QApplication` (the plugin's tests use it everywhere) |
| `db` | A fresh, migrated database (`db_manager`) |
| `users` | Users `boss` (admin), `leah` (lead) and `artie` (artist): `{username: id}` |
| `login` | `login("leah")` signs that user in and returns the `UserManager` |
| `studio` | Project ALPHA on a temporary storage root `probe`, created by leah: `.project_manager`, `.project`, `.global_config` |
| `shot_setup` | ALPHA with SEQ_010/SH010 and an asset, artie signed in |
| `event_bus` | Conflux's event bus |
| `messages` | Captures `ui.dialogs` messages instead of showing them: `[(kind, title, text)]` |

Helpers worth knowing: `tests.conftest.touch(path)` makes a file; `tests.test_media.publish(setup, files)` publishes
files and returns each instance's data (with `record["version_id"]`); `tests.test_publisher.frames(folder, name,
first, last)` makes an image sequence.

In `test_plugin.py`, `load(dcc=..., user_manager=..., host=..., event_bus=..., project_manager=...)` loads the
plugin the way Conflux does and checks it loaded. `fake_host("houdini")` stands in for a DCC.

## What to test

Use the example's tests as the pattern:

- **Loading** in every app in `dccs` (`test_loads_standalone_with_everything`, `test_dcc_only_tools`,
  `test_loads_headless_without_widgets`): the right tools, tabs, pages and registrations in each.
- **Reload** (`test_reload_picks_up_fresh_modules`).
- **Each feature**: actions with and without permission, a job run end to end (`run_job`), a channel delivering, a
  publish check warning and its project switch, before-launch steps changing the environment, settings pages saving
  (including the secret staying out of the database), events being handled and bad payloads caught.
- **Cross-OS**: paths saved portable (`"{probe}/..."` in the database).

## CI

`.github/workflows/tests.yml` runs on every push to `main` and every pull request:

1. **Lint**: `ruff check .` and a check that `plugin.json` is valid JSON.
2. **Tests** on Windows, Linux and macOS, against each Conflux branch or tag in the `CONFLUX_REFS` repository
   variable (default `["development"]`). Add a released version as Conflux makes them, e.g.
   `["v1.1", "development"]`: testing against the oldest version you support (your `min_conflux`) and the newest
   catches compatibility problems both ways.

Repository settings (Settings > Secrets and variables > Actions):

| Name | Kind | Meaning |
| --- | --- | --- |
| `CONFLUX_REPOSITORY` | Variable | Where Conflux comes from (default `PixelEmpire/Conflux`), e.g. your studio's fork |
| `CONFLUX_REFS` | Variable | JSON list of Conflux branches or tags to test against |
| `CONFLUX_CHECKOUT_TOKEN` | Secret | A token that can read Conflux, needed while Conflux's repository is private (a fine-grained token with read access to its contents) |

Without access to Conflux, the test jobs skip with a warning and lint still runs.

The workflow also installs your plugin's `requires_packages`, so tests see the same packages the plugin needs.
