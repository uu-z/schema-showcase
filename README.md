# Interactive Explainer

**A foundation for compiling content into interactive knowledge.** 通用知识编译基座：做鱼竿，不是鱼。

Install the translator skill once. Give your agent your own article, document, notes, transcript, codebase or topic. It produces a validated knowledge JSON document; the same generic HTML player turns that document into a self-contained, offline interactive explainer. No subject-specific template edits and no hosted service are required.

The product is the reusable protocol, player and translator — not the economics course, not a course website, and not a service that requires its author to create each explainer for you. “Any content” describes the input ambition, not a claim that every source or every possible diagram is already supported.

Three parts:

| Part | What it is | File |
| --- | --- | --- |
| **Protocol** | A subject-independent JSON format for step-by-step knowledge; `course > modules > lessons > steps` are its document containers | [`course.schema.json`](skills/interactive-explainer/assets/course.schema.json), [SPEC.md](SPEC.md) |
| **Player** | A modular microkernel bundled into one reusable HTML; renders embedded or dynamically loaded JSON | [`template.html`](skills/interactive-explainer/assets/template.html), [`player/`](skills/interactive-explainer/player) |
| **Translator** | An agent skill that turns source material into a valid course and builds the page | [`SKILL.md`](skills/interactive-explainer/SKILL.md), [`build.py`](skills/interactive-explainer/scripts/build.py) |

Because the player is fixed and all variation lives in the JSON, courses stay consistent, can be checked by a machine, and can be re-rendered later by a better player.

```text
Your source → Agent translator → Knowledge JSON → Validator → Generic HTML player
```

## The local library

Everyone who installs the skill gets one folder, `~/explainer` (or `EXPLAINER_HOME`):

```text
~/explainer/
  player.html        the shared base; open this
  domains/
    finance.json     one file per compiled domain (subfolders allowed)
    index.js         generated list
    finance.js       generated loadable copy
```

```bash
python3 skills/interactive-explainer/scripts/library.py init          # create it with the starter domains
python3 skills/interactive-explainer/scripts/library.py add my.json   # validate and add a domain
python3 skills/interactive-explainer/scripts/library.py sync          # after dropping files into domains/
```

Double-click `player.html`: it lists every domain by category, searches them, and opens one without a reload. No server is needed. The starter set is 13 domains across finance, economics, accounting, law, history, biology, maths, software, AI, operations and product manuals; the finance course alone has 31 lessons and 220 steps. They exist to exercise the kernel, and each kernel feature (tables, formulas, slider models, timelines, flow diagrams, real-unit charts, glossary, sources, search, categories) was added because one of them needed it.

To see the whole library in a browser from this repository: `python3 scripts/preview.py` and open http://localhost:8080.

## Monorepo: many projects, one evolving base

```text
packages/                         shared package entry points (symlinks)
  protocol/course.schema.json     → canonical skill schema
  compiler/build.py              → canonical skill compiler
  player/                        → canonical registered runtime modules
skills/interactive-explainer/     self-contained public installation unit
projects/*/project.json           project ids and content paths, no player forks
workspace.json                   project list
scripts/build_workspace.py       builds one base + validated project JSON
examples/                        cross-domain compatibility fixtures
tests/                           portability and protocol regression checks
```

The canonical sources stay inside the skill so copying it alone still works. Repository package aliases do not create duplicate copies. The runtime separates lifecycle, validation, loading, navigation, scenes and individual visual renderers; trusted modules register with the microkernel and are bundled into one HTML.

```bash
python3 scripts/build_workspace.py --out /tmp/knowledge-output
```

The output contains one `player.html`, separate project JSON files and `projects.json`. Serve this directory over HTTP and open `player.html?course=economics/course.json` or `player.html?course=networking/course.json`. Add a project configuration to `workspace.json` to compile another project; do not copy or customize the player. Add `--offline` to also produce embedded, standalone HTML per project.

## Dynamic JSON, including offline file loading

```bash
python3 skills/interactive-explainer/scripts/build.py --player -o player.html
```

