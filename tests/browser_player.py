"""Browser checks: the local library of compendiums opened from disk and over HTTP, the domain map,
every step of every starter volume, shared glossary, links between volumes, carried-over progress,
a loose single file, invalid input, phone and dark mode.

  python3 tests/browser_player.py [screenshot-dir]
"""
import asyncio, copy, functools, http.server, json, shutil, subprocess, sys, tempfile, threading
from pathlib import Path
from playwright.async_api import async_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/interactive-explainer"
SHOTS = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(tempfile.mkdtemp())
SHOTS.mkdir(parents=True, exist_ok=True)
COMPS = {}
for mp in sorted((SKILL / "domains").glob("*/compendium.json")):
    m = json.loads(mp.read_text())
    COMPS[m["meta"]["id"]] = (m, {v["id"]: json.loads((mp.parent / f"{v['id']}.json").read_text()) for v in m["volumes"]})
VOLS = {vid: c for _, vols in COMPS.values() for vid, c in vols.items()}
FIXTURE = json.loads((ROOT / "tests/fixtures/bayes-theorem.json").read_text())
expect.set_options(timeout=10_000)
problems = []
lessons = lambda c: [l for m in c["modules"] for l in m["lessons"]]


def library(home, *args):
    return subprocess.run([sys.executable, str(SKILL / "scripts/library.py"), *args, "--home", str(home)], capture_output=True, text=True, check=False)


async def shot(page, name):
    await page.screenshot(path=str(SHOTS / f"{name}.png"), animations="disabled")


async def walk(page, vid, course):
    """Open a volume at its first lesson and press Next through every step; returns the number of steps seen."""
    await page.evaluate("([v, l]) => Explainer.openDomain(v, l)", [vid, lessons(course)[0]["id"]])
    await expect(page.locator(".brand b")).to_have_text(course["meta"]["title"])
    seen = 0
    for module in course["modules"]:
        for lesson in module["lessons"]:
            await expect(page.locator(".head h1")).to_have_text(lesson["title"])
            for i, step in enumerate(lesson["steps"]):
                where = f"{vid}/{lesson['id']}/{i + 1}"
                await expect(page.locator("#stepc h3")).to_have_text(step["title"])
                visual = step.get("visual")
                if visual:
                    assert await page.locator("#viz > *").count() == 1, f"{where}: empty visual"
                    box = await page.locator("#viz > *").bounding_box()
                    assert box and box["width"] > 50 and box["height"] > 20, f"{where}: collapsed visual"
                    if visual["type"] == "quiz":
                        await page.locator(f'#viz button[data-i="{visual["answer"]}"]').click()
                        await expect(page.locator(f'#viz button[data-i="{visual["answer"]}"]')).to_have_class("ok")
                    if visual["type"] == "calc":
                        for k in range(len(visual["outputs"])):
                            text = await page.locator(f"#co{k}").text_content()
                            assert text and "—" not in text and "NaN" not in text and "Infinity" not in text, f"{where}: output {k} = {text}"
                else:
                    assert await page.locator("#svg .node").count() == len(lesson["scene"]["nodes"]), where
                assert await page.locator("#see").count() == (1 if step.get("see") else 0), f"{where}: link button"
                seen += 1
                if lesson is not lessons(course)[-1] or i < len(lesson["steps"]) - 1:
                    await page.locator("#nx").click()
    return seen


