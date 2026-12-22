#!/usr/bin/env python3
"""Build one shared HTML player and validated JSON projects, without dependencies."""
import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def run(*args):
    subprocess.run([sys.executable, str(ROOT / "packages/compiler/build.py"), *args], check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, help="output directory")
    parser.add_argument("--workspace", default=str(ROOT / "workspace.json"))
    parser.add_argument("--offline", action="store_true", help="also emit embedded standalone HTML for every project")
    args = parser.parse_args()
    config_path = Path(args.workspace).resolve()
    workspace = json.loads(config_path.read_text(encoding="utf-8"))
    if workspace.get("version") != 1 or not isinstance(workspace.get("projects"), list):
        parser.error("workspace requires version 1 and a projects list")
    projects, ids, artifact_ids = [], set(), set()
    for entry in workspace["projects"]:
        project_path = (config_path.parent / entry).resolve()
        project = json.loads(project_path.read_text(encoding="utf-8"))
        name = project.get("id", "")
        if not re.fullmatch(r"[a-z][a-z0-9-]*", name) or name in ids:
            parser.error(f"invalid or duplicate project id: {name}")
        ids.add(name)
        source = (project_path.parent / project["source"]).resolve()
        run(str(source), "--check")
        data = json.loads(source.read_text(encoding="utf-8"))
        if data["meta"]["id"] in artifact_ids:
            parser.error("projects must use different meta.id values to isolate progress")
        artifact_ids.add(data["meta"]["id"])
        projects.append((project, source, data))
    # Validate the entire workspace before writing any output.
    out = Path(args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    run("--player", "-o", str(out / "player.html"))
    index = {"version": 1, "player": "player.html", "projects": []}
    for project, source, data in projects:
        folder = out / project["id"]
        folder.mkdir(exist_ok=True)
        shutil.copyfile(source, folder / "course.json")
        if args.offline:
            run(str(source), "-o", str(folder / "offline.html"))
        index["projects"].append({"id": project["id"], "title": data["meta"]["title"],
                                  "course": project["id"] + "/course.json",
                                  "url": "player.html?course=" + project["id"] + "/course.json"})
    (out / "projects.json").write_text(json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"built {len(projects)} projects with one player: {out}")


if __name__ == "__main__":
    main()