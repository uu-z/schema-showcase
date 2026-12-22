"""Browser checks: the local library opened from disk and over HTTP, every step of every starter domain,
interactive visuals, glossary, search, categories, invalid input, phone and dark mode.

  python3 tests/browser_player.py [screenshot-dir]
"""
import asyncio, copy, functools, http.server, json, shutil, subprocess, sys, tempfile, threading
from pathlib import Path
from playwright.async_api import async_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/interactive-explainer"
SHOTS = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(tempfile.mkdtemp())
SHOTS.mkdir(parents=True, exist_ok=True)
DOMAINS = {p.stem: json.loads(p.read_text()) for p in sorted((SKILL / "domains").glob("*.json"))}
expect.set_options(timeout=10_000)
problems = []


def library(home, *args):
    return subprocess.run([sys.executable, str(SKILL / "scripts/library.py"), *args, "--home", str(home)], capture_output=True, text=True, check=False)


async def shot(page, name):
    await page.screenshot(path=str(SHOTS / f"{name}.png"), animations="disabled")


async def walk(page, did, course):
    """Open a domain and press Next through every step; returns the number of steps seen."""
    await page.evaluate("id => Explainer.openDomain(id)", did)
    await expect(page.locator(".brand b")).to_have_text(course["meta"]["title"])
    await page.evaluate("location.hash = '#/%s/1'" % course["modules"][0]["lessons"][0]["id"])
    seen = 0
    for module in course["modules"]:
        for lesson in module["lessons"]:
            await expect(page.locator(".head h1")).to_have_text(lesson["title"])
            for i, step in enumerate(lesson["steps"]):
                await expect(page.locator("#stepc h3")).to_have_text(step["title"])
                visual = step.get("visual")
                if visual:
                    assert await page.locator("#viz > *").count() == 1, f"{did}/{lesson['id']}/{i + 1}: empty visual"
                    box = await page.locator("#viz > *").bounding_box()
                    assert box and box["width"] > 50 and box["height"] > 20, f"{did}/{lesson['id']}/{i + 1}: collapsed visual"
                    if visual["type"] == "quiz":
                        await page.locator(f'#viz button[data-i="{visual["answer"]}"]').click()
                        await expect(page.locator(f'#viz button[data-i="{visual["answer"]}"]')).to_have_class("ok")
                    if visual["type"] == "calc":
                        for k in range(len(visual["outputs"])):
                            text = await page.locator(f"#co{k}").text_content()
                            assert text and "—" not in text and "NaN" not in text, f"{did}/{lesson['id']}/{i + 1}: output {k} = {text}"
                else:
                    assert await page.locator("#svg .node").count() == len(lesson["scene"]["nodes"])
                seen += 1
                await page.locator("#nx").click()
    return seen


