# 经济学入门: an interactive explainer

Compile an introductory economics course into the explainer format and deliver it as one offline HTML page, in Chinese, in the same style as the demo.

## What you get

- `economics-101.html`: the click-through course, saved to Files.
- `economics-101.course.json`: its source, so it can be edited and rebuilt.

## Course outline

4 chapters, 8 lessons, 6 to 8 steps each, every lesson ending with a one-question quiz.

| Chapter | Lesson | Main picture |
| --- | --- | --- |
| 1. 稀缺与选择 | 机会成本: 每个选择都有代价 | A person choosing between two paths, the price of the one not taken |
| | 比较优势: 为什么要交易 | Two producers, goods moving between them, both ending up with more |
| 2. 市场如何运转 | 供给与需求: 价格是怎么定的 | Buyers, sellers and a market, plus supply and demand curves crossing |
| | 价格管制: 好心办坏事 | A rent ceiling, tenants queuing, landlords leaving, the shortage on the curves |
| 3. 钱与银行 | 银行如何"创造"钱 | A deposit going in, loans going out, the same money counted again |
| | 通货膨胀: 钱为什么变薄 | More money chasing the same goods, prices climbing |
| 4. 整体经济 | 经济循环与 GDP | Households, firms, government and banks, money flowing in a loop |
| | 央行与利率 | The central bank raising and lowering rates, borrowing and spending reacting |

## Steps

1. Add a curve chart to the presentation page. Economics needs supply and demand curves, and the page currently has only bars, cards, code, quotes and quizzes. The new chart draws 1 to 3 labelled lines, marks a point such as the equilibrium, and can shade a gap such as a shortage. The content format, the checker and the skill instructions are updated to match.
2. Write the course content for the 8 lessons above.
3. Build the page and fix everything the checker reports.
4. Step through every lesson in a browser, on desktop and phone sizes, in light and dark mode, and fix any diagram that is crowded or unclear.
5. Save both files to Files.

## Content rules

- Written from standard introductory economics, since there is no source document. Examples use small made-up scenarios (a bakery, a flat to rent, 100 元 deposited) and are labelled as examples.
- No real-world statistics are quoted, so nothing in it can be an invented figure.
- Plain language, no formulas beyond simple arithmetic.

## Technical details

- New visual type `chart` in `assets/course.schema.json`: `lines` (label, color, points as x/y pairs in a 0 to 100 range), optional `xLabel`, `yLabel`, `points` (labelled markers) and `band` (shaded span between two x or y values). Rendered as SVG in `assets/template.html`, with a matching branch in `scripts/build.py`.
- The skill at `.agents/skills/interactive-explainer` is updated and re-applied so later courses can use the chart too.
- Course id `economics-101`; reader progress is stored in the browser under that id.

## Optional ideas

- A fifth chapter on international trade and exchange rates.
- An English version built from the same structure.
