#!/usr/bin/env python3
"""Keep the local domain library: one folder, one player, every compiled domain.

  python3 library.py init                  # create the folder, install the player and starter domains
  python3 library.py add course.json       # validate a domain and add it (or replace it)
  python3 library.py sync                  # rescan domains/ (subfolders too) after files were added, moved or removed
  python3 library.py categories            # list the categories already in use
  python3 library.py path                  # print the folder

The folder is ~/explainer unless EXPLAINER_HOME or --home says otherwise. Open its
player.html: it lists every domain and switches between them. Standard library only.
"""
import argparse, importlib.util, json, os, shutil, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
spec = importlib.util.spec_from_file_location("explainer_build", HERE / "build.py")
build = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build)
SCHEMA = json.loads((ROOT / "assets/course.schema.json").read_text(encoding="utf-8"))


def js(value):
    """JSON that is also safe as a JavaScript expression."""
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")


def load(path):
    """Return (course, errors). Never raises on bad input."""
    try:
        course = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        return None, [f"not readable JSON: {e}"]
    if not isinstance(course, dict):
        return None, ["the top level must be an object"]
    errs, _ = build.validate(course, SCHEMA)
    return course, errs


def sync(home):
    """Regenerate the loadable copies and the list from domains/*.json. Invalid files are skipped."""
    folder = home / "domains"
    folder.mkdir(parents=True, exist_ok=True)
    (home / "player.html").write_text(build.player_template(ROOT / "assets/template.html", SCHEMA), encoding="utf-8")
    index, skipped, keep, seen = [], [], {folder / "index.js"}, {}
    for path in sorted(folder.rglob("*.json")):
        course, errs = load(path)
        name, rel = path.stem, path.relative_to(folder)
        if not errs and course["meta"]["id"] != name:
            errs = [f"meta.id is '{course['meta']['id']}' but the file is named '{name}.json' — rename one of them"]
        if not errs and name in seen:
            errs = [f"the id '{name}' is already used by {seen[name]}"]
        if errs:
            skipped.append((str(rel), errs))
            continue
        seen[name] = str(rel)
        meta = course["meta"]
        lessons = [l for m in course["modules"] for l in m["lessons"]]
        path.with_suffix(".js").write_text(f"Explainer.registerDomain({js(name)},{js(course)});\n", encoding="utf-8")
        keep.add(path.with_suffix(".js"))
        # A domain's category comes from its own meta, else from the subfolders it was filed under.
        index.append({"id": name, "title": meta["title"], "description": meta.get("description", ""),
                      "icon": meta.get("icon", ""), "lang": meta["lang"],
                      "category": meta.get("category") or list(rel.parts[:-1])[:3],
                      "lessons": len(lessons), "steps": sum(len(l["steps"]) for l in lessons),
                      "file": "domains/" + rel.with_suffix(".js").as_posix()})
    for stale in folder.rglob("*.js"):
        if stale not in keep:
            stale.unlink()
    index.sort(key=lambda d: (d["category"], d["title"]))
    (folder / "index.js").write_text(f"Explainer.registerIndex({js(index)});\n", encoding="utf-8")
    return index, skipped


def report(home, index, skipped):
    for name, errs in skipped:
        print(f"skipped {name}: {len(errs)} problem(s)")
        for e in errs[:8]:
            print("  -", e)
    print(f"{len(index)} domain(s) in {home}")
    print(f"open {home / 'player.html'}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["init", "add", "sync", "path", "categories"])
    ap.add_argument("course", nargs="?", help="course JSON for 'add'")
    ap.add_argument("--home", default=os.environ.get("EXPLAINER_HOME") or str(Path.home() / "explainer"))
    ap.add_argument("--empty", action="store_true", help="init without the starter domains")
    a = ap.parse_args()
    home = Path(a.home).expanduser().resolve()
    if a.command == "path":
        print(home)
        return
    if a.command == "categories":
        index, _ = sync(home)
        for c in sorted({" > ".join(d["category"]) for d in index if d["category"]}):
            print(c)
        return
    folder = home / "domains"
    folder.mkdir(parents=True, exist_ok=True)
    if a.command == "init" and not a.empty:
        for starter in sorted((ROOT / "domains").glob("*.json")):
            if not (folder / starter.name).exists():  # never overwrite the user's own version
                shutil.copyfile(starter, folder / starter.name)
    if a.command == "add":
        if not a.course:
            ap.error("add needs a course JSON")
        course, errs = load(Path(a.course))
        if errs:
            print(f"{len(errs)} error(s), nothing was added:")
            for e in errs:
                print("  -", e)
            sys.exit(1)
        name = course["meta"]["id"] + ".json"
        target = next(iter(folder.rglob(name)), folder / name)  # replace it where the user filed it
        target.write_text(json.dumps(course, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"added {course['meta']['id']}")
    index, skipped = sync(home)
    report(home, index, skipped)


if __name__ == "__main__":
    main()