async def main():
    tmp = Path(tempfile.mkdtemp())
    home = tmp / "explainer"
    assert library(home, "init").returncode == 0
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        context = await browser.new_context(viewport={"width": 1360, "height": 840}, locale="zh-CN")
        page = await context.new_page()
        page.on("pageerror", lambda e: problems.append(f"pageerror: {e}"))
        page.on("console", lambda m: m.type == "error" and problems.append(f"console: {m.text}"))
        url = (home / "player.html").as_uri()

        # 1. library from disk: every domain listed, categories drill down, search finds
        await page.goto(url)
        await expect(page.locator(".libcard")).to_have_count(len(DOMAINS))
        tops = {c["meta"]["category"][0] for c in DOMAINS.values()}
        await expect(page.locator(".cats .chip")).to_have_count(len(tops))
        await shot(page, "01-library")
        await page.locator('.cats [data-cat="经济与金融"]').click()
        await expect(page.locator(".libcard")).to_have_count(sum(c["meta"]["category"][0] == "经济与金融" for c in DOMAINS.values()))
        await page.locator('.cats [data-cat="金融"]').click()
        await expect(page.locator(".libcard")).to_have_count(1)
        await shot(page, "02-category")
        await page.locator(".crumbs [data-up='0']").click()
        await page.locator("#libq").fill("贝叶斯")
        await expect(page.locator(".libcard")).to_have_count(1)
        await page.locator("#libq").fill("")
        await expect(page.locator(".libcard")).to_have_count(len(DOMAINS))
        print(f"check 1 ok: {len(DOMAINS)} domains listed from disk, {len(tops)} top categories, drill-down and search work")

        # 2. every step of every domain, through one player, without a reload
        total = 0
        for did, course in DOMAINS.items():
            total += await walk(page, did, course)
        want = sum(len(l["steps"]) for c in DOMAINS.values() for m in c["modules"] for l in m["lessons"])
        assert total == want, (total, want)
        print(f"check 2 ok: {total} steps across {len(DOMAINS)} domains rendered, every quiz answered, every calc produced numbers")

        # 3. slider model recomputes
        await page.evaluate("Explainer.openDomain('finance')")
        await page.evaluate("location.hash = '#/compound/5'")
        await expect(page.locator("#co1")).to_have_text("100.63万")
        await page.locator("#ci2").fill("10")
        await expect(page.locator("#co1")).to_have_text("21.59万")
        await expect(page.locator("#cc svg polyline")).to_have_count(1)
        await shot(page, "03-calc")
        print("check 3 ok: dragging years 30 -> 10 changes compound value 100.63 -> 21.59 and redraws the curve")

        # 4. glossary, lesson search, resume, home
        await page.evaluate("location.hash = '#/compound/3'")
        await page.locator("#stepc .g").first.click()
        await expect(page.locator("#gdef")).to_contain_text("复利")
        await page.locator("#q").fill("久期")
        await page.locator("#tree .hits button").first.click()
        await expect(page.locator(".head h1")).to_have_text("久期：对利率有多敏感")
        await shot(page, "04-search-glossary")
        for name, target in [("05-table", "statements/2"), ("06-flow", "crisis-2008/5"), ("07-timeline", "crisis-2008/6"), ("08-payoff", "options/3"), ("09-scene", "bank-run/6"), ("10-formula", "mortgage/2")]:
            await page.evaluate(f"location.hash = '#/{target}'")
            await page.wait_for_timeout(200)
            await shot(page, name)
        await page.locator("#homeBtn").click()
        await expect(page.locator(".libcard.last")).to_have_count(1)
        await page.locator(".libcard.last").click()
        await expect(page.locator(".head h1")).to_have_text("房贷：两种还法")  # resumes where the reader was
        print("check 4 ok: glossary popup, lesson search, home, and resume at the last step")

        # 5. invalid file is skipped, a new domain appears, both after a sync and a reload
        mine = copy.deepcopy(DOMAINS["bayes-theorem"]); mine["meta"].update(id="my-notes", title="我的笔记", category=["我的", "笔记"])
        (tmp / "mine.json").write_text(json.dumps(mine, ensure_ascii=False))
        assert library(home, "add", str(tmp / "mine.json")).returncode == 0
        broken = copy.deepcopy(mine); broken["meta"]["id"] = "broken"; broken["modules"][0]["lessons"][0]["steps"][0]["visual"] = {"type": "hologram"}
        (home / "domains/broken.json").write_text(json.dumps(broken, ensure_ascii=False))
        assert "skipped broken.json" in library(home, "sync").stdout
        await page.goto(url)
        await expect(page.locator(".libcard")).to_have_count(len(DOMAINS) + 1)
        assert await page.locator('[data-d="broken"]').count() == 0
        await page.locator('[data-d="my-notes"]').click()
        await expect(page.locator(".brand b")).to_have_text("我的笔记")
        # a tampered generated file is refused by the player and the current view survives
        (home / "domains/finance.js").write_text('Explainer.registerDomain("finance",{"meta":{"id":"finance"}});')
        await page.locator("#homeBtn").click()
        await page.locator('[data-d="finance"]').click()
        await expect(page.locator("#load-error")).to_be_visible()
        await expect(page.locator(".libcard")).to_have_count(len(DOMAINS) + 1)
        library(home, "sync")
        print("check 5 ok: added domain appears, invalid file never listed, tampered data rejected with the library intact")

        # 6. phone and dark mode
        phone = await browser.new_context(viewport={"width": 390, "height": 844}, locale="zh-CN", color_scheme="dark")
        mobile = await phone.new_page()
        mobile.on("pageerror", lambda e: problems.append(f"pageerror(phone): {e}"))
        await mobile.goto(url)
        await expect(mobile.locator(".libcard")).to_have_count(len(DOMAINS) + 1)
        await shot(mobile, "11-phone-library")
        await mobile.evaluate("Explainer.openDomain('finance')")
        await mobile.locator("#themeBtn").click()
        for name, target in [("12-phone-calc", "mortgage/5"), ("13-phone-table", "statements/2"), ("14-phone-flow", "crisis-2008/2")]:
            await mobile.evaluate(f"location.hash = '#/{target}'")
            await mobile.wait_for_timeout(200)
            over = await mobile.evaluate("document.documentElement.scrollWidth - innerWidth")
            assert over <= 1, f"{target}: page is {over}px wider than the phone"
            await mobile.screenshot(path=str(SHOTS / f"{name}.png"), animations="disabled", full_page=True)
        assert await mobile.evaluate("document.documentElement.dataset.theme") == "dark"
        print("check 6 ok: phone width has no horizontal overflow; dark theme applies")

        # 7. the same folder over HTTP, and a standalone embedded file
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(home))
        handler.log_message = lambda *a: None
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        web = await context.new_page()
        web.on("pageerror", lambda e: problems.append(f"pageerror(http): {e}"))
        await web.goto(f"http://127.0.0.1:{server.server_port}/player.html")
        await expect(web.locator(".libcard")).to_have_count(len(DOMAINS) + 1)
        await web.locator('[data-d="silk-road"]').click()
        await expect(web.locator(".brand b")).to_have_text("丝绸之路")
        server.shutdown()
        subprocess.run([sys.executable, str(SKILL / "scripts/build.py"), str(SKILL / "domains/bayes-theorem.json"), "-o", str(tmp / "one.html")], check=True, capture_output=True)
        await web.goto((tmp / "one.html").as_uri())
        await expect(web.locator(".brand b")).to_have_text("贝叶斯定理")
        assert await web.locator("#homeBtn").count() == 0 and await web.locator("#loadBtn").count() == 1
        print("check 7 ok: library works over HTTP; standalone single-file export still opens on its own")
        await browser.close()
    shutil.rmtree(tmp, ignore_errors=True)
    expected = [x for x in problems if "domains/index.js" in x or "ERR_FILE_NOT_FOUND" in x]  # the standalone file has no library
    real = [x for x in problems if x not in expected]
    if real:
        print("\n".join(real)); sys.exit(1)
    print("all browser checks passed; screenshots in", SHOTS)


asyncio.run(main())
