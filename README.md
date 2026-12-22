# Interactive Explainer

**Compile anything into interactive knowledge.** 把任何内容编译成可以一步步点着看的交互式图解。

Give an AI agent an article, a PDF, a transcript, a codebase or just a topic. It compiles the content into a small JSON document, and a fixed HTML page presents it as a click-through course: a lesson sidebar, an animated isometric diagram, a step timeline and narration. The result is one self-contained HTML file that works offline.

Three parts:

| Part | What it is | File |
| --- | --- | --- |
| **Protocol** | A JSON format for step-by-step knowledge: course > modules > lessons > steps, each step telling a diagram what to show | [`course.schema.json`](skills/interactive-explainer/assets/course.schema.json), [SPEC.md](SPEC.md) |
| **Player** | One HTML template that renders any valid course. No dependencies, no build | [`template.html`](skills/interactive-explainer/assets/template.html) |
| **Translator** | An agent skill that turns source material into a valid course and builds the page | [`SKILL.md`](skills/interactive-explainer/SKILL.md), [`build.py`](skills/interactive-explainer/scripts/build.py) |

Because the player is fixed and all variation lives in the JSON, courses stay consistent, can be checked by a machine, and can be re-rendered later by a better player.

## Examples

Download and open in a browser:

- [`examples/economics-101.html`](examples/economics-101.html): 经济学入门, 8 lessons, 64 steps ([source](examples/economics-101.course.json))
- [`examples/url-to-page.html`](examples/url-to-page.html): 从网址到页面, 3 lessons ([source](examples/url-to-page.course.json))

## Install the skill

The skill is the folder `skills/interactive-explainer`. It follows the open Agent Skills layout (a `SKILL.md` plus assets and scripts), so any agent that supports skills can use it.

With the `skills` CLI:

```bash
npx skills add <owner>/<repo>
```

By hand, copy the folder into your agent's skills directory, for example for Claude Code:

```bash
git clone https://github.com/<owner>/<repo>
cp -r <repo>/skills/interactive-explainer ~/.claude/skills/
```

Then ask your agent: "Turn this article into an interactive explainer" or "把这篇文章做成交互式图解".

## Use it without an agent

Write or edit a course JSON yourself, then build it. Python 3, standard library only:

```bash
python3 skills/interactive-explainer/scripts/build.py my.course.json -o my.html
python3 skills/interactive-explainer/scripts/build.py my.course.json --check   # validate only
```

The build validates first and reports every problem with its path, for example
`modules[0].lessons[1].steps[3].focus: 'api' is not a node of this scene`.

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
