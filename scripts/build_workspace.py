#!/usr/bin/env python3
"""Build every project into one local library: one shared player, one JSON per domain, a generated index."""
import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
COMPILER = ROOT / "packages/compiler"


def run(script, *args):
    subprocess.run([sys.executable, str(COMPILER / script), *args], check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, help="output directory (a library folder)")
    parser.add_argument("--workspace", default=str(ROOT / "workspace.json"))
    parser.add_argument("--offline", action="store_true", help="also emit embedded standalone HTML for every project")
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
        run("build.py", str(source), "--check")
        if json.loads(source.read_text(encoding="utf-8"))["meta"]["id"] != name:
            parser.error(f"project {name}: meta.id must equal the project id so progress stays isolated")
        projects.append((name, source))
    # Validate the entire workspace before writing any output.
    out = Path(args.out).resolve()
    shutil.rmtree(out / "domains", ignore_errors=True)
    (out / "domains").mkdir(parents=True)
    for name, source in projects:
        shutil.copyfile(source, out / "domains" / f"{name}.json")
        if args.offline:
            (out / "offline").mkdir(exist_ok=True)
            run("build.py", str(source), "-o", str(out / "offline" / f"{name}.html"))
    run("library.py", "sync", "--home", str(out))
    print(f"built {len(projects)} projects with one player: {out}")


if __name__ == "__main__":
    main()