Open that one HTML and choose a JSON file; choose another to switch projects without rebuilding. Local file selection works offline. When served over HTTP, `?course=path.json` or `Explainer.loadURL('path.json')` loads same-origin JSON without credentials. Cross-origin and non-HTTP URLs are rejected. Invalid JSON fails validation before replacing the current document. Progress is isolated by `meta.id`.

The shared base can evolve independently of project content; embedded HTML needs rebuilding to receive player updates. See the [microkernel architecture](skills/interactive-explainer/references/player-architecture.md).

## Install once, compile repeatedly

Requires Python 3 and an agent that supports Agent Skills. Source extraction uses whatever reading tools your agent already has; the compiler itself does not download URLs, OCR PDFs or call an AI model. Unreadable sources must be reported, not silently replaced with invented content.

The installable folder is [`skills/interactive-explainer`](skills/interactive-explainer). Copy that folder to your agent's skill directory. For Claude Code, from a local copy of this repository:

```bash
mkdir -p ~/.claude/skills
cp -R skills/interactive-explainer ~/.claude/skills/
```

Then ask: “把这份材料编译成交互式知识，输出 JSON 和离线 HTML。” Reuse the same installation for your next source.

For a public GitHub repository, the Skills CLI command will be:

```bash
npx skills add <owner>/<repo> --skill interactive-explainer
```

`<owner>/<repo>` is a placeholder, not a published repository address. Public registry installation has not been verified; the local copy-and-build path is covered by the regression tests below.

## Compile without an agent

Write or edit a protocol JSON document, then validate and build it. Python standard library only; run from the repository root:

```bash
python3 skills/interactive-explainer/scripts/build.py my.course.json --check
python3 skills/interactive-explainer/scripts/build.py my.course.json -o my.html
```

The build validates first and reports problems with their paths, for example
`modules[0].lessons[1].steps[3].focus: 'api' is not a node of this scene`.
Fix the JSON, not the generic player. The output is one HTML file; keep the JSON as the editable source.

See the [translation contract](skills/interactive-explainer/references/compilation-contract.md) for input handling, source fidelity, visual selection and delivery requirements.

## Cross-domain compatibility examples

Download and open in a browser:

- [`examples/economics-101.html`](examples/economics-101.html): 经济学入门, 8 lessons, 64 steps ([source](examples/economics-101.course.json))
- [`examples/url-to-page.html`](examples/url-to-page.html): 从网址到页面, 3 lessons ([source](examples/url-to-page.course.json))
- [`examples/player.html`](examples/player.html): reusable single-HTML base; load either source JSON from the file picker.

These are compatibility fixtures, not the product catalog. Both compile with the exact same unmodified schema and template. Add a new domain to expose a reusable capability gap, not to increase the number of courses.

## Verify the foundation

```bash
python3 -m unittest discover -s tests -v
```

Tests copy only the installable skill into a fresh directory, compile both domain fixtures, compare the output with the checked-in HTML, and reject invalid protocol documents. They verify deterministic compilation and portability, not the factual accuracy of arbitrary AI-generated content.

Where Python Playwright and Chromium are already available, `python3 tests/browser_player.py` checks offline file loading, project switching, all 83 example steps and quizzes, invalid input, mobile/dark presentation, and same-origin credential-free JSON requests. It writes screenshots under `/tmp/browser/foundation/`.

## A step, in the protocol

```json
{
  "short": "查地址",
  "title": "先把名字换成地址",
  "body": ["浏览器去问 **DNS**：“example.com 的地址是多少？”"],
  "teaches": "域名要先翻译成 IP 地址",
  "show": ["you", "browser", "dns"],
  "focus": ["browser", "dns"],
  "flows": [{ "path": ["browser", "dns", "browser"], "token": "dot" }],
  "badges": { "dns": "93.184.216.34" }
}
```

`show` puts actors on the stage, `focus` dims the rest, `flows` animates something travelling between them, `badges` annotates. Steps can also swap the diagram for cards, bars, a line chart, code, a quote or a quiz. See [SPEC.md](SPEC.md).

## License

MIT. See [LICENSE](LICENSE).
