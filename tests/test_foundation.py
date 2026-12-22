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
MAPS = sorted((SKILL / "domains").glob("*/compendium.json"))
DOMAINS = sorted(p for p in (SKILL / "domains").rglob("*.json") if p.name != "compendium.json")
FIXTURES = sorted((ROOT / "tests/fixtures").glob("*.json"))


def lessons_of(course):
    return [l for m in course["modules"] for l in m["lessons"]]


def read_index(home):
    return json.loads((home / "domains/index.js").read_text()[len("Explainer.registerIndex("):-3])


def step_with(visual):
    return {"short": "S", "title": "T", "body": ["B"], "visual": visual}


class FoundationTests(unittest.TestCase):
    def setUp(self):
        self.schema = json.loads((SKILL / "assets/course.schema.json").read_text())
        self.course = json.loads((SKILL / "domains/computing/networking.json").read_text())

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
    def test_every_starter_volume_and_fixture_is_valid(self):
        self.assertEqual(len(MAPS), 2)
        for path in DOMAINS + FIXTURES:
            with self.subTest(volume=path.stem):
                course = json.loads(path.read_text())
                self.assertEqual(self.errors(course), [])
                self.assertEqual(course["meta"]["id"], path.stem)

    def test_starter_library_is_compendiums_not_loose_pieces(self):
        self.assertEqual([p for p in (SKILL / "domains").glob("*.json")], [])  # nothing sits outside a compendium
        sizes = {}
        for mp in MAPS:
            data = json.loads(mp.read_text())
            vols = [json.loads((mp.parent / f"{v['id']}.json").read_text()) for v in data["volumes"]]
            self.assertEqual({p.stem for p in mp.parent.glob("*.json")} - {"compendium"}, {v["id"] for v in data["volumes"]})
            ls = [l for c in vols for l in lessons_of(c)]
            sizes[data["meta"]["id"]] = (len(vols), len(ls), sum(len(l["steps"]) for l in ls))
            for lesson in ls:
                self.assertEqual(lesson["steps"][-1]["visual"]["type"], "quiz", lesson["id"])
        self.assertEqual(sizes["economics-finance"][0], 9)
        self.assertGreaterEqual(sizes["economics-finance"][1], 95)
        self.assertGreaterEqual(sizes["economics-finance"][2], 680)
        self.assertEqual(sizes["computing"][0], 4)
        self.assertGreaterEqual(sizes["computing"][1], 30)
        self.assertGreaterEqual(sizes["computing"][2], 200)

    def test_recut_volumes_kept_every_lesson_of_the_earlier_domains(self):
        eco = {v: {l["id"] for l in lessons_of(json.loads((SKILL / "domains/economics-finance" / f"{v}.json").read_text()))}
               for v in ("econ-principles", "money-banking", "markets-instruments", "corporate-finance", "investing", "personal-finance")}
        everywhere = set().union(*eco.values())
        for lesson in ("opportunity-cost", "compound", "duration", "options", "bank-run", "crisis-2008", "statements", "valuation",
                       "income", "balance", "capm", "frontier", "mortgage", "pension", "matching", "securitization"):
            self.assertIn(lesson, everywhere)

    def test_a_link_inside_one_file_must_name_a_lesson(self):
        course = copy.deepcopy(self.course)
        course["modules"][0]["lessons"][0]["steps"][0]["see"] = {"lesson": "nowhere"}
        self.assertTrue(any("no lesson 'nowhere'" in e for e in self.errors(course)))
        course["modules"][0]["lessons"][0]["steps"][0]["see"] = {"lesson": "dns"}
        self.assertEqual(self.errors(course), [])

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
            index = read_index(home)
            self.assertEqual([c["id"] for c in index], ["economics-finance", "computing"] if index[0]["id"] != "computing" else ["computing", "economics-finance"])
            self.assertEqual({v["id"] for c in index for v in c["volumes"]}, {p.stem for p in DOMAINS})
            for path in DOMAINS:
                self.assertTrue((home / "domains" / path.parent.name / f"{path.stem}.js").is_file())
            # terms defined once in compendium.json reach every volume's loadable copy; the volume JSON stays as written
            shared = json.loads((SKILL / "domains/economics-finance/compendium.json").read_text())["glossary"]
            loaded = (home / "domains/economics-finance/investing.js").read_text()
            self.assertIn(json.dumps(shared[0]["term"], ensure_ascii=False), loaded)
            self.assertNotIn("glossary", json.loads((home / "domains/economics-finance/investing.json").read_text()))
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
            index = read_index(home)
            self.assertEqual({d["id"] for d in index}, {"mine", "nested"})  # a loose file is a compendium of one volume
            by = {d["id"]: d for d in index}
            self.assertEqual(by["nested"]["category"], ["科学", "物理"])
            self.assertEqual([v["id"] for v in by["nested"]["volumes"]], ["nested"])
            self.assertEqual(by["nested"]["volumes"][0]["file"], "domains/科学/物理/nested.js")
            self.assertEqual(by["nested"]["volumes"][0]["chapters"][0]["lessons"][0][0], lessons_of(course)[0]["id"])
            self.assertFalse((home / "domains/broken.js").exists())
            self.assertIn("科学 > 物理", self.library(home, "categories").stdout)
            # removing the JSON removes the generated copy on the next sync
            (home / "domains/mine.json").unlink()
            self.library(home, "sync")
            self.assertFalse((home / "domains/mine.js").exists())

    def volume(self, vid, **step0):
        course = copy.deepcopy(self.course)
        course["meta"]["id"] = vid
        course["meta"]["title"] = vid
        for lesson in lessons_of(course):
            for step in lesson["steps"]:
                step.pop("see", None)  # the copy stands alone; links are added per case
        course["modules"][0]["lessons"][0]["steps"][0].update(step0)
        return course

    def test_compendium_rules(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            self.library(home, "init", "--empty")
            src = home / "v.json"
            for vid in ("vol-a", "vol-b"):
                src.write_text(json.dumps(self.volume(vid)))
                added = self.library(home, "add", str(src), "--compendium", "demo", "--title", "Demo")
                self.assertEqual(added.returncode, 0, added.stdout + added.stderr)
            folder = home / "domains/demo"
            data = json.loads((folder / "compendium.json").read_text())
            self.assertEqual([v["id"] for v in data["volumes"]], ["vol-a", "vol-b"])
            index = read_index(home)
            self.assertEqual([(c["id"], [v["id"] for v in c["volumes"]]) for c in index], [("demo", ["vol-a", "vol-b"])])
            self.assertIn("vol-b", self.library(home, "list").stdout)

            def sync_with(volumes=None, glossary=None, files=None):
                m = copy.deepcopy(data)
                if volumes is not None:
                    m["volumes"] = volumes
                if glossary is not None:
                    m["glossary"] = glossary
                (folder / "compendium.json").write_text(json.dumps(m))
                for name, course in (files or {}).items():
                    (folder / f"{name}.json").write_text(json.dumps(course))
                out = self.library(home, "sync", "--strict")
                return out, {v["id"] for c in read_index(home) for v in c["volumes"]}

            # a link into another volume must name a lesson that exists there
            out, listed = sync_with(files={"vol-b": self.volume("vol-b", see={"volume": "vol-a", "lesson": "nope"})})
            self.assertEqual(out.returncode, 1)
            self.assertIn("has no lesson 'nope'", out.stdout)
            self.assertEqual(listed, {"vol-a"})
            out, listed = sync_with(files={"vol-b": self.volume("vol-b", see={"volume": "vol-a", "lesson": "dns"})})
            self.assertEqual((out.returncode, listed), (0, {"vol-a", "vol-b"}))
            self.assertIn('"see":{"volume":"vol-a","lesson":"dns"}', (folder / "vol-b.js").read_text())
            # reading order must not loop, and must name real volumes
            out, listed = sync_with(volumes=[{"id": "vol-a", "requires": ["vol-b"]}, {"id": "vol-b", "requires": ["vol-a"]}])
            self.assertIn("form a loop", out.stdout)
            out, listed = sync_with(volumes=[{"id": "vol-a"}, {"id": "vol-b", "requires": ["vol-z"]}])
            self.assertIn("requires 'vol-z'", out.stdout)
            self.assertEqual(listed, {"vol-a"})
            # a listed volume whose file is missing is reported
            out, listed = sync_with(volumes=[{"id": "vol-a"}, {"id": "vol-b"}, {"id": "vol-c"}])
            self.assertIn("'vol-c' is listed but vol-c.json is not in the folder", out.stdout)
            self.assertEqual(listed, {"vol-a", "vol-b"})
            # a term is defined once per compendium
            twice = self.volume("vol-b"); twice["glossary"] = [{"term": "DNS", "def": "again"}]
            out, listed = sync_with(volumes=[{"id": "vol-a"}, {"id": "vol-b"}], glossary=[{"term": "DNS", "def": "names to addresses"}], files={"vol-b": twice})
            self.assertIn("'DNS' is already defined in compendium.json", out.stdout)
            self.assertEqual(listed, {"vol-a"})
            # a volume dropped into the folder without being listed is appended
            out, listed = sync_with(glossary=[], files={"vol-b": self.volume("vol-b"), "vol-d": self.volume("vol-d")})
            self.assertEqual((out.returncode, listed), (0, {"vol-a", "vol-b", "vol-d"}))
            # an invalid map hides the whole compendium instead of showing it half-built
            (folder / "compendium.json").write_text(json.dumps({"version": 1, "meta": {"id": "demo"}, "volumes": []}))
            out = self.library(home, "sync")
            self.assertIn("skipped demo/compendium.json", out.stdout)
            self.assertEqual(read_index(home), [])

    def test_workspace_emits_one_player_for_all_compendiums(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = subprocess.run([sys.executable, str(ROOT / "scripts/build_workspace.py"), "--out", tmp],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(len(list(Path(tmp).rglob("*.html"))), 1)
            built = sorted(p.relative_to(tmp).as_posix() for p in Path(tmp).rglob("*") if p.is_file())
            committed = sorted(p.relative_to(ROOT / "public/library").as_posix() for p in (ROOT / "public/library").rglob("*") if p.is_file())
            self.assertEqual(built, committed)  # the committed public/library folder is exactly this build
            for name in built:
                self.assertEqual((Path(tmp) / name).read_bytes(), (ROOT / "public/library" / name).read_bytes(), name)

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
