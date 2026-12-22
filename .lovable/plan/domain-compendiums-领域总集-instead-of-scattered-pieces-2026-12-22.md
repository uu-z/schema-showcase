# Domain compendiums (领域总集) instead of scattered pieces

## What changes

Today the library holds 13 separate items, and 11 of them are tiny (7 to 19 steps). The unit of the library becomes the **compendium**: one complete, structured body of knowledge for a whole domain. Small pieces stop being library items; they become chapters inside a compendium or leave the library.

## What you will see

- The home page shows a handful of compendiums, not a wall of small cards. Each card shows the domain, number of volumes, lessons and your progress.
- Opening a compendium shows its **domain map**: every volume and chapter of the domain on one page, in a recommended reading order, with what is done and what is next.
- Inside a compendium everything is shared: one glossary, one search, one progress record, and cross-links between volumes ("see 债券 › 久期").
- One control returns to the map, one returns to the home page. Nothing else is added.

## The compendiums to ship

| Compendium | Volumes | Size |
|---|---|---|
| 经济与金融 (flagship, complete) | 1 经济学原理 · 2 微观经济学 · 3 宏观经济学 · 4 货币与银行 · 5 金融市场与工具 · 6 公司金融与会计 · 7 投资与组合 · 8 国际经济与金融 · 9 个人理财 | about 9 volumes, 110 lessons, 800 steps |
| 计算机基础 (second, proves it is not finance-specific) | 1 网络 · 2 软件工程与 Git · 3 运维与事故 · 4 人工智能 | about 4 volumes, 30 lessons, 220 steps |

The existing 金融 course (220 steps), 经济学入门 and 如何读财报 are re-cut into the right volumes of 经济与金融 rather than rewritten. 从网址到页面, Git, 事故复盘 and Transformer become the starting chapters of 计算机基础 and are extended.

Leaving the library: 贝叶斯, 免疫系统, 丝绸之路, 劳动合同, 入职 SOP, 咖啡机. They stay in the repository only as small test inputs for the compiler, not as shipped content.

Content is written from standard textbook knowledge; numbers are demo figures and are marked as such.

## How the local folder works

```text
~/explainer/
  player.html
  domains/
    经济与金融/
      compendium.json      the map: volumes, order, shared glossary
      01-经济学原理.json     one volume each
      02-微观经济学.json
      ...
    计算机基础/
      compendium.json
      ...
```

- A folder with a `compendium.json` is one compendium. Its volumes load only when opened, so a compendium can grow very large without slowing the page.
- Compiling new material adds or extends a volume inside a compendium; the skill asks nothing extra and picks the compendium from the material's domain, creating one if none fits.
- A single JSON dropped in without a compendium still works: it shows as a one-volume compendium.

## Build order

1. Protocol and base: the compendium map file, the map page, shared glossary, search and progress, cross-volume links, lazy volume loading.
2. Re-cut existing finance and economics content into volumes; confirm nothing is lost.
3. Write the missing 经济与金融 volumes until the domain is complete.
4. Build 计算机基础 from the four existing pieces plus extensions.
5. Remove the six small items from the library, update the docs and the preview, and check every step in a browser on desktop and phone.

## Technical details

- New `assets/compendium.schema.json` (version 1): `meta` (id, title, category, summary), `volumes[]` (id, file, title, summary, `requires[]` for reading order), shared `glossary`, `sources`.
- Volume files stay ordinary course JSON under the existing course schema; one new optional step field `see: {volume, lesson}` for cross-links. Protocol version stays 1.
- `library.py`: detect compendium folders, validate the map and each volume, check cross-links and `requires` resolve and have no cycles, check glossary terms are unique across volumes, emit `index.js` at compendium level and one `.js` per volume. New `add --compendium <id>`; without it the compendium is chosen from `meta.category`.
- Player: new `compendium.js` module (map page, volume loader, merged glossary and search index built from per-volume summaries in the index, so search works before volumes load); `library.js` lists compendiums; progress keyed by compendium + volume, with migration of existing saved progress.
- Same rules mirrored in `validation.js`, `build.py`, SKILL.md, SPEC.md and the compilation contract.
- Tests: unit tests for the new rules; the browser run walks every step of both compendiums, the map page, cross-links, a loose single file, and phone width.
- `projects/` and `workspace.json` regroup to one entry per compendium.
