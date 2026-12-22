"""Regression checks for the installable protocol/player/translator boundary."""
import copy
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/interactive-explainer"
spec = importlib.util.spec_from_file_location("explainer_build", SKILL / "scripts/build.py")
build = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build)
DOMAINS = sorted((SKILL / "domains").glob("*.json"))


def step_with(visual):
    return {"short": "S", "title": "T", "body": ["B"], "visual": visual}


class FoundationTests(unittest.TestCase):
    def setUp(self):
        self.schema = json.loads((SKILL / "assets/course.schema.json").read_text())
        self.course = json.loads((SKILL / "domains/url-to-page.json").read_text())

    def errors(self, course):
        return build.validate(course, self.schema)[0]

    def with_visual(self, visual):
        course = copy.deepcopy(self.course)
        course["modules"][0]["lessons"][0]["steps"][-1] = step_with(visual)
        return course

    def library(self, home, *args):
        return subprocess.run([sys.executable, str(SKILL / "scripts/library.py"), *args, "--home", str(home)],
                              capture_output=True, text=True)

    # ---- protocol
    def test_every_starter_domain_is_valid_and_categorised(self):
        self.assertGreaterEqual(len(DOMAINS), 13)
        for path in DOMAINS:
            with self.subTest(domain=path.stem):
                course = json.loads(path.read_text())
                self.assertEqual(self.errors(course), [])
                self.assertEqual(course["meta"]["id"], path.stem)
                self.assertTrue(course["meta"].get("category"))

    def test_finance_is_the_deep_flagship(self):
        course = json.loads((SKILL / "domains/finance.json").read_text())
        lessons = [l for m in course["modules"] for l in m["lessons"]]
        self.assertEqual(len(course["modules"]), 7)
        self.assertGreaterEqual(len(lessons), 28)
        self.assertGreaterEqual(sum(len(l["steps"]) for l in lessons), 220)
        for lesson in lessons:
            self.assertEqual(lesson["steps"][-1]["visual"]["type"], "quiz", lesson["id"])

    def test_unknown_subject_specific_fields_are_rejected(self):
        self.course["economicsOnly"] = True
        self.assertTrue(any("unknown property" in e for e in self.errors(self.course)))

    def test_unknown_nodes_are_rejected(self):
        self.course["modules"][0]["lessons"][0]["steps"][0]["show"] = ["not-a-node"]
        self.assertTrue(any("not a node" in e for e in self.errors(self.course)))

    def test_scene_free_steps_need_visuals(self):
        self.course["modules"][0]["lessons"][0].pop("scene", None)
        self.assertTrue(any("needs a 'visual'" in e for e in self.errors(self.course)))

    def test_quiz_answers_must_name_an_option(self):
        bad = self.with_visual({"type": "quiz", "question": "Choose?", "options": ["A", "B"], "answer": 2})
        self.assertTrue(any("out of range" in e for e in self.errors(bad)))

    def invalid_visuals(self):
        calc = {"type": "calc", "inputs": [{"id": "x", "label": "x", "min": 0, "max": 10, "value": 5}],
                "outputs": [{"label": "y", "expr": "x*2"}]}
        return {
            "expression uses an undeclared name": dict(calc, outputs=[{"label": "y", "expr": "x*z"}]),
            "expression calls an unknown function": dict(calc, outputs=[{"label": "y", "expr": "alert(x)"}]),
            "expression is not arithmetic": dict(calc, outputs=[{"label": "y", "expr": "x; x"}]),
            "expression divides by zero at defaults": dict(calc, outputs=[{"label": "y", "expr": "1/(x-5)"}]),
            "input value outside its range": dict(calc, inputs=[{"id": "x", "label": "x", "min": 0, "max": 10, "value": 11}]),
            "curve names a missing input": dict(calc, curve={"x": "q", "expr": "x"}),
            "table row width": {"type": "table", "headers": ["a", "b"], "rows": [["1", "2", "3"]]},
            "table highlight range": {"type": "table", "headers": ["a", "b"], "rows": [["1", "2"]], "highlight": [1]},
            "timeline order": {"type": "timeline", "events": [{"date": "b", "title": "B", "t": 2}, {"date": "a", "title": "A", "t": 1}]},
            "flow cycle": {"type": "flow", "nodes": [{"id": "a", "text": "A"}, {"id": "b", "text": "B"}],
                           "links": [{"from": "a", "to": "b"}, {"from": "b", "to": "a"}]},
            "flow dangling node": {"type": "flow", "nodes": [{"id": "a", "text": "A"}, {"id": "b", "text": "B"}, {"id": "c", "text": "C"}],
                                   "links": [{"from": "a", "to": "b"}]},
            "chart point outside axis": {"type": "chart", "yAxis": {"min": 0, "max": 10}, "lines": [{"label": "l", "points": [[0, 0], [5, 11]]}]},
        }

    def test_new_visual_rules_reject_bad_input(self):
        for name, visual in self.invalid_visuals().items():
            with self.subTest(rule=name):
                self.assertTrue(self.errors(self.with_visual(visual)), name)

    def test_citations_and_glossary_must_resolve(self):
        course = copy.deepcopy(self.course)
        course["modules"][0]["lessons"][0]["steps"][0]["cite"] = ["missing"]
        self.assertTrue(any("not in the course sources" in e for e in self.errors(course)))
        course = copy.deepcopy(self.course)
        course["glossary"] = [{"term": "DNS", "def": "a"}, {"term": "DNS", "def": "b"}]
        self.assertTrue(any("duplicate terms" in e for e in self.errors(course)))

    def test_expression_values(self):
        cases = {"2+3*4": 14, "-2^2": -4, "2^3^2": 512, "(1+2)*3": 9, "max(1,x)": 5, "100*(1+r/100)^n": 121,
                 "round(2.5)": 3, "sqrt(16)+abs(-1)": 5, "10/4": 2.5}
        for src, want in cases.items():
            with self.subTest(expr=src):
                self.assertAlmostEqual(build.parse_expr(src, ["x", "r", "n"])({"x": 5, "r": 10, "n": 2}), want)

    # ---- runtime modules
    @unittest.skipUnless(shutil.which("node"), "Node is needed only for runtime module checks")
    def test_player_validator_and_expressions_match_the_compiler(self):
        invalid = [self.with_visual(v) for v in self.invalid_visuals().values()]
        bad = copy.deepcopy(self.course); bad["extraField"] = 1; invalid.append(bad)
        bad = copy.deepcopy(self.course); bad["modules"][0]["lessons"][0]["steps"][0]["show"] = ["absent"]; invalid.append(bad)
        bad = copy.deepcopy(self.course); bad["modules"][0]["lessons"][0]["steps"][0]["cite"] = ["absent"]; invalid.append(bad)
        valid = [json.loads(p.read_text()) for p in DOMAINS]
        exprs = {"2+3*4": 14, "-2^2": -4, "2^3^2": 512, "max(1,x)": 5, "100*(1+r/100)^n": 121, "round(2.5)": 3}
        program = "\n".join((SKILL / "player" / f"{n}.js").read_text() for n in ("kernel", "expr", "validation")).replace(
            "__COURSE_SCHEMA__", json.dumps(self.schema)) + """
const assert = require('node:assert/strict');
const validate = Explainer.create('validation'), parse = Explainer.create('expr');
""" + f"const valid={json.dumps(valid)},invalid={json.dumps(invalid)},exprs={json.dumps(exprs)};\n" + """
valid.forEach(data => assert.equal(validate(data), data));
invalid.forEach((data, i) => assert.throws(() => validate(data), undefined, 'invalid case ' + i));
Object.entries(exprs).forEach(([src, want]) => assert.ok(Math.abs(parse(src, ['x','r','n'])({x:5,r:10,n:2}) - want) < 1e-9, src));
['constructor', 'x.y', 'window', 'alert(1)', 'x=1', '1 2'].forEach(src => assert.throws(() => parse(src, ['x']), undefined, src));
assert.throws(() => Explainer.define('validation', () => null), /Duplicate/);
assert.throws(() => Explainer.create('unknown'), /Unsupported/);
let mounted=0,disposed=0;
Explainer.define('ui', () => { mounted++; return () => disposed++; });
Explainer.mount(valid[0]);
assert.throws(() => Explainer.mount(invalid[0]));
assert.equal(mounted,1);assert.equal(disposed,0);
Explainer.mount(valid[1]);
assert.equal(mounted,2);assert.equal(disposed,1);
Explainer.destroy();assert.equal(disposed,2);assert.equal(Explainer.mounted(),false);
"""
        result = subprocess.run(["node"], input=program, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    # ---- install, library, workspace
    def test_fresh_install_builds_a_library_without_touching_the_player_sources(self):
        with tempfile.TemporaryDirectory() as tmp:
            installed = Path(tmp) / "installed/interactive-explainer"
            shutil.copytree(SKILL, installed)
            before = (installed / "assets/template.html").read_bytes()
            home = Path(tmp) / "home"
            result = subprocess.run([sys.executable, str(installed / "scripts/library.py"), "init"],
                                    capture_output=True, text=True, env=dict(os.environ, EXPLAINER_HOME=str(home)))
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual((installed / "assets/template.html").read_bytes(), before)
            index = (home / "domains/index.js").read_text()
            for path in DOMAINS:
                self.assertIn(f'"id":"{path.stem}"', index)
                self.assertTrue((home / "domains" / f"{path.stem}.js").is_file())
            player = (home / "player.html").read_text()
            self.assertIn("Explainer.define('library'", player)
            self.assertNotIn("__PLAYER_BUNDLE__", player)
            self.assertLess(len(player.encode()), 150_000)

    def test_library_add_sync_categories_and_invalid_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            self.assertEqual(self.library(home, "init", "--empty").returncode, 0)
            self.assertIn("registerIndex([])", (home / "domains/index.js").read_text())
            course = copy.deepcopy(self.course)
            course["meta"]["id"] = "mine"; course["meta"].pop("category", None)
            source = home / "mine-source.json"; source.write_text(json.dumps(course))
            self.assertEqual(self.library(home, "add", str(source)).returncode, 0)
            # invalid input is refused by add, and skipped (not shown broken) by sync
            bad = copy.deepcopy(course); bad["meta"]["id"] = "broken"; bad["oops"] = 1
            source.write_text(json.dumps(bad))
            refused = self.library(home, "add", str(source))
            self.assertEqual(refused.returncode, 1)
            self.assertFalse((home / "domains/broken.json").exists())
            (home / "domains/broken.json").write_text(json.dumps(bad))
            (home / "domains/notjson.json").write_text("{")
            # a domain filed in subfolders takes its category from them
            nested = copy.deepcopy(course); nested["meta"]["id"] = "nested"
            (home / "domains/科学/物理").mkdir(parents=True)
            (home / "domains/科学/物理/nested.json").write_text(json.dumps(nested, ensure_ascii=False))
            synced = self.library(home, "sync")
            self.assertIn("skipped broken.json", synced.stdout)
            self.assertIn("skipped notjson.json", synced.stdout)
            index = json.loads((home / "domains/index.js").read_text()[len("Explainer.registerIndex("):-3])
            self.assertEqual({d["id"] for d in index}, {"mine", "nested"})
            by = {d["id"]: d for d in index}
            self.assertEqual(by["nested"]["category"], ["科学", "物理"])
            self.assertEqual(by["nested"]["file"], "domains/科学/物理/nested.js")
            self.assertFalse((home / "domains/broken.js").exists())
            self.assertIn("科学 > 物理", self.library(home, "categories").stdout)
            # removing the JSON removes the generated copy on the next sync
            (home / "domains/mine.json").unlink()
            self.library(home, "sync")
            self.assertFalse((home / "domains/mine.js").exists())

    def test_workspace_emits_one_player_for_all_projects(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = subprocess.run([sys.executable, str(ROOT / "scripts/build_workspace.py"), "--out", tmp],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(len(list(Path(tmp).rglob("*.html"))), 1)
            self.assertEqual({p.stem for p in (Path(tmp) / "domains").glob("*.json")}, {p.stem for p in DOMAINS})
            for path in DOMAINS:  # the committed public/library folder is exactly this build
                self.assertEqual((Path(tmp) / "domains" / path.name).read_bytes(), (ROOT / "public/library/domains" / path.name).read_bytes())
            self.assertEqual((Path(tmp) / "player.html").read_bytes(), (ROOT / "public/library/player.html").read_bytes())

    def test_script_closing_text_cannot_escape_embedded_json(self):
        course = copy.deepcopy(self.course)
        course["modules"][0]["lessons"][0]["steps"][0]["body"] = ["</script><script>alert(1)</script>"]
        with tempfile.TemporaryDirectory() as tmp:
            source, output = Path(tmp) / "input.json", Path(tmp) / "output.html"
            source.write_text(json.dumps(course))
            result = subprocess.run([sys.executable, str(SKILL / "scripts/build.py"),
                                     str(source), "-o", str(output)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertNotIn("</script><script>alert(1)</script>", output.read_text())
            self.assertIn(r"\u003c/script>", output.read_text())


if __name__ == "__main__":
    unittest.main()
