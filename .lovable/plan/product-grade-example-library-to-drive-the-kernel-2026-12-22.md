# Product-grade example library to drive the kernel

## Goal

Grow from 2 small samples to a library of 12 projects, with one deep, complete finance course as the flagship. Every gap an example exposes is fixed in the shared kernel and protocol, never in a subject-specific way. One `player.html` plays everything.

## Local domain library (the foundation of everything below)

Everyone who installs the skill gets one local folder. The skill compiles content into it, and the base HTML in that folder shows every domain found there.

```text
~/explainer/                 (override with EXPLAINER_HOME)
  player.html                the shared base, replaced on skill upgrade
  domains/
    finance.json             one file per domain, written by the skill
    economics.json
    ...
    index.js                 generated list of domains
    finance.js               generated loadable copy of finance.json
```

- Double-click `player.html`: it loads the list automatically, opens the library grid, and switches domains without a reload. No server, no file picker.
- Compiling new content = the skill validates it, writes `domains/<id>.json` and refreshes the generated files. It then appears in the library on next open.
- Dropping a JSON someone shared into `domains/` and running one sync command adds it too; invalid files are reported and skipped, never shown broken.
- The 12 projects in this repo ship as the starter content of that folder.

## What you will see

- One page opens to a library: a grid of all projects (title, domain, lesson count, your progress). Click one to play it, one control to come back. No extra buttons.
- A finance course deep enough to be used as a real product.
- Eleven other projects from very different kinds of source material, each chosen because it stresses a different part of the kernel.

## Flagship: 金融 (Chinese, about 7 chapters, 28 lessons, 220+ steps)

1. 货币的时间价值: 单利与复利, 现值与终值, 年金, 贴现率, NPV 与 IRR
2. 债券: 票息与到期收益率, 价格与利率的跷跷板, 久期, 收益率曲线, 信用利差
3. 股票: 所有权与分红, 三张报表怎么连起来, 估值 (PE、DCF), 市场如何撮合成交
4. 风险与组合: 波动与回撤, 分散, 相关性, 有效前沿, CAPM 与夏普比率
5. 衍生品: 远期与期货, 期权的收益图, 对冲, 杠杆与保证金
6. 金融体系: 银行资产负债表, 挤兑, 证券化, 2008 危机的传导链, 央行工具
7. 个人理财: 应急金, 房贷 (等额本息与等额本金), 指数基金与费率, 养老金

Every lesson ends with a quiz. Numbers are worked examples, labelled as illustrative; formulas are standard textbook ones.

## The other eleven projects

| Project | Source type | What it stresses |
| --- | --- | --- |
| 经济学入门 (exists) | topic | charts, scenes |
| 从网址到页面 (exists) | topic | scene flows |
| Git internals (English) | technical doc | code, object graph, English UI |
| 一次线上事故复盘 | incident report | timeline, cause chain |
| 新员工入职 SOP | company process doc | step lists, checklists |
| 贝叶斯定理 | math | formulas, interactive numbers |
| 免疫系统如何应答 | science article | many-actor scene |
| 丝绸之路 | history | timeline, long narrative |
| 劳动合同要点 | legal text | tables, faithful quoting with sources |
| 如何读财报 (real statement layout) | spreadsheet-like data | large tables, row highlights |
| How a transformer works (English) | paper | diagrams plus formulas |
| 产品说明书: 咖啡机 | manual | troubleshooting branches |

Each project keeps its source text next to its compiled JSON, so the compile step is reproducible and reviewable.

## Kernel and protocol upgrades these examples require

All added as optional features, so existing courses keep building (protocol version stays 1).

- Library home: the player reads the local domain list and shows the grid; progress per domain; last opened domain is remembered.
- `table` visual: headers, rows, highlighted rows or cells (financial statements, comparisons).
- `formula` visual: a formula with named variables and a worked substitution.
- `calc` visual: 1 to 3 sliders bound to a declared formula, result and optional curve update live (compound interest, bond price vs rate, mortgage payment, Bayes). Formulas are a small safe expression language, not JavaScript.
- `timeline` visual: dated events with a current marker.
- `flow` visual: branching decision or cause chain (troubleshooting, crisis transmission).
- `chart` upgrades: real axis units and tick labels, bar and area series, payoff charts with a zero line.
- Course-level `glossary` (terms get a tap-to-define popup) and `sources` (steps can cite a source entry).
- Search across lessons in the sidebar, since a 28-lesson course needs it.
- Lazy loading: the library loads only the domain list; each domain loads when opened.

## Build order

1. Local domain folder, sync command, library home and lazy loading, with the two existing projects.
2. `table`, `formula`, `calc`, chart upgrades, then finance chapters 1 to 3.
3. `flow`, glossary, sources, search, then finance chapters 4 to 7.
4. `timeline`, then the remaining ten projects, fixing any kernel gap each one reveals.
5. Full regression run, rebuild `examples/`, update docs, save a playable copy to your Files.

## Technical details

- New modules under `skills/interactive-explainer/player/`: `library.js`, `visual-table.js`, `visual-formula.js`, `visual-calc.js`, `visual-timeline.js`, `visual-flow.js`, `expr.js` (tokenizer plus evaluator for `+ - * / ^ ( )`, `min max pow ln exp sqrt`, declared variables only), `glossary.js`, `search.js`; registered through the existing kernel `define` contract.
- Local library: new `scripts/library.py` with `init` (create the folder, copy `player.html` and starter domains), `add <course.json>` (validate, copy, sync) and `sync` (rescan `domains/*.json`, validate each, regenerate `index.js` and per-domain `.js`). Generated `.js` files call `Explainer.registerIndex(...)` / `Explainer.registerDomain(id, data)` and are loaded with script tags, because a page opened from disk cannot list a folder or fetch local JSON. The JSON stays the source of truth; the player re-validates data on registration. Over HTTP the same folder also works through the existing same-origin JSON loader.
- `SKILL.md` delivery step changes from "build one HTML" to "add to the local library", with standalone single-file export kept as an option.
- Each schema change lands together in `course.schema.json`, `validation.js`, `build.py`, `SKILL.md`, `SPEC.md`, and the representation table in `references/compilation-contract.md`.
- Validator additions: expression parses and references only declared variables; table row widths match headers; timeline dates ordered; flow has no dangling branch; glossary and source ids resolve.
- Projects move to `projects/<id>/{project.json, source.md, course.json}`; `project.json` gains `title`, `domain`, `lang` for the library index; `build_workspace.py` emits them into `projects.json`. `examples/` stays as built output.
- The earlier economics generator script no longer exists; course JSON files are the source of truth and are edited directly.
- Tests: unit tests for `expr.js` and each new validator rule; `tests/browser_player.py` extended to run `library.py init` in a temp folder, open `player.html` from disk, see all domains listed, add a domain and see it appear, confirm an invalid file is skipped, play every step of all 12 projects, drag a slider and assert the result, open a glossary term, search, and repeat on phone width and dark mode.
- Size budget: `player.html` stays under 150 KB without embedded content.

## Optional ideas

- English edition of the finance course to test translation as a compile target.
- Export of a single lesson as a standalone HTML for sharing.
