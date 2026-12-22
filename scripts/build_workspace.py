#!/usr/bin/env python3
"""Build every project into one local library: one shared player, one folder per compendium, a generated index."""
import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
COMPILER = ROOT / "packages/compiler"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, help="output directory (a library folder)")
    parser.add_argument("--workspace", default=str(ROOT / "workspace.json"))
    args = parser.parse_args()
    config_path = Path(args.workspace).resolve()
    workspace = json.loads(config_path.read_text(encoding="utf-8"))
    if workspace.get("version") != 1 or not isinstance(workspace.get("projects"), list):
        parser.error("workspace requires version 1 and a projects list")
    projects, ids = [], set()
    for entry in workspace["projects"]:
        project_path = (config_path.parent / entry).resolve()
        project = json.loads(project_path.read_text(encoding="utf-8"))
        name = project.get("id", "")
        if not re.fullmatch(r"[a-z][a-z0-9-]*", name) or name in ids:
            parser.error(f"invalid or duplicate project id: {name}")
        ids.add(name)
        source = (project_path.parent / project["source"]).resolve()
        if not (source / "compendium.json").is_file():
            parser.error(f"project {name}: {source} has no compendium.json")
        if json.loads((source / "compendium.json").read_text(encoding="utf-8")).get("meta", {}).get("id") != name:
            parser.error(f"project {name}: the compendium's meta.id must equal the project id")
        projects.append((name, source))
    out = Path(args.out).resolve()
    shutil.rmtree(out / "domains", ignore_errors=True)
    for name, source in projects:
        (out / "domains" / name).mkdir(parents=True)
        for path in sorted(source.glob("*.json")):
            shutil.copyfile(path, out / "domains" / name / path.name)
    # One invalid volume fails the whole build: nothing half-built is published.
    subprocess.run([sys.executable, str(COMPILER / "library.py"), "sync", "--strict", "--home", str(out)], check=True)
    print(f"built {len(projects)} compendiums with one player: {out}")


if __name__ == "__main__":
    main()
