# Project rules

- This repository is an installable agent skill, not an app. The only copy of the skill is `skills/interactive-explainer/`; `.agents/skills/interactive-explainer` is a symlink to it. Why: one source of truth for public installs and for Lovable.
- All per-course variation lives in the course JSON; `template.html` stays generic. Why: any valid course must render in any copy of the player.
- A change to the course format updates `course.schema.json`, `template.html`, `build.py`, `SKILL.md` and `SPEC.md` together, and stays backward compatible within protocol version 1. Why: published courses must keep building.
- After changing the template or schema, rebuild everything in `examples/` with `build.py`. Why: the examples are the visible proof the player works.
- Use a dependency-free monorepo: `packages/` exposes canonical skill protocol/compiler/player sources, `projects/` contains only project configurations and content references, and the registered player modules bundle into one HTML with validated dynamic JSON loading. Why: multiple projects must share an independently evolving microkernel without duplicated sources or subject-specific player edits.
