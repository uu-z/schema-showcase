#!/usr/bin/env python3
"""Keep the local library: one folder, one player, every compiled domain as a compendium.

  python3 library.py init                               # create the folder, install the player and the starter compendiums
  python3 library.py add course.json                    # validate a volume and add it (or replace it where it already is)
  python3 library.py add course.json --compendium ID    # file it as a volume of that compendium (created with --title if new)
  python3 library.py sync                               # rescan domains/ after files were added, moved or removed
  python3 library.py list                               # compendiums and their volumes
  python3 library.py path                               # print the folder

A folder under domains/ that holds a compendium.json is one compendium; the other JSON files in it
are its volumes. A JSON file outside such a folder is shown as a compendium of one volume.
The folder is ~/explainer unless EXPLAINER_HOME or --home says otherwise. Standard library only.
"""
import argparse, importlib.util, json, os, re, shutil, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
spec = importlib.util.spec_from_file_location("explainer_build", HERE / "build.py")
build = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build)
SCHEMA = json.loads((ROOT / "assets/course.schema.json").read_text(encoding="utf-8"))
MAP_SCHEMA = json.loads((ROOT / "assets/compendium.schema.json").read_text(encoding="utf-8"))
MAP = "compendium.json"


def js(value):
    """JSON that is also safe as a JavaScript expression."""
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")


def read(path):
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        return None, [f"not readable JSON: {e}"]
    if not isinstance(data, dict):
        return None, ["the top level must be an object"]
    return data, []


def load(path):
    """Return (course, errors). Never raises on bad input."""
    course, errs = read(path)
    if errs:
        return None, errs
    errs, _ = build.validate(course, SCHEMA)
    return course, errs


def load_map(path):
    data, errs = read(path)
    if errs:
        return None, errs
    build.check_schema(data, MAP_SCHEMA, MAP_SCHEMA, "compendium", errs)
    if errs:
        return None, errs
    ids = [v["id"] for v in data["volumes"]]
    if len(set(ids)) != len(ids):
        errs.append("volumes: a volume is listed twice")
    terms = [g["term"] for g in data.get("glossary", [])]
    if len(set(terms)) != len(terms):
        errs.append("glossary: duplicate terms")
    sources = [x["id"] for x in data.get("sources", [])]
    if len(set(sources)) != len(sources):
        errs.append("sources: duplicate ids")
    return data, errs


def cycle(requires):
    """Return a volume id that sits on a 'requires' loop, or None."""
    state = {}

    def visit(v):
        if state.get(v) == 1:
            return v
        if state.get(v) == 2:
            return None
        state[v] = 1
        for w in requires.get(v, []):
            hit = visit(w)
            if hit:
                return hit
        state[v] = 2
        return None

    for v in requires:
        hit = visit(v)
        if hit:
            return hit
    return None


def lessons_of(course):
    return [l for m in course["modules"] for l in m["lessons"]]


def entry(course, rel, extra=None):
    """What the library page needs to know about a volume before it is loaded."""
    meta, ls = course["meta"], lessons_of(course)
    e = {"id": meta["id"], "title": meta["title"], "description": meta.get("description", ""), "icon": meta.get("icon", ""),
         "lessons": len(ls), "steps": sum(len(l["steps"]) for l in ls),
         "file": "domains/" + rel.with_suffix(".js").as_posix(),
         "chapters": [{"title": m["title"], "lessons": [[l["id"], l["title"]] for l in m["lessons"]]} for m in course["modules"]]}
    e.update(extra or {})
    return e