async def main():
    tmp = Path(tempfile.mkdtemp())
    home = tmp / "explainer"
    assert library(home, "init").returncode == 0
    eco_meta, eco = COMPS["economics-finance"]
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        context = await browser.new_context(viewport={"width": 1360, "height": 900}, locale="zh-CN")
        page = await context.new_page()
        page.on("pageerror", lambda e: problems.append(f"pageerror: {e}"))
        page.on("console", lambda m: m.type == "error" and problems.append(f"console: {m.text}"))
        url = (home / "player.html").as_uri()

        # 1. home lists compendiums, not volumes; search reaches lesson titles; a compendium opens to its map
        await page.goto(url)
        await expect(page.locator(".libcard")).to_have_count(len(COMPS))
        await shot(page, "01-home")
        await page.locator("#libq").fill("久期")
        await expect(page.locator(".libcard")).to_have_count(1)
        await expect(page.locator(".libcard b")).to_have_text(eco_meta["meta"]["title"])
        await page.locator("#libq").fill("")
        await page.locator('[data-d="economics-finance"]').click()
        await expect(page.locator(".vol")).to_have_count(len(eco))
        await expect(page.locator(".chap .l")).to_have_count(sum(len(lessons(c)) for c in eco.values()))
        await expect(page.locator("#resume")).to_contain_text("开始")
        await expect(page.locator('.vol[data-vol="microeconomics"] .req')).to_contain_text("经济学原理")
        await shot(page, "02-map")
        await page.locator("#libq").fill("关税")
        await expect(page.locator(".vol")).to_have_count(1)
        await expect(page.locator(".chap .l")).to_have_count(1)
        await page.locator("#libq").fill("")
        print(f"check 1 ok: {len(COMPS)} compendiums on the home page; the map shows {len(eco)} volumes and every lesson; both searches filter")

        # 2. every step of every volume, through one player, without a reload
        total = 0
        for vid, course in VOLS.items():
            total += await walk(page, vid, course)
        want = sum(len(l["steps"]) for c in VOLS.values() for l in lessons(c))
        assert total == want, (total, want)
        print(f"check 2 ok: {total} steps across {len(VOLS)} volumes rendered, every quiz answered, every calc produced numbers")

        # 3. slider model recomputes
        await page.evaluate("Explainer.openDomain('markets-instruments', 'compound')")
        await page.evaluate("location.hash = '#/compound/5'")
        await expect(page.locator("#co1")).to_have_text("100.63万")
        await page.locator("#ci2").fill("10")
        await expect(page.locator("#co1")).to_have_text("21.59万")
        print("check 3 ok: dragging years 30 -> 10 changes compound value 100.63 -> 21.59")

        # 4. shared glossary, links between volumes, next volume, back to the map with ticks
        await page.evaluate("location.hash = '#/compound/3'")
        await page.locator("#stepc .g").first.click()
        await expect(page.locator("#gdef")).to_contain_text("复利")  # the term is defined once, in compendium.json
        await page.evaluate("Explainer.openDomain('microeconomics', 'perfect')")
        await expect(page.locator(".head h1")).to_have_text("完全竞争：只能接受价格的企业")
        await page.evaluate("location.hash = '#/perfect/6'")
        await expect(page.locator("#see")).to_contain_text("经济学原理 › 机会成本")
        await shot(page, "03-cross-link")
        await page.locator("#see").click()
        await expect(page.locator(".brand b")).to_have_text("经济学原理")
        await expect(page.locator(".head h1")).to_have_text("机会成本：每个选择都有代价")
        last = lessons(eco["econ-principles"])[-1]
        await page.evaluate(f"location.hash = '#/{last['id']}/{len(last['steps'])}'")
        await expect(page.locator("#nx")).to_contain_text("下一卷：微观经济学")
        await page.locator("#nx").click()
        await expect(page.locator(".brand b")).to_have_text("微观经济学")
        await page.locator("#homeBtn").click()
        await expect(page.locator(".vol")).to_have_count(len(eco))  # one step up is the map, not the library
        await expect(page.locator('.vol[data-vol="econ-principles"] .l.done')).to_have_count(len(lessons(eco["econ-principles"])))
        await expect(page.locator("#resume")).to_contain_text("继续")
        await shot(page, "04-map-progress")
        await page.locator("#up").click()
        await expect(page.locator(".libcard.last")).to_have_count(1)
        print("check 4 ok: shared glossary, a link into another volume, next-volume button, map with ticks, back to the library")

        # 5. progress from the earlier separate domains is carried into the volumes that took their lessons
        fresh = await browser.new_context(viewport={"width": 1360, "height": 900}, locale="zh-CN")
        old = await fresh.new_page()
        (home / "blank.html").write_text("<p>blank</p>")  # same origin as the player, so storage is shared
        await old.goto((home / "blank.html").as_uri())
        await old.evaluate("localStorage.setItem('explainer:finance', JSON.stringify({done: {compound: 1, 'bank-run': 1, capm: 1}}))")
        await old.goto(url)
        await old.locator('[data-d="economics-finance"]').click()
        for vid, lid in [("markets-instruments", "compound"), ("money-banking", "bank-run"), ("investing", "capm")]:
            await expect(old.locator(f'.l.done[data-v="{vid}"][data-l="{lid}"]')).to_have_count(1)
        await expect(old.locator(".l.done")).to_have_count(3)
        await fresh.close()
        print("check 5 ok: three lessons finished in the old finance domain show as done in their new volumes")

        # 6. a loose file is a compendium of one; a new compendium can be started; invalid input is reported and never listed
        mine = copy.deepcopy(FIXTURE); mine["meta"].update(id="my-notes", title="我的笔记", category=["我的", "笔记"])
        (tmp / "my-notes.json").write_text(json.dumps(mine, ensure_ascii=False))
        assert library(home, "add", str(tmp / "my-notes.json")).returncode == 0
        a, b = copy.deepcopy(FIXTURE), copy.deepcopy(FIXTURE)
        a["meta"].update(id="stats-one", title="统计一"); b["meta"].update(id="stats-two", title="统计二")
        for c in (a, b):
            (tmp / f"{c['meta']['id']}.json").write_text(json.dumps(c, ensure_ascii=False))
            r = library(home, "add", str(tmp / f"{c['meta']['id']}.json"), "--compendium", "statistics", "--title", "统计学")
            assert r.returncode == 0, r.stdout + r.stderr
        broken = copy.deepcopy(mine); broken["meta"]["id"] = "broken"; broken["modules"][0]["lessons"][0]["steps"][0]["visual"] = {"type": "hologram"}
        (home / "domains/broken.json").write_text(json.dumps(broken, ensure_ascii=False))
        dangling = copy.deepcopy(FIXTURE); dangling["meta"].update(id="stats-three", title="统计三")
        dangling["modules"][0]["lessons"][0]["steps"][0]["see"] = {"volume": "stats-one", "lesson": "no-such-lesson"}
        (home / "domains/statistics/stats-three.json").write_text(json.dumps(dangling, ensure_ascii=False))
        out = library(home, "sync").stdout
        assert "skipped broken.json" in out and "skipped statistics/stats-three.json" in out and "no lesson 'no-such-lesson'" in out, out
        await page.goto(url)
        await expect(page.locator(".libcard")).to_have_count(len(COMPS) + 2)
        assert await page.locator('[data-d="broken"]').count() == 0
        await page.locator('[data-d="statistics"]').click()
        await expect(page.locator(".vol")).to_have_count(2)
        await page.locator("#up").click()
        await page.locator('[data-d="my-notes"]').click()  # one volume: no map in between
        await expect(page.locator(".brand b")).to_have_text("我的笔记")
        await page.locator("#homeBtn").click()
        await expect(page.locator(".libcard")).to_have_count(len(COMPS) + 2)
        # a tampered generated file is refused by the player and the map survives
        (home / "domains/economics-finance/investing.js").write_text('Explainer.registerDomain("investing",{"meta":{"id":"investing"}});')
        await page.goto(url)
        await page.locator('[data-d="economics-finance"]').click()
        await page.locator('.l[data-v="investing"]').first.click()
        await expect(page.locator("#load-error")).to_be_visible()
        await expect(page.locator(".vol")).to_have_count(len(eco))
        library(home, "sync")
        print("check 6 ok: loose file opens directly, a new compendium has a map, invalid and dangling files are reported and hidden, tampered data rejected")

        # 7. phone and dark mode
        phone = await browser.new_context(viewport={"width": 390, "height": 844}, locale="zh-CN", color_scheme="dark")
        mobile = await phone.new_page()
        mobile.on("pageerror", lambda e: problems.append(f"pageerror(phone): {e}"))
        await mobile.goto(url)
        await expect(mobile.locator(".libcard")).to_have_count(len(COMPS) + 2)
        await mobile.locator('[data-d="computing"]').click()
        await expect(mobile.locator(".vol")).to_have_count(len(COMPS["computing"][1]))
        over = await mobile.evaluate("document.documentElement.scrollWidth - innerWidth")
        assert over <= 1, f"map is {over}px wider than the phone"
        await shot(mobile, "05-phone-map")
        await mobile.locator('.l[data-v="operations"][data-l="slo"]').click()
        await expect(mobile.locator(".head h1")).to_have_text("SLO 与错误预算")
        await mobile.locator("#themeBtn").click()
        for name, target in [("06-phone-calc", "slo/4"), ("07-phone-flow", "capacity/5"), ("08-phone-code", "oncall/3")]:
            await mobile.evaluate(f"location.hash = '#/{target}'")
            await expect(mobile.locator("#tcount")).to_contain_text(target.split("/")[1] + " ")
            over = await mobile.evaluate("document.documentElement.scrollWidth - innerWidth")
            assert over <= 1, f"{target}: page is {over}px wider than the phone"
            await mobile.screenshot(path=str(SHOTS / f"{name}.png"), animations="disabled", full_page=True)
        assert await mobile.evaluate("document.documentElement.dataset.theme") == "dark"
        print("check 7 ok: phone width has no horizontal overflow on the map or in a volume; dark theme applies")

        # 8. the same folder over HTTP, and a standalone embedded file
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(home))
        handler.log_message = lambda *a: None
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        web = await context.new_page()
        web.on("pageerror", lambda e: problems.append(f"pageerror(http): {e}"))
        await web.goto(f"http://127.0.0.1:{server.server_port}/player.html")
        await expect(web.locator(".libcard")).to_have_count(len(COMPS) + 2)
        await web.locator('[data-d="computing"]').click()
        await web.locator('.l[data-v="ai"][data-l="scaled-dot"]').click()
        await expect(web.locator(".head h1")).to_have_text("自注意力：每个词去看其他词")
        server.shutdown()
        subprocess.run([sys.executable, str(SKILL / "scripts/build.py"), str(ROOT / "tests/fixtures/bayes-theorem.json"), "-o", str(tmp / "one.html")], check=True, capture_output=True)
        await web.goto((tmp / "one.html").as_uri())
        await expect(web.locator(".brand b")).to_have_text("贝叶斯定理")
        assert await web.locator("#homeBtn").count() == 0 and await web.locator("#loadBtn").count() == 1
        print("check 8 ok: library works over HTTP; standalone single-file export still opens on its own")
        await browser.close()
    shutil.rmtree(tmp, ignore_errors=True)
    expected = [x for x in problems if "domains/index.js" in x or "ERR_FILE_NOT_FOUND" in x]  # the standalone file has no library
    real = [x for x in problems if x not in expected]
    if real:
        print("\n".join(real)); sys.exit(1)
    print("all browser checks passed; screenshots in", SHOTS)


asyncio.run(main())
