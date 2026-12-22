---
name: interactive-explainer
description: Turn any source material (article, doc, notes, transcript, PDF, codebase, topic) into a step-through visual explainer - one self-contained HTML file with a course sidebar, an animated isometric diagram, a step timeline and a narration panel. Use when the user asks for an "interactive explainer", "visual explainer", "step-by-step animated lesson", "course page", "turn this into a lesson/tutorial people can click through", "把内容做成交互式图解/课程/演示", or wants content compiled into the explainer JSON format and presented with the HTML template.
---

# Interactive explainer

Compile content into a course JSON (`assets/course.schema.json`), then add it to the user's local library, where one shared player (`assets/template.html` plus the trusted modules in `player/`) lists every compiled domain. The player is generic: never edit it per course, all variation lives in the JSON. That is what keeps output consistent and lets a course be re-rendered later.

This is a general-purpose knowledge translator, not a course-specific generator. The protocol's course/module/lesson names are containers for any subject. Read `references/compilation-contract.md` before translating: it defines input handling, source fidelity, visual selection and the hand-off. Do not introduce subject-specific fields or edit the installed schema to make one source pass.

For a shared multi-project base or dynamic JSON loading, read `references/player-architecture.md`. Prefer one reusable player plus separate JSON files when publishing multiple knowledge artifacts; retain embedded HTML as the offline distribution option.

## Workflow

1. Use a fresh scratch folder, `WORK`, for each compilation so repeated uses cannot overwrite earlier output. Resolve `SKILL_ROOT` to this installed skill's directory; if scripts cannot run there, copy the whole skill into `WORK/skill` and use that as `SKILL_ROOT`.
2. Read the whole source and map its claims and mechanisms before writing `WORK/course.json` following the authoring rules below. `assets/example.course.json` is a working structural example, not content to reuse for unrelated subjects; `assets/course.schema.json` is the contract, with a description on every field.
3. Validate: `python3 "$SKILL_ROOT/scripts/build.py" "$WORK/course.json" --check` (Python 3, standard library only). It lists every problem with its path (`modules[0].lessons[1].steps[3].focus: ...`). Fix the JSON and rerun until it prints `valid`. Read warnings too; remove ignored scene fields on visual steps and check unconnected flows rather than treating validation as proof of a good explanation.
4. Add it to the local library: `python3 "$SKILL_ROOT/scripts/library.py" add "$WORK/course.json"`. The library is `~/explainer` (or `EXPLAINER_HOME`); the first run creates it. The command writes `domains/<meta.id>.json`, refreshes the generated list and prints the path of `player.html`. Adding a course whose `meta.id` already exists replaces that domain, so keep the id stable when recompiling and pick a new id for new content.
5. Look at it: open the printed `player.html` in a browser, open the new domain, step through at least one lesson and screenshot it. The validator catches broken references and collisions, not a diagram that fails to tell the story.
6. Tell the user where the library is and that the domain is in it. Only when they ask for a single shareable file, also build `python3 "$SKILL_ROOT/scripts/build.py" "$WORK/course.json" -o "$WORK/<id>.html"`; it works offline from a double-click.

## The local library

One folder holds everything a user has compiled: `player.html` and `domains/`. The player lists the domains by category, searches them and opens one on demand, so thousands of domains stay usable.

- Set `meta.category` on every course, broad to narrow, 1-3 levels, e.g. `["经济与金融", "金融"]`. Before choosing, run `python3 "$SKILL_ROOT/scripts/library.py" categories` and reuse an existing category when one fits; a new spelling creates a new branch.
- `meta.description` is what the library card shows and what search matches; write one or two concrete sentences.
- `library.py sync` rebuilds the list after JSON files were dropped into `domains/` (subfolders allowed), moved or deleted. Invalid files are reported and left out.
- Never edit `player.html` or the generated `.js` files; `sync` rewrites them.

## Compiling content into a course

Structure: course > modules (chapters) > lessons (one question each) > steps (one idea each).

