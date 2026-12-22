# Course protocol, version 1

A course is one JSON document. The normative definition is [`course.schema.json`](skills/interactive-explainer/assets/course.schema.json) (JSON Schema 2020-12), with a description on every field. `build.py` enforces the schema plus the rules under "Rules beyond the schema". This page is the overview.

## Shape

```text
course
├─ version   1 (optional)
├─ meta      id, title, lang, description, icon, accent, author, authorUrl
└─ modules[] id, title, color
   └─ lessons[] id, title, summary, minutes, level
      ├─ scene (optional)   the diagram, designed once per lesson
      │  ├─ nodes[]   id, kind, label, x, y, color, icon
      │  ├─ edges[]   from, to, label, via, dashed, arrow
      │  └─ legend[]  token, color, label
      └─ steps[] (3-12)     one idea each
         ├─ short, title, tag, body[], teaches
         ├─ show[], focus[], flows[], badges{}, marks{}   drive the scene
         ├─ stats[]                                       up to 3 counters
         └─ visual                                        replaces the scene for this step
```

## Scene

An isometric grid with integer coordinates. `+x` runs toward the lower right of the screen, `+y` toward the lower left.

- **Node kinds**: `person`, `device`, `server`, `database`, `cloud`, `building`, `box`, `tile`, `doc`, `wall`. `box` and `tile` take an emoji `icon` for anything else.
- **Edges** are L-shaped lines on the ground. `via: "x"` (default) travels along x first, `"y"` along y first, `"straight"` draws a diagonal.
- **Colors**: `ink`, `gray`, `green`, `blue`, `purple`, `orange`, `red`, `yellow`, `teal`, `pink`, `paper`.

## Step fields that drive the scene

| Field | Meaning |
| --- | --- |
| `show` | Node ids visible in this step. Omitted: all nodes. An edge is visible when both ends are |
| `focus` | Node ids kept bright; everything else dims |
| `flows` | Tokens travelling along `path` (node ids), following the edge between each pair. `token`: `msg`, `lock`, `key`, `coin`, `doc`, `alert`, `dot`. Optional `color`, `count` (1-5), `speed` |
| `badges` | Node id → a few words in a bubble above the node |
| `marks` | Node id → `ok`, `warn` or `bad` status dot |
| `stats` | Up to 3 label/value counters in the corner of the stage |

## Visuals

A step with `visual` shows it instead of the scene. A lesson without a `scene` needs one on every step.

| `type` | Fields |
| --- | --- |
| `cards` | `items[]`: `title`, `text`, `icon`, `tone` |
| `bars` | `unit`, `items[]`: `label`, `value`, `display`, `tone` |
| `chart` | `xLabel`, `yLabel`, `lines[]` (`label`, `color`, `dashed`, `points` as `[x, y]` in 0-100), `points[]` (labelled markers), `band` (shaded span between two x values) |
| `code` | `code`, `highlight[]` (1-based line numbers) |
| `quote` | `text`, `by` |
| `quiz` | `question`, `options[]`, `answer` (0-based), `explain` |

## Text

`body` is an array of paragraphs. Inline `**bold**`, `*italic*`, `` `code` `` and `[links](https://...)` only. All text is escaped; a course cannot inject markup or script into the player.

## Rules beyond the schema

- Lesson ids are unique across the course; node ids are unique within a scene.
- Every id in `show`, `focus`, `flows`, `badges`, `marks` and in edges names a node of that lesson's scene, and is visible in that step.
- Nodes keep at least 2 grid cells apart, and no node stands in front of another's label.
- An edge's line does not pass through a third node.
- `quiz.answer` is a valid option index; `chart.band.from` is less than `to`.
- String lengths in the schema are hard limits sized to the player's layout.

## Compatibility

- A player must render any document valid under version 1 and ignore nothing silently: unknown properties are invalid.
- Additions that keep existing documents valid (a new node kind, token or visual type) stay in version 1. Anything that changes the meaning of an existing field increments `version`.
- Reader progress is stored by the player in the browser under `meta.id`, so keep the id stable across rebuilds of the same course.

## Player packaging and dynamic input

The protocol is independent of the delivery mode. An embedded HTML contains a validated document in its `course-data` script. A reusable HTML contains the same player modules and schema but loads documents at runtime: local JSON files work offline; `?course=relative/path.json` and `Explainer.loadURL(path)` load same-origin HTTP JSON. Cross-origin URLs and non-HTTP schemes are rejected. Serving external JSON requires HTTP; opening the HTML as a local file supports local file selection instead.

Dynamic documents pass schema and semantic validation before replacing the active session. Invalid input leaves the current artifact intact and shows an error. Switching destroys the old session's keyboard/hash listeners and starts an isolated session keyed by the new `meta.id`. Use distinct ids across unrelated projects.

The microkernel provides `define(name, factory)`, `create(name, context)`, `mount(data)` and `destroy()`. Scene, interface, validation, loader and each built-in visual are separately registered trusted modules. Registration is a developer extension point, not permission for a JSON document to execute code or load plugins. Adding a protocol capability still requires synchronized schema, Python/runtime validators, rendering and documentation updates.

The monorepo exposes these sources under `packages/`, and `workspace.json` lists `projects/*/project.json` configurations. A workspace build emits one shared player, one JSON per project and a `projects.json` index; embedded offline copies are optional. Player improvements apply to all projects on their next shared-player deployment or offline rebuild, without changing project JSON.
