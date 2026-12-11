"""
Turns this template into your own plugin: renames the plugin's id, folder, helper package, every id that starts
with the plugin id, its permission and environment variable names, and its display name.

    python tools/new_plugin.py my_tool "My Tool"
    python tools/new_plugin.py my_tool "My Tool" --author "My Studio" --repository https://github.com/me/my-tool
    python tools/new_plugin.py my_tool "My Tool" --dry-run          (only lists what would change)

Run it once, from a fresh copy of the template, before you change anything else. It only needs Python 3.8+.
"""

import argparse
import json
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OLD_ID = "example_plugin"
OLD_NAME = "Example Plugin"
TEXT_FILES = (".py", ".json", ".md", ".yml", ".yaml", ".ini", ".txt", ".cfg", ".toml")
SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", "dist", "build", ".venv", "venv"}
THIS_FILE = os.path.abspath(__file__)
ID_PATTERN = re.compile(r"^[a-z][a-z0-9_]{1,40}$")
# Conflux's own names a plugin id can't take
RESERVED = {"core", "ui", "jobs", "database", "publishing", "components", "integrations", "modules", "config",
            "tests", "plugins", "conflux", "review", "notify"}


def replacements(new_id, new_name):
    """Old text -> new text, longest first so "example_plugin_lib" isn't half-replaced."""
    pairs = [
        (f"{OLD_ID}_lib", f"{new_id}_lib"),
        (OLD_ID.upper(), new_id.upper()),
        (OLD_ID, new_id),
        (OLD_NAME, new_name),
        ("Example plugin", new_name),
    ]
    return sorted(pairs, key=lambda pair: -len(pair[0]))


def text_files(root):
    for folder, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in files:
            path = os.path.join(folder, name)
            if os.path.abspath(path) != THIS_FILE and name.endswith(TEXT_FILES):
                yield path


def rewrite(path, pairs, dry_run):
    with open(path, encoding="utf-8") as file:
        text = file.read()
    new = text
    for old, replacement in pairs:
        new = new.replace(old, replacement)
    if new != text:
        if not dry_run:
            with open(path, "w", encoding="utf-8", newline="") as file:
                file.write(new)
        return True
    return False


def update_manifest(path, args, dry_run):
    with open(path, encoding="utf-8") as file:
        manifest = json.load(file)
    manifest.update({"version": "0.1.0", "summary": args.summary, "description": args.summary})
    manifest["author"] = args.author or manifest.get("author", "")
    for key in ("repository", "homepage"):
        manifest.pop(key, None)
    if args.repository:
        manifest["repository"] = args.repository
        manifest["homepage"] = args.repository.rstrip("/") + "#readme"
    manifest["group"] = args.group
    if not dry_run:
        with open(path, "w", encoding="utf-8", newline="\n") as file:
            json.dump(manifest, file, indent=2)
            file.write("\n")


def reset_changelog(path, new_name, dry_run):
    if not dry_run:
        with open(path, "w", encoding="utf-8", newline="\n") as file:
            file.write(f"# Changelog\n\n## 0.1.0 (unreleased)\n\n"
                       f"- First version of {new_name}, from the Conflux plugin template.\n")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Make this template your own plugin.")
    parser.add_argument("id", help="the plugin's id: lower case letters, digits and underscores, e.g. my_tool")
    parser.add_argument("name", help='the name people see, e.g. "My Tool"')
    parser.add_argument("--author", help="you or your studio")
    parser.add_argument("--summary", default="What my plugin does, in one line.", help="one line about it")
    parser.add_argument("--group", default="Tools", help="its category, e.g. Tools, Publishing, Farm, Notifications")
    parser.add_argument("--repository", help="where its code lives, e.g. https://github.com/me/my-tool")
    parser.add_argument("--dry-run", action="store_true", help="only list what would change")
    args = parser.parse_args(argv)

    if not ID_PATTERN.match(args.id) or args.id in RESERVED:
        parser.error(f"'{args.id}' can't be a plugin id: use 2-41 lower case letters, digits and underscores, "
                     f"starting with a letter, and not one of {', '.join(sorted(RESERVED))}")
    old_folder = os.path.join(REPO, OLD_ID)
    if not os.path.isdir(old_folder):
        parser.error(f"There's no {OLD_ID}/ folder here: the template was already renamed")
    if os.path.exists(os.path.join(REPO, args.id)):
        parser.error(f"{args.id}/ already exists")

    pairs = replacements(args.id, args.name)
    changed = [os.path.relpath(path, REPO) for path in text_files(REPO) if rewrite(path, pairs, args.dry_run)]
    for path in changed:
        print(f"{'would update' if args.dry_run else 'updated'}  {path}")

    old_lib = os.path.join(old_folder, f"{OLD_ID}_lib")
    new_lib = os.path.join(old_folder, f"{args.id}_lib")
    new_folder = os.path.join(REPO, args.id)
    print(f"{'would rename' if args.dry_run else 'renamed'}  {OLD_ID}/{OLD_ID}_lib -> {args.id}/{args.id}_lib")
    if not args.dry_run:
        os.rename(old_lib, new_lib)
        os.rename(old_folder, new_folder)
        update_manifest(os.path.join(new_folder, "plugin.json"), args, False)
        reset_changelog(os.path.join(REPO, "CHANGELOG.md"), args.name, False)
        print(f"\nDone. {args.name} is in {args.id}/. Next steps: docs/GETTING_STARTED.md, step 3.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
