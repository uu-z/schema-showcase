# Interactive Explainer

**A foundation for compiling content into interactive knowledge.** 通用知识编译基座：做鱼竿，不是鱼。

Install the translator skill once. Give your agent your own article, document, notes, transcript, codebase or topic. It produces a validated knowledge JSON document; the same generic HTML player shows it inside your local library, where every domain is one compendium of volumes. No subject-specific template edits and no hosted service are required.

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

## The local library: one compendium per domain

Everyone who installs the skill gets one folder, `~/explainer` (or `EXPLAINER_HOME`):

```text
~/explainer/
  player.html                    the shared base; open this
  domains/
    economics-finance/
      compendium.json            the map: volumes in reading order, shared glossary
      microeconomics.json        one volume = one course JSON
      macroeconomics.json
      ...
    computing/
      compendium.json
      ...
    index.js, */*.js             generated, disposable
```

```bash
python3 skills/interactive-explainer/scripts/library.py init                                  # create it with the starter compendiums
python3 skills/interactive-explainer/scripts/library.py list                                  # compendiums and their volumes
python3 skills/interactive-explainer/scripts/library.py add my.json --compendium computing    # validate and add a volume
python3 skills/interactive-explainer/scripts/library.py add my.json --compendium law --title 法律   # start a new compendium
python3 skills/interactive-explainer/scripts/library.py sync                                  # after dropping files into domains/
```

Double-click `player.html`. The home page lists compendiums, not loose pieces. Opening one shows its map: every volume, chapter and lesson on one page, what is done, and where to continue. Inside a compendium the glossary is shared, lessons link to related lessons in other volumes, and finishing a volume leads to the next. Volumes load only when opened, so a compendium can grow without slowing the page. No server is needed.

The starter library is two compendiums:

| Compendium | Volumes | Size |
| --- | --- | --- |
| 经济与金融 | 经济学原理 · 微观经济学 · 宏观经济学 · 货币与银行 · 金融市场与工具 · 公司金融与会计 · 投资与组合 · 国际经济与金融 · 个人理财 | 9 volumes, 97 lessons, 690 steps |
| 计算机基础 | 网络 · 软件工程与 Git · 运维与事故 · 人工智能 | 4 volumes, 30 lessons, 205 steps |

They exist to exercise the kernel on product-sized content. Content is written from general textbook knowledge with demo numbers; see each project's `source.md`.

This repository's root also holds a small web app whose only job is to show `public/library/` (the output of `scripts/build_workspace.py --out public/library`) in the Lovable preview.

## Monorepo: many projects, one evolving base

```text
packages/                         shared package entry points (symlinks)
  protocol/                       → course.schema.json, compendium.schema.json
  compiler/                       → build.py, library.py
  player/                         → registered runtime modules
skills/interactive-explainer/     self-contained public installation unit (carries the starter compendiums)
projects/*/project.json           one project per compendium: id, source folder, source notes
workspace.json                    project list
scripts/build_workspace.py        builds one base + every compendium into a library folder
tools/authoring/                  scripts that generated the starter volumes
tests/                            rule tests, browser checks, small compiler fixtures
public/library/                   the built library shown in the preview
```

```bash
python3 scripts/build_workspace.py --out /tmp/knowledge-output
```

The output is a library folder: one `player.html` and one folder per compendium. Add a project configuration to `workspace.json` to include another compendium; do not copy or customize the player. One invalid volume fails the whole build.

## Single files

```bash
python3 skills/interactive-explainer/scripts/build.py my.course.json -o my.html     # one course embedded in one offline HTML
python3 skills/interactive-explainer/scripts/build.py --player -o player.html       # the bare base; pick a JSON file to load
```

Served over HTTP, `?course=path.json` or `Explainer.loadURL('path.json')` loads same-origin JSON without credentials. Cross-origin and non-HTTP URLs are rejected. Invalid JSON fails validation before replacing the current document. See the [microkernel architecture](skills/interactive-explainer/references/player-architecture.md).

## Install once, compile repeatedly

Requires Python 3 and an agent that supports Agent Skills. Source extraction uses whatever reading tools your agent already has; the compiler itself does not download URLs, OCR PDFs or call an AI model. Unreadable sources must be reported, not silently replaced with invented content.

The installable folder is [`skills/interactive-explainer`](skills/interactive-explainer). Copy that folder to your agent's skill directory. For Claude Code, from a local copy of this repository:

```bash
mkdir -p ~/.claude/skills
cp -R skills/interactive-explainer ~/.claude/skills/
```

Then ask: “把这份材料编译成交互式知识，放进我的知识库。” Reuse the same installation for your next source.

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

## Verify the foundation

```bash
python3 -m unittest discover -s tests -v
python3 tests/browser_player.py /tmp/browser/foundation     # needs Python Playwright and Chromium
```

The rule tests cover the protocol, the compendium rules (reading order, links between volumes, shared glossary, missing or invalid files), a fresh install, and that `public/library/` equals a fresh build. The browser run opens the library from disk, walks every step of every starter volume, and checks the map, links between volumes, carried-over progress, a loose single file, invalid input, phone width, dark mode and HTTP serving. They verify the machinery, not the factual accuracy of arbitrary AI-generated content.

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
