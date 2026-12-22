"""Regression checks for the installable protocol/player/translator boundary."""
import copy
import importlib.util
import json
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


class FoundationTests(unittest.TestCase):
    def setUp(self):
        self.schema = json.loads((SKILL / "assets/course.schema.json").read_text())
        self.course = json.loads((ROOT / "examples/url-to-page.course.json").read_text())

    def errors(self, course):
        errors, warnings = [], []
        build.check_schema(course, self.schema, self.schema, "course", errors)
        if not errors:
            build.check_meaning(course, errors, warnings)
        return errors

    def test_fresh_local_install_compiles_both_domains_without_template_changes(self):
        with tempfile.TemporaryDirectory() as tmp:
            installed = Path(tmp) / "installed/interactive-explainer"
            shutil.copytree(SKILL, installed)
            template = installed / "assets/template.html"
            before = template.read_bytes()
            for source in sorted((ROOT / "examples").glob("*.course.json")):
                with self.subTest(domain=source.stem):
                    local_source = Path(tmp) / source.name
                    shutil.copyfile(source, local_source)
                    output = local_source.with_suffix("").with_suffix(".html")
                    result = subprocess.run(
                        [sys.executable, str(installed / "scripts/build.py"),
                         str(local_source), "-o", str(output)],
                        cwd=tmp, capture_output=True, text=True,
                    )
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                    self.assertIn("valid:", result.stdout)
                    self.assertEqual(output.read_bytes(),
                                     source.with_suffix("").with_suffix(".html").read_bytes())
                    self.assertNotIn("__COURSE_JSON__", output.read_text())
            self.assertEqual(template.read_bytes(), before)
            self.assertTrue((installed / "references/compilation-contract.md").is_file())

    def test_unknown_subject_specific_fields_are_rejected(self):
        self.course["economicsOnly"] = True
        self.assertTrue(any("unknown property" in e for e in self.errors(self.course)))

    def test_workspace_emits_one_player_for_multiple_projects(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = subprocess.run([sys.executable, str(ROOT / "scripts/build_workspace.py"),
                                     "--out", tmp], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            index = json.loads((Path(tmp) / "projects.json").read_text())
            self.assertEqual({p["id"] for p in index["projects"]}, {"economics", "networking"})
            self.assertEqual(len(list(Path(tmp).rglob("*.html"))), 1)
            self.assertIn("Explainer.define('loader'", (Path(tmp) / "player.html").read_text())
            for project in index["projects"]:
                self.assertTrue((Path(tmp) / project["course"]).is_file())

    @unittest.skipUnless(shutil.which("node"), "Node is needed only for runtime module checks")
    def test_dynamic_validator_matches_static_rejections_and_kernel_registry(self):
        invalids = []
        bad = copy.deepcopy(self.course)
        bad["extraField"] = "unknown"
        invalids.append(bad)
        bad = copy.deepcopy(self.course)
        bad["modules"][0]["lessons"][0]["steps"][0]["show"] = ["absent"]
        invalids.append(bad)
        bad = copy.deepcopy(self.course)
        bad["modules"][0]["lessons"][0].pop("scene")
        invalids.append(bad)
        bad = copy.deepcopy(self.course)
        bad["modules"][0]["lessons"][0]["steps"][-1]["visual"]["answer"] = 99
        invalids.append(bad)
        for bad in invalids:
            self.assertTrue(self.errors(bad))
        kernel = (SKILL / "player/kernel.js").read_text()
        validator = (SKILL / "player/validation.js").read_text().replace(
            "__COURSE_SCHEMA__", json.dumps(self.schema))
        valid = [json.loads(p.read_text()) for p in sorted((ROOT / "examples").glob("*.course.json"))]
        program = kernel + "\n" + validator + "\n" + """
const assert = require('node:assert/strict');
const validate = Explainer.create('validation');
""" + f"const valid={json.dumps(valid)},invalid={json.dumps(invalids)};\n" + """
valid.forEach(data => assert.equal(validate(data), data));
invalid.forEach(data => assert.throws(() => validate(data)));
assert.throws(() => Explainer.define('validation', () => null), /Duplicate/);
assert.throws(() => Explainer.create('unknown'), /Unsupported/);
let mounted=0,disposed=0;
Explainer.define('ui', () => { mounted++; return () => disposed++; });
Explainer.mount(valid[0]);
assert.throws(() => Explainer.mount(invalid[0]));
assert.equal(mounted,1);assert.equal(disposed,0);
Explainer.mount(valid[1]);
assert.equal(mounted,2);assert.equal(disposed,1);
Explainer.destroy();assert.equal(disposed,2);
"""
        result = subprocess.run(["node"], input=program, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_unknown_nodes_are_rejected(self):
        self.course["modules"][0]["lessons"][0]["steps"][0]["show"] = ["not-a-node"]
        self.assertTrue(any("not a node" in e for e in self.errors(self.course)))

    def test_scene_free_steps_need_visuals(self):
        lesson = self.course["modules"][0]["lessons"][0]
        lesson.pop("scene", None)
        self.assertTrue(any("needs a 'visual'" in e for e in self.errors(self.course)))

    def test_quiz_answers_must_name_an_option(self):
        steps = self.course["modules"][0]["lessons"][0]["steps"]
        steps[-1] = {"short": "Quiz", "title": "Check", "body": ["Check."],
                     "visual": {"type": "quiz", "question": "Choose?",
                                "options": ["A", "B"], "answer": 2, "explain": "A."}}
        self.assertTrue(any("out of range" in e for e in self.errors(self.course)))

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