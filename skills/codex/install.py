#!/usr/bin/env python3
"""Install the local skill collection and the adapted EGM plugin."""

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parent
SHARED_SKILLS = {"find-skills", "frontend-design"}


def matches(source, destination):
    files = (path for path in source.rglob("*") if path.is_file())
    for path in files:
        installed = destination / path.relative_to(source)
        if not installed.is_file() or path.read_bytes() != installed.read_bytes():
            return False
    return True


def plan(source, destination, replace):
    if destination.is_symlink() or destination.exists() and not destination.is_dir():
        raise ValueError(f"Destination is not a regular directory: {destination}")
    if not destination.exists():
        return "install"
    if matches(source, destination):
        return "keep"
    return "replace" if replace else "conflict"


def install(source, destination, action):
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".skillset-", dir=destination.parent) as staged:
        ready = Path(staged) / destination.name
        shutil.copytree(source, ready)
        backup = None
        if action == "replace":
            # Keep backups beside the skills root so they are not discovered as skills.
            backups = destination.parent.parent / "skillset-backups"
            backups.mkdir(exist_ok=True)
            directory = Path(tempfile.mkdtemp(prefix=f"{destination.name}-", dir=backups))
            backup = directory / destination.name
            destination.rename(backup)
        try:
            ready.rename(destination)
        except OSError:
            if backup is not None:
                backup.rename(destination)
            raise
        if backup is not None:
            print(f"Backup: {backup}")


def codex_json(*args):
    command = ["codex", "plugin", *args, "--json"]
    output = subprocess.check_output(command, text=True)
    return json.loads(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true", help="show planned actions")
    parser.add_argument("--replace", action="store_true", help="back up and replace differing directories")
    parser.add_argument("--skip-egm", action="store_true", help="install standalone skills only")
    parser.add_argument("--skills-dir", type=Path, help="install all standalone skills into this directory")
    args = parser.parse_args()
    codex_root = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex").expanduser().resolve()
    shared_root = Path.home() / ".agents" / "skills"
    changes = []
    for source in sorted((ROOT / "skills").iterdir()):
        if not (source / "SKILL.md").is_file():
            continue
        if args.skills_dir is not None:
            destination = args.skills_dir.expanduser().resolve() / source.name
        else:
            destination = (shared_root if source.name in SHARED_SKILLS else codex_root / "skills") / source.name
        changes.append((source, destination, plan(source, destination, args.replace)))

    egm_root = None
    if not args.skip_egm:
        if shutil.which("codex") is None:
            raise ValueError("Codex CLI is needed for EGM. Use --skip-egm for a standalone install.")
        source = ROOT / "plugins" / "egm"
        egm_root = codex_root / "local-plugins" / "egm-t3"
        marketplaces = codex_json("marketplace", "list")["marketplaces"]
        for marketplace in marketplaces:
            if marketplace["name"] == "egm" and Path(marketplace["root"]).resolve() != egm_root:
                raise ValueError(
                    f"The egm marketplace already points to {marketplace['root']}. "
                    "Use --skip-egm to keep it."
                )
        changes.append((source, egm_root, plan(source, egm_root, args.replace)))

    for _, destination, action in changes:
        print(f"{action:8} {destination}")
    if any(action == "conflict" for _, _, action in changes):
        raise ValueError("Existing files differ. Review the conflicts, then rerun with --replace to keep backups.")
    if args.dry_run:
        return

    for source, destination, action in changes:
        if action != "keep":
            install(source, destination, action)
    if egm_root is not None:
        codex_json("marketplace", "add", str(egm_root))
        result = codex_json("add", "egm@egm")
        print(f"EGM: {result['pluginId']} {result['version']}")
    print("Start a fresh session to load the collection.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print(error, file=sys.stderr)
        sys.exit(1)
