import json, subprocess, sys
from pathlib import Path
SK = Path(__file__).resolve().parents[2] / 'skills/interactive-explainer'
def _c(d): return {k: v for k, v in d.items() if v is not None}
def step(short, title, *body, tag=None, teaches=None, visual=None, cite=None, **scene):
    return _c(dict(short=short, title=title, tag=tag, body=list(body), teaches=teaches, visual=visual, cite=cite, **scene))
def cards(*items):
    return {"type": "cards", "items": [_c(dict(icon=i[0] or None, title=i[1], text=i[2] if len(i) > 2 else None, tone=i[3] if len(i) > 3 else None)) for i in items]}
def bars(items, unit=None):
    return _c({"type": "bars", "unit": unit, "items": [_c(dict(label=i[0], value=i[1], display=i[2] if len(i) > 2 else None, tone=i[3] if len(i) > 3 else None)) for i in items]})
def quiz(q, opts, answer, explain): return {"type": "quiz", "question": q, "options": opts, "answer": answer, "explain": explain}
def table(headers, rows, caption=None, highlight=None, total=None):
    return _c({"type": "table", "caption": caption, "headers": headers, "rows": [[str(c) for c in r] for r in rows], "highlight": highlight, "total": total})
def formula(f, vars=None, example=None, result=None):
    return _c({"type": "formula", "formula": f, "vars": [{"sym": a, "text": b} for a, b in vars] if vars else None, "example": example, "result": result})
def inp(id, label, lo, hi, value, step=1, unit=None): return _c(dict(id=id, label=label, min=lo, max=hi, value=value, step=step, unit=unit))
def out(label, expr, unit=None, digits=2, id=None, tone=None): return _c(dict(id=id, label=label, expr=expr, unit=unit, digits=digits, tone=tone))
def calc(inputs, outputs, curve=None, title=None):
    return _c({"type": "calc", "title": title, "inputs": inputs, "outputs": outputs, "curve": _c(dict(x=curve[0], expr=curve[1], yLabel=curve[2] if len(curve) > 2 else None)) if curve else None})
def timeline(events, current=None):
    return _c({"type": "timeline", "current": current, "events": [_c(dict(date=e[0], title=e[1], text=e[2] if len(e) > 2 else None, tone=e[3] if len(e) > 3 else None)) for e in events]})
def flow(nodes, links, active=None):
    return _c({"type": "flow", "active": active, "nodes": [_c(dict(id=n[0], text=n[1], tone=n[2] if len(n) > 2 else None)) for n in nodes],
               "links": [_c(dict(**{"from": l[0], "to": l[1]}, label=l[2] if len(l) > 2 else None)) for l in links]})
def line(label, points, color=None, dashed=None, style=None): return _c(dict(label=label, color=color, dashed=dashed, style=style, points=[[round(a, 4), round(b, 4)] for a, b in points]))
def axis(lo, hi, ticks=None, unit=None): return _c(dict(min=lo, max=hi, ticks=ticks, unit=unit))
def chart(lines, x=None, y=None, xLabel=None, yLabel=None, points=None, band=None):
    return _c({"type": "chart", "xAxis": x, "yAxis": y, "xLabel": xLabel, "yLabel": yLabel, "lines": lines,
               "points": [dict(x=p[0], y=p[1], label=p[2]) for p in points] if points else None, "band": band})
def quote(text, by=None): return _c({"type": "quote", "text": text, "by": by})
def code(text, highlight=None): return _c({"type": "code", "code": text, "highlight": highlight})
def scene(nodes, edges=(), legend=()):
    return _c({"nodes": [_c(dict(id=n[0], kind=n[1], label=n[2], x=n[3], y=n[4], color=n[5] if len(n) > 5 else None, icon=n[6] if len(n) > 6 else None)) for n in nodes],
               "edges": [_c(dict(**{"from": e[0], "to": e[1]}, label=e[2] if len(e) > 2 else None, via=e[3] if len(e) > 3 else None)) for e in edges] or None,
               "legend": [_c(dict(token=l[0], label=l[1], color=l[2] if len(l) > 2 else None)) for l in legend] or None})
def fl(*path, token="dot", color=None, count=None): return _c(dict(path=list(path), token=token, color=color, count=count))
def lesson(id, title, summary, steps, scene=None, minutes=None, level=None):
    return _c(dict(id=id, title=title, summary=summary, minutes=minutes, level=level, scene=scene, steps=steps))
def module(id, title, lessons, color=None): return _c(dict(id=id, title=title, color=color, lessons=lessons))
def put(comp, vid, modules, meta=None, glossary=None, sources=None, front=False):
    """Write or extend one volume of a compendium: modules are replaced by id, new ones are appended (or put first)."""
    p = SK / 'domains' / comp / (vid + '.json')
    course = json.loads(p.read_text(encoding='utf-8')) if p.exists() else {"version": 1, "meta": dict(meta, id=vid), "modules": []}
    if meta: course["meta"] = dict(meta, id=vid)
    new = {m["id"]: m for m in modules}
    kept = [new.pop(m["id"], m) for m in course["modules"]]
    course["modules"] = (list(new.values()) + kept) if front else (kept + list(new.values()))
    if glossary is not None: course["glossary"] = glossary
    if sources is not None: course["sources"] = sources
    course = {k: course[k] for k in ("version", "meta", "glossary", "sources", "modules") if course.get(k)}
    p.write_text(json.dumps(course, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    r = subprocess.run([sys.executable, str(SK / 'scripts/build.py'), str(p), '--check'], capture_output=True, text=True)
    lines = [l for l in r.stdout.splitlines() if not (l.startswith('warning') and 'teaches' in l)]
    print('\n'.join(lines[:40])); print(r.stderr[:500])
    return r.returncode
# short forms used by the volume scripts
def Q(q, opts, answer, explain, title="检查一下"): return step("小测", title, "选出正确的说法。", tag="小测", visual=quiz(q, opts, answer, explain))
def S(short, title, body, visual, tag=None, teaches=None, see=None, cite=None): return step(short, title, body, tag=tag, teaches=teaches, visual=visual, see=see, cite=cite)
def Ls(id, title, summary, *steps, minutes=6, level=None): return lesson(id, title, summary, list(steps), minutes=minutes, level=level)
