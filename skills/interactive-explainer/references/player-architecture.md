# Single-HTML microkernel

## Packages and projects

The repository is a dependency-free monorepo. `packages/protocol`, `packages/compiler` and `packages/player` expose canonical files inside the installable skill through symlinks. The skill remains self-contained when copied outside the repository; it never relies on those monorepo aliases. `projects/` holds project configurations referencing content, not forks of the player.

`workspace.json` lists project configuration paths. Each project has a unique `id` and a `source` path to a compendium folder (`compendium.json` plus volume JSON files) whose `meta.id` equals the project id. The workspace build copies every compendium into one library folder and runs `library.py sync --strict`, so one invalid volume fails the build before anything is published.

## Runtime modules

```text
kernel — registration, validated mount, disposal
  ├─ validation — injected schema + semantic checks
  ├─ loader — embedded data, local files, same-origin HTTP
  ├─ ui — navigation, state, presentation shell
  ├─ scene — isometric geometry and animation
  ├─ library — compendium index, domain map, on-demand volumes, progress carry-over
  └─ visual:* — cards, bars, code, chart, table, formula, calc, timeline, flow, quote, quiz
```

`build.py` bundles trusted JavaScript modules into the generic HTML shell. No external module requests or runtime dependencies are needed. `Explainer.define(name, factory)` rejects duplicate registrations; `create(name, context)` resolves a module or fails explicitly. The UI resolves scene and visual modules rather than knowing a project's subject. JSON cannot register executable plugins.

## Dynamic delivery

Build the generic base once:

```bash
python3 "$SKILL_ROOT/scripts/build.py" --player -o "$WORK/player.html"
```

Open it and choose a local JSON file. It works offline and switching files does not require rebuilding the player. Runtime validation occurs before replacing the active session; invalid input shows an error and keeps the current document. Keyboard/hash listeners are removed when a session is replaced, and completion is stored under that document's `meta.id`.

When served over HTTP, `player.html?course=networking/course.json` loads same-origin JSON. `Explainer.loadURL('networking/course.json')` offers the same loading path to trusted integration code and returns a Promise. Fetching uses no credentials. Cross-origin URLs are deliberately unsupported; local file mode uses file selection, not `fetch(file://...)`.

For an embedded offline artifact, retain the existing command with a course input and `-o`. The same compiled player is used in both modes. A repository workspace build is:

```bash
python3 scripts/build_workspace.py --out /tmp/knowledge-output
```

Changing the shared player updates every project that uses that deployed base. Previously downloaded embedded HTML must be rebuilt to receive updates; it cannot update itself offline.

## Iteration boundary

Keep content in JSON, rendering in registered modules, and lifecycle in the kernel. Change the schema only for a genuinely reusable expression need, keep version-1 compatibility, synchronize both validators and documentation, and rebuild fixtures after player changes. Module separation is an extension boundary, not an unrestricted third-party plugin marketplace.
## Local library and modules added for it

`library` owns the domain index, category browsing, search and on-demand loading (`Explainer.registerIndex`, `Explainer.registerDomain`, `Explainer.openDomain`, `Explainer.home`). `expr` is the only evaluator for `calc`; `plot` draws the plane shared by `chart` and `calc`. A visual module returns either an HTML string or `{html, mount(el)}` when it needs event handlers, so interactive visuals stay inside their own module. New visual types are added as `visual:<type>` modules and listed in `build.py`; `ui` needs no change.