- **Scale to the source.** A short article is 1 module with 1-3 lessons. Only a book-sized source needs many modules. Do not pad.
- **A lesson answers one question** in 5-9 steps, ordered as a story: a concrete starting situation, the mechanism one move at a time, what goes wrong or why it matters, a recap. Open with a specific scenario and named actors, not a definition.
- **A step is one idea**: 1-2 short paragraphs (under ~60 words total), and something must visibly change on the stage from the previous step. If nothing would change, merge the steps.
- **Stay faithful.** Every claim and number comes from the source. Do not invent statistics to fill a chart; drop the chart instead. When there is no source document, teach with small scenarios that are plainly examples and quote no real-world figures.
- Write all text in the source's language (or the one the user asks for) and set `meta.lang`. `short` labels are 1-2 words.
- Give 3-5 steps per lesson a `teaches` line - the takeaways the reader ticks off.

## Designing a scene

A lesson with a `scene` gets an isometric diagram. Use one when the content has actors and things moving between them (systems, processes, organisations, supply chains, protocols, money, data). Design the full scene once per lesson; steps only reveal, dim, annotate and animate it.

- **Nodes**: 4-7 is ideal. Pick `kind` by role (see the schema descriptions); use `tile` or `box` with an emoji `icon` for abstract concepts.
- **Grid**: integer `x`,`y`. +x runs to the lower right, +y to the lower left. Space connected nodes 3 cells apart; the build rejects nodes closer than 2, and nodes that hide each other's label (two nodes on the same screen column, i.e. equal x - y). Lay the main path along one axis and branch off the other.
- **Edges** are drawn as L-shaped lines on the ground. If the build says a line runs through a node, flip that edge's `via` or move a node.
- **Per step**: `show` grows as the story introduces actors (omit it once everything is on stage); `focus` names the 2-3 nodes this step is about; `flows` send tokens along edges and are what makes the diagram explain something, so most steps have one; `badges` put a few words above a node (what it says or holds); `marks` flag ok/warn/bad; `stats` show up to 3 running counters.
- Use token kinds consistently in a lesson and list them in `legend`.

## When there is no scene

For ideas that are not spatial, give a step a `visual` instead (it replaces the scene for that step; a lesson without a `scene` needs one on every step):

| type | use for |
| --- | --- |
| `cards` | 2-6 parallel items: options, parts, pros and cons |
| `bars` | comparing real quantities from the source |
| `chart` | curves and trends on a 0-100 plane: lines, a marked point, a shaded gap |
| `code` | a short command, config or data sample, with highlighted lines |
| `quote` | the single sentence to remember |
| `chart` | curves and trends; give `xAxis`/`yAxis` when the numbers are real, `style: area` or `bars` per series |
| `table` | rows and columns: statements, schedules, comparisons; `highlight` the rows this step is about |
| `formula` | one formula, its symbols, and a worked substitution |
| `calc` | a formula the reader should play with: 1-3 sliders, live outputs, optional curve |
| `timeline` | dated events; `current` marks how far this step has got |
| `flow` | branching logic or a cause chain; `active` lights the part this step explains |
| `quiz` | one multiple-choice check, usually the last step |

Mix them: a scene lesson can end on a `bars` step and a `quiz`.

Reuse one `table`, `timeline` or `flow` across consecutive steps and change only `highlight`, `current` or `active`: the picture stays still while the story moves through it.

`calc` expressions use numbers, the input ids, `+ - * / ^ ( )` and `min max pow ln exp sqrt abs round`. An output with an `id` can be used by later outputs. Compute any number you quote in body text with the same formula; do not estimate it.

## Glossary and sources

- `glossary` (course level): terms the source defines or a newcomer would not know. Each becomes tappable where it first appears in a step's body. Keep definitions to one sentence taken from the source.
- `sources` (course level) plus `cite` on a step: use them whenever the course is compiled from documents, so every step shows where it came from.

## Limits worth knowing

- Lengths in the schema are hard limits sized to the layout; when the build says a string is too long, shorten the wording rather than splitting it across fields.
- Body text supports only inline `**bold**`, `*italic*`, `` `code` `` and `[links](https://...)`.
- Interface labels are built in for `en` and `zh`; other languages fall back to English labels around the course's own text.
- Reader progress is saved in the browser under `meta.id`; keep the id stable across rebuilds of the same course.