def sync(home):
    """Regenerate the loadable copies and the list from domains/. Invalid files are reported and skipped."""
    folder = home / "domains"
    folder.mkdir(parents=True, exist_ok=True)
    (home / "player.html").write_text(build.player_template(ROOT / "assets/template.html", SCHEMA), encoding="utf-8")
    index, skipped, keep, seen = [], [], {folder / "index.js"}, {}

    def take(path, shared=None):
        """Validate one volume; return its course or None."""
        course, errs = load(path)
        name, rel = path.stem, path.relative_to(folder)
        if not errs and course["meta"]["id"] != name:
            errs = [f"meta.id is '{course['meta']['id']}' but the file is named '{name}.json' — rename one of them"]
        if not errs and name in seen:
            errs = [f"the id '{name}' is already used by {seen[name]}"]
        if not errs and shared:
            for g in course.get("glossary", []):
                if g["term"] in shared["terms"]:
                    errs.append(f"glossary: '{g['term']}' is already defined in {shared['terms'][g['term']]} — define a term once per compendium")
            for x in course.get("sources", []):
                if x["id"] in shared["sources"]:
                    errs.append(f"sources: the id '{x['id']}' is already used by the compendium")
        if errs:
            skipped.append((str(rel), errs))
            return None
        seen[name] = str(rel)
        if shared:
            for g in course.get("glossary", []):
                shared["terms"][g["term"]] = rel.name
        return course

    def emit(path, course, shared=None):
        out = course
        if shared and (shared["glossary"] or shared["src"]):
            out = dict(course)  # the volume file stays as written; only the loadable copy carries the shared parts
            out["glossary"] = course.get("glossary", []) + shared["glossary"]
            out["sources"] = course.get("sources", []) + shared["src"]
            out = {k: v for k, v in out.items() if v != []}
        path.with_suffix(".js").write_text(f"Explainer.registerDomain({js(course['meta']['id'])},{js(out)});\n", encoding="utf-8")
        keep.add(path.with_suffix(".js"))

    maps = sorted(folder.rglob(MAP))
    inside = set()
    for mp in maps:
        d, rel = mp.parent, mp.relative_to(folder)
        files = sorted(p for p in d.glob("*.json") if p.name != MAP)
        inside.update(files)
        data, errs = load_map(mp)
        if not errs and data["meta"]["id"] in seen:
            errs = [f"the id '{data['meta']['id']}' is already used by {seen[data['meta']['id']]}"]
        if errs:
            skipped.append((str(rel), errs))
            for p in files:
                skipped.append((str(p.relative_to(folder)), ["its compendium.json is invalid"]))
            continue
        seen[data["meta"]["id"]] = str(rel)
        shared = {"terms": {g["term"]: MAP for g in data.get("glossary", [])}, "sources": {x["id"] for x in data.get("sources", [])},
                  "glossary": data.get("glossary", []), "src": data.get("sources", [])}
        listed = {v["id"]: v for v in data["volumes"]}
        order = [d / f"{v}.json" for v in listed] + [p for p in files if p.stem not in listed]
        vols = {}
        for p in order:
            if not p.exists():
                skipped.append((str(rel), [f"volumes: '{p.stem}' is listed but {p.name} is not in the folder"]))
                continue
            course = take(p, shared)
            if course:
                vols[p.stem] = (p, course)
        # Links between volumes: every target must exist, and reading order must not loop.
        requires = {v: [r for r in listed.get(v, {}).get("requires", [])] for v in vols}
        problems = {}
        for v, rs in requires.items():
            for r in rs:
                if r not in vols:
                    problems.setdefault(v, []).append(f"requires '{r}', which is not a valid volume of this compendium")
        loop = cycle({v: [r for r in rs if r in vols] for v, rs in requires.items()})
        if loop:
            problems.setdefault(loop, []).append("its 'requires' form a loop")
        for v, (p, course) in vols.items():
            for mi, m in enumerate(course["modules"]):
                for li, l in enumerate(m["lessons"]):
                    for si, st in enumerate(l["steps"]):
                        see = st.get("see")
                        if not see or see.get("volume", v) == v:
                            continue
                        where = f"modules[{mi}].lessons[{li}].steps[{si}].see"
                        if see["volume"] not in vols:
                            problems.setdefault(v, []).append(f"{where}: there is no volume '{see['volume']}' in this compendium")
                        elif see["lesson"] not in {x["id"] for x in lessons_of(vols[see["volume"]][1])}:
                            problems.setdefault(v, []).append(f"{where}: volume '{see['volume']}' has no lesson '{see['lesson']}'")
        for v, errs in problems.items():
            skipped.append((str(vols[v][0].relative_to(folder)), errs))
            seen.pop(v, None)
            del vols[v]
        if not vols:
            continue
        out = []
        for v, (p, course) in vols.items():
            emit(p, course, shared)
            extra = {k: [x for x in listed.get(v, {}).get(k, []) if k != "requires" or x in vols] for k in ("requires", "replaces")}
            out.append(entry(course, p.relative_to(folder), extra))
        meta = data["meta"]
        index.append({"id": meta["id"], "title": meta["title"], "description": meta.get("description", ""), "icon": meta.get("icon", ""),
                      "lang": meta["lang"], "category": meta.get("category") or list(rel.parts[:-2])[:3], "volumes": out})
    for path in sorted(folder.rglob("*.json")):
        if path.name == MAP or path in inside:
            continue
        course = take(path)
        if not course:
            continue
        for mi, m in enumerate(course["modules"]):
            for l in m["lessons"]:
                for st in l["steps"]:
                    if st.get("see", {}).get("volume", path.stem) != path.stem:
                        st.pop("see")  # a lone volume has nowhere else to link to; the JSON file is left as written
        emit(path, course)
        meta, rel = course["meta"], path.relative_to(folder)
        index.append({"id": meta["id"], "title": meta["title"], "description": meta.get("description", ""), "icon": meta.get("icon", ""),
                      "lang": meta["lang"], "category": meta.get("category") or list(rel.parts[:-1])[:3],
                      "volumes": [entry(course, rel, {"requires": [], "replaces": []})]})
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
    vols = sum(len(c["volumes"]) for c in index)
    print(f"{len(index)} compendium(s), {vols} volume(s) in {home}")
    print(f"open {home / 'player.html'}")


