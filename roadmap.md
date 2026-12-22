# Roadmap

- [x] Position the project as a reusable knowledge foundation, with courses as compatibility fixtures.
- [x] Document source handling, fidelity, representation selection, validation and delivery in the installable translator.
- [x] Monorepo: shared protocol/compiler/player packages and multiple project configurations.
- [x] Microkernel: isolate player modules, bundle them into one reusable HTML, and support validated dynamic JSON loading.
- [x] Verify fresh local installation, unchanged-player compilation, dynamic switching and cross-domain playback: 8 regression tests and 83 browser steps passed, plus offline/HTTP loading, invalid input, mobile/dark mode and credential isolation.
- [ ] Public installation verification: needs the real public repository URL; then replace `<owner>/<repo>` and test registry installation.
- [x] Local domain library: `~/explainer/` folder, `library.py init/add/sync`, player auto-loads the domain list and switches domains.
- [x] Kernel upgrades driven by examples: table, formula, calc, timeline, flow, chart axes, glossary, sources, search.
- [x] Flagship finance course and ten further domain examples (since regrouped into compendiums).
- [x] Library categories: nested category tree and search in the library home, so a very large number of domains stays findable.
- [x] Lovable preview: show the whole library (all domains, categories) in the project preview.
- [x] Domain compendiums: the library unit is one compendium per domain (map file, volumes, shared glossary, links between volumes, carried-over progress); the home page lists compendiums and each opens to a domain map.
- [x] 经济与金融 compendium: 9 volumes, 97 lessons, 690 steps; earlier finance, economics and financial-statements lessons re-cut into volumes without rewriting.
- [x] 计算机基础 compendium: 4 volumes, 30 lessons, 205 steps. The six small standalone pieces left the library and are compiler fixtures in `tests/fixtures/`.

