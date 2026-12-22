# Authoring scripts

Python scripts that generated the volumes added to the starter compendiums (computed numbers, shared helpers in `dsl.py`). `put(compendium, volume, modules, ...)` writes or extends `skills/interactive-explainer/domains/<compendium>/<volume>.json`: modules are replaced by id, new ones are appended. The JSON files are the source of truth; the lessons that came from the earlier separate domains exist only there.

Run from this folder, then rebuild the preview library:

```bash
python3 v_micro.py && python3 v_macro.py && python3 v_money_intl.py && python3 v_fin_more.py && python3 v_comp1.py && python3 v_comp2.py
python3 ../../scripts/build_workspace.py --out ../../public/library
```