def find_map(folder, cid):
    for mp in folder.rglob(MAP):
        data, errs = read(mp)
        if not errs and isinstance(data.get("meta"), dict) and data["meta"].get("id") == cid:
            return mp, data
    return None, None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["init", "add", "sync", "path", "list", "categories"])
    ap.add_argument("course", nargs="?", help="course JSON for 'add'")
    ap.add_argument("--home", default=os.environ.get("EXPLAINER_HOME") or str(Path.home() / "explainer"))
    ap.add_argument("--empty", action="store_true", help="init without the starter compendiums")
    ap.add_argument("--compendium", help="for 'add': id of the compendium this volume belongs to")
    ap.add_argument("--title", help="for 'add --compendium': title of a compendium that does not exist yet")
    ap.add_argument("--strict", action="store_true", help="exit with an error when any file was skipped")
    a = ap.parse_args()
    home = Path(a.home).expanduser().resolve()
    if a.command == "path":
        print(home)
        return
    folder = home / "domains"
    if a.command in ("categories", "list"):
        index, _ = sync(home)
        if a.command == "categories":
            for c in sorted({" > ".join(d["category"]) for d in index if d["category"]}):
                print(c)
        else:
            for c in index:
                print(f"{c['id']}  {c['title']}  [{' > '.join(c['category'])}]")
                for v in c["volumes"]:
                    print(f"    {v['id']}  {v['title']}  ({v['lessons']} lessons)")
        return
    folder.mkdir(parents=True, exist_ok=True)
    if a.command == "init" and not a.empty:
        for starter in sorted((ROOT / "domains").rglob("*.json")):
            target = folder / starter.relative_to(ROOT / "domains")
            if not target.exists():  # never overwrite the user's own version
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(starter, target)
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
        target = next(iter(folder.rglob(name)), None)  # replace it where the user filed it
        if a.compendium:
            if not re.fullmatch(r"[a-z][a-z0-9-]*", a.compendium):
                ap.error("--compendium must be a lowercase id such as economics-finance")
            mp, data = find_map(folder, a.compendium)
            if not mp:
                if not a.title:
                    ap.error(f"there is no compendium '{a.compendium}' yet; pass --title to create it")
                mp = folder / a.compendium / MAP
                data = {"version": 1, "meta": {"id": a.compendium, "title": a.title, "lang": course["meta"]["lang"]}, "volumes": []}
                if course["meta"].get("category"):
                    data["meta"]["category"] = course["meta"]["category"][:1]
            if all(v.get("id") != course["meta"]["id"] for v in data["volumes"]):
                data["volumes"].append({"id": course["meta"]["id"]})
            mp.parent.mkdir(parents=True, exist_ok=True)
            mp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            if target and target.parent != mp.parent:
                target.unlink()
            target = mp.parent / name
        elif not target:
            # File it with the compendium of the same category, if exactly one fits.
            fits = []
            for mp in folder.rglob(MAP):
                data, e = read(mp)
                cat = (data or {}).get("meta", {}).get("category") if not e else None
                if cat and course["meta"].get("category", [])[:len(cat)] == cat:
                    fits.append(mp.parent)
            target = (fits[0] if len(fits) == 1 else folder) / name
        target.write_text(json.dumps(course, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"added {course['meta']['id']} to {target.parent.relative_to(home)}")
    index, skipped = sync(home)
    report(home, index, skipped)
    if a.strict and skipped:
        sys.exit(1)


if __name__ == "__main__":
    main()
