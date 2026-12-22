#!/usr/bin/env python3
"""Validate a course JSON and compile it into one self-contained HTML file.

  python3 build.py course.json -o out.html     # validate + build
  python3 build.py course.json --check         # validate only

Standard library only. Exits 1 and lists every problem when the course is invalid.
"""
import argparse, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HEIGHT = {"server": 72, "building": 104, "box": 36, "tile": 8, "wall": 56, "device": 52, "database": 46, "person": 50, "cloud": 68, "doc": 46}
SLOT = '<script id="course-data" type="application/json">__COURSE_JSON__</script>'


def player_template(template, schema):
    """Bundle trusted player modules; the distributed HTML needs no module fetches."""
    tpl = Path(template).read_text(encoding="utf-8")
    if "__PLAYER_BUNDLE__" not in tpl:
        return tpl  # A previously bundled version-1 template remains usable.
    order = ["kernel", "validation", "scene", "visual-cards", "visual-bars",
             "visual-code", "visual-chart", "visual-quote", "visual-quiz",
             "ui", "loader", "bootstrap"]
    bundle = "\n".join((ROOT / "player" / f"{name}.js").read_text(encoding="utf-8")
                       for name in order)
    contract = json.dumps(schema, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    bundle = bundle.replace("__COURSE_SCHEMA__", contract)
    return tpl.replace("__PLAYER_BUNDLE__", bundle)


def check_schema(v, s, root, path, errs):
    """Minimal JSON Schema validator for the keywords course.schema.json uses."""
    if "$ref" in s:
        t = root
        for part in s["$ref"].lstrip("#/").split("/"):
            t = t[part]
        return check_schema(v, t, root, path, errs)
    if "oneOf" in s:
        kind = v.get("type") if isinstance(v, dict) else None
        opts = {b["properties"]["type"]["const"]: b for b in s["oneOf"]}
        if kind not in opts:
            errs.append(f"{path}.type: must be one of {sorted(opts)}")
            return
        return check_schema(v, opts[kind], root, path, errs)
    if "const" in s and v != s["const"]:
        errs.append(f"{path}: must be {s['const']!r}")
    if "enum" in s and v not in s["enum"]:
        errs.append(f"{path}: {v!r} is not one of {s['enum']}")
    t = s.get("type")
    ok = {"object": isinstance(v, dict), "array": isinstance(v, list), "string": isinstance(v, str),
          "boolean": isinstance(v, bool), "integer": isinstance(v, int) and not isinstance(v, bool),
          "number": isinstance(v, (int, float)) and not isinstance(v, bool)}.get(t, True)
    if not ok:
        errs.append(f"{path}: expected {t}, got {type(v).__name__}")
        return
    if isinstance(v, str):
        if len(v) < s.get("minLength", 0):
            errs.append(f"{path}: must not be empty")
        if len(v) > s.get("maxLength", 10**9):
            errs.append(f"{path}: {len(v)} characters, limit is {s['maxLength']} — shorten it")
        if "pattern" in s and not re.search(s["pattern"], v):
            errs.append(f"{path}: {v!r} does not match {s['pattern']}")
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        if "minimum" in s and v < s["minimum"]:
            errs.append(f"{path}: {v} is below {s['minimum']}")
        if "maximum" in s and v > s["maximum"]:
            errs.append(f"{path}: {v} is above {s['maximum']}")
    if isinstance(v, list):
        if len(v) < s.get("minItems", 0):
            errs.append(f"{path}: needs at least {s['minItems']} items, has {len(v)}")
        if len(v) > s.get("maxItems", 10**9):
            errs.append(f"{path}: at most {s['maxItems']} items, has {len(v)}")
        if "items" in s:
            for i, x in enumerate(v):
                check_schema(x, s["items"], root, f"{path}[{i}]", errs)
    if isinstance(v, dict):
        props = s.get("properties", {})
        for k in s.get("required", []):
            if k not in v:
                errs.append(f"{path}: missing required '{k}'")
        extra = s.get("additionalProperties", True)
        for k, x in v.items():
            if k in props:
                check_schema(x, props[k], root, f"{path}.{k}", errs)
            elif extra is False:
                errs.append(f"{path}: unknown property '{k}' (allowed: {sorted(props)})")
            elif isinstance(extra, dict):
                check_schema(x, extra, root, f"{path}.{k}", errs)


def route(a, b, via):
    if via == "straight" or a["x"] == b["x"] or a["y"] == b["y"]:
        return [(a["x"], a["y"]), (b["x"], b["y"])]
    mid = (a["x"], b["y"]) if via == "y" else (b["x"], a["y"])
    return [(a["x"], a["y"]), mid, (b["x"], b["y"])]


def check_meaning(course, errs, warns):
    """Rules the schema cannot express: references, layout collisions, visuals."""
    seen = set()
    for mi, m in enumerate(course["modules"]):
        for li, l in enumerate(m["lessons"]):
            lp = f"modules[{mi}].lessons[{li}]"
            if l["id"] in seen:
                errs.append(f"{lp}.id: '{l['id']}' is used by another lesson")
            seen.add(l["id"])
            sc = l.get("scene")
            nodes = {n["id"]: n for n in sc["nodes"]} if sc else {}
            if sc:
                if len(nodes) != len(sc["nodes"]):
                    errs.append(f"{lp}.scene.nodes: duplicate node ids")
                ns = sc["nodes"]
                for i, a in enumerate(ns):
                    for b in ns[i + 1:]:
                        if abs(a["x"] - b["x"]) + abs(a["y"] - b["y"]) < 2 or (abs(a["x"] - b["x"]) == 1 and abs(a["y"] - b["y"]) == 1):
                            errs.append(f"{lp}.scene: nodes '{a['id']}' and '{b['id']}' overlap — keep at least 2 grid cells between nodes")
                            continue
                        # isometric view: a node drawn lower on screen can hide the label of one behind it
                        (ax, ay), (bx, by) = [((n["x"] - n["y"]) * 32, (n["x"] + n["y"]) * 16) for n in (a, b)]
                        front, back = (a, b) if ay > by else (b, a)
                        if abs(ax - bx) < 56 and 0 < abs(ay - by) < HEIGHT[front["kind"]] + 30:
                            errs.append(f"{lp}.scene: node '{front['id']}' stands in front of '{back['id']}' and hides its label — move one of them a cell or two")
                for ei, e in enumerate(sc.get("edges", [])):
                    ep = f"{lp}.scene.edges[{ei}]"
                    bad = [k for k in ("from", "to") if e[k] not in nodes]
                    if bad or e["from"] == e["to"]:
                        errs.append(f"{ep}: from/to must be two different node ids of this scene")
                        continue
                    if e.get("via") == "straight":
                        continue
                    r = route(nodes[e["from"]], nodes[e["to"]], e.get("via"))
                    for (x1, y1), (x2, y2) in zip(r, r[1:]):
                        for n in ns:
                            if n["id"] in (e["from"], e["to"]):
                                continue
                            if min(x1, x2) <= n["x"] <= max(x1, x2) and min(y1, y2) <= n["y"] <= max(y1, y2):
                                other = "x" if e.get("via") == "y" else "y"
                                errs.append(f"{ep}: the line {e['from']}→{e['to']} runs through node '{n['id']}' — set \"via\": \"{other}\" or move a node")
            linked = {frozenset((e["from"], e["to"])) for e in (sc or {}).get("edges", [])}
            any_teach = False
            for si, st in enumerate(l["steps"]):
                sp = f"{lp}.steps[{si}]"
                any_teach = any_teach or bool(st.get("teaches"))
                v = st.get("visual")
                if not sc and not v:
                    errs.append(f"{sp}: the lesson has no scene, so this step needs a 'visual'")
                if v and v["type"] == "quiz" and v["answer"] >= len(v["options"]):
                    errs.append(f"{sp}.visual.answer: {v['answer']} is out of range (0–{len(v['options']) - 1})")
                if v and v["type"] == "chart" and "band" in v and v["band"]["from"] >= v["band"]["to"]:
                    errs.append(f"{sp}.visual.band: 'from' must be smaller than 'to'")
                if v and v["type"] == "code" and v["code"].count("\n") > 17:
                    warns.append(f"{sp}.visual.code: more than 18 lines will scroll")
                scene_keys = [k for k in ("show", "focus", "flows", "badges", "marks") if k in st]
                if scene_keys and (v or not sc):
                    warns.append(f"{sp}: {scene_keys} are ignored because the step shows a visual instead of the scene")
                    continue
                shown = set(st["show"]) if "show" in st else set(nodes)
                refs = [("show", st.get("show", [])), ("focus", st.get("focus", [])),
                        ("badges", list(st.get("badges", {}))), ("marks", list(st.get("marks", {})))]
                refs += [(f"flows[{i}].path", f["path"]) for i, f in enumerate(st.get("flows", []))]
                for key, ids in refs:
                    for nid in ids:
                        if nid not in nodes:
                            errs.append(f"{sp}.{key}: '{nid}' is not a node of this scene")
                        elif key != "show" and nid not in shown:
                            errs.append(f"{sp}.{key}: node '{nid}' is hidden in this step — add it to 'show'")
                for i, f in enumerate(st.get("flows", [])):
                    for a, b in zip(f["path"], f["path"][1:]):
                        if a in nodes and b in nodes and frozenset((a, b)) not in linked:
                            warns.append(f"{sp}.flows[{i}]: no edge between '{a}' and '{b}'; the token will fly in a straight line")
            if not any_teach:
                warns.append(f"{lp}: no step has 'teaches', so the takeaways box stays hidden")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("course", nargs="?")
    ap.add_argument("-o", "--out")
    ap.add_argument("--check", action="store_true", help="validate only")
    ap.add_argument("--player", action="store_true", help="build a reusable HTML that loads JSON dynamically")
    ap.add_argument("--template", default=str(ROOT / "assets/template.html"))
    ap.add_argument("--schema", default=str(ROOT / "assets/course.schema.json"))
    a = ap.parse_args()
    schema = json.loads(Path(a.schema).read_text(encoding="utf-8"))
    if a.player:
        if not a.out or a.course or a.check:
            ap.error("--player requires -o and no course or --check")
        Path(a.out).write_text(player_template(a.template, schema), encoding="utf-8")
        print(f"wrote reusable player {a.out}")
        return
    if not a.course:
        ap.error("provide a course, or use --player -o player.html")
    try:
        course = json.loads(Path(a.course).read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        sys.exit(f"INVALID JSON: {e}")
    errs, warns = [], []
    check_schema(course, schema, schema, "course", errs)
    if not errs:
        check_meaning(course, errs, warns)
    for w in warns:
        print("warning:", w)
    if errs:
        print(f"{len(errs)} error(s):")
        for e in errs:
            print("  -", e)
        sys.exit(1)
    lessons = sum(len(m["lessons"]) for m in course["modules"])
    steps = sum(len(l["steps"]) for m in course["modules"] for l in m["lessons"])
    print(f"valid: {len(course['modules'])} modules, {lessons} lessons, {steps} steps")
    if a.check:
        return
    if not a.out:
        sys.exit("pass -o out.html (or --check)")
    tpl = player_template(a.template, schema)
    if SLOT not in tpl:
        sys.exit("template has no course-data slot")
    data = json.dumps(course, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    html = tpl.replace(SLOT, SLOT.replace("__COURSE_JSON__", data))
    desc = course["meta"].get("description", "")
    esc = lambda s: s.replace("&", "&amp;").replace("<", "&lt;").replace('"', "&quot;")
    html = html.replace("<title>Explainer</title>", f'<title>{esc(course["meta"]["title"])}</title>\n<meta name="description" content="{esc(desc)}">', 1)
    Path(a.out).write_text(html, encoding="utf-8")
    print(f"wrote {a.out} ({len(html) // 1024} KB)")


if __name__ == "__main__":
    main()
