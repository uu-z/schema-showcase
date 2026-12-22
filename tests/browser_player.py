"""Optional browser proof. Requires Python Playwright + Chromium; writes only to /tmp."""
import asyncio
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import tempfile
from threading import Thread

from playwright.async_api import async_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
SHOTS = Path("/tmp/browser/foundation/screenshots")
SHOTS.mkdir(parents=True, exist_ok=True)
expect.set_options(timeout=15000)


async def choose(page, path, initial=False):
    button = page.get_by_role("button", name="加载 JSON / Load JSON" if initial else "加载 JSON", exact=True)
    async with page.expect_file_chooser() as picker:
        await button.click()
    await (await picker.value).set_files(str(path))


async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(viewport={"width": 1280, "height": 1800})
        page = await context.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        try:
            await page.goto((ROOT / "examples/player.html").as_uri(), wait_until="domcontentloaded")
            await expect(page.get_by_role("button", name="加载 JSON / Load JSON", exact=True)).to_be_visible()
            await choose(page, ROOT / "examples/economics-101.course.json", initial=True)
            await expect(page.locator(".brand b")).to_have_text("经济学入门")
            await page.screenshot(path=str(SHOTS / "economics.png"), animations="disabled")
            print("check 1 ok: one generic HTML loads economics locally offline")

            with tempfile.TemporaryDirectory() as tmp:
                invalid = Path(tmp) / "invalid.json"
                data = json.loads((ROOT / "examples/url-to-page.course.json").read_text())
                data["subjectSpecificCode"] = "not allowed"
                invalid.write_text(json.dumps(data))
                await choose(page, invalid)
                await expect(page.get_by_role("alert")).to_contain_text("unknown property")
                await expect(page.locator(".brand b")).to_have_text("经济学入门")
                print("check 2 ok: invalid dynamic input keeps the active project")

            await choose(page, ROOT / "examples/url-to-page.course.json")
            data = json.loads((ROOT / "examples/url-to-page.course.json").read_text())
            await expect(page.locator(".brand b")).to_have_text(data["meta"]["title"])
            await expect(page.get_by_role("alert")).to_have_count(0)
            await page.keyboard.press("ArrowRight")
            await expect(page.locator("#stepc h3")).to_have_text(data["modules"][0]["lessons"][0]["steps"][1]["title"])
            await page.screenshot(path=str(SHOTS / "networking.png"), animations="disabled")
            print("check 3 ok: project switching removes old keyboard handlers")

            count = 0
            for source in sorted((ROOT / "examples").glob("*.course.json")):
                data = json.loads(source.read_text())
                await choose(page, source)
                await expect(page.locator(".brand b")).to_have_text(data["meta"]["title"])
                for module in data["modules"]:
                    for lesson in module["lessons"]:
                        for step in lesson["steps"]:
                            await expect(page.locator("#stepc h3")).to_have_text(step["title"])
                            if "visual" in step:
                                await expect(page.locator("#viz")).not_to_be_empty()
                                if step["visual"]["type"] == "quiz":
                                    answer = step["visual"]["answer"]
                                    await page.locator("#viz button").nth(answer).click()
                                    await expect(page.locator("#viz p")).to_contain_text("答对了")
                            else:
                                await expect(page.locator("#svg .node").first).to_be_attached()
                            count += 1
                            await page.locator("#nx").click()
            print(f"check 4 ok: {count} cross-domain steps and quizzes render through unchanged modules")

            await page.set_viewport_size({"width": 390, "height": 844})
            await page.get_by_role("button", name="切换主题", exact=True).click()
            await expect(page.locator("html")).to_have_attribute("data-theme", "dark")
            await expect(page.locator("#side")).not_to_have_class("side open")
            await page.screenshot(path=str(SHOTS / "phone-dark.png"), animations="disabled")
            print("check 5 ok: dynamic base remains usable on phone and in dark mode")

            class Handler(SimpleHTTPRequestHandler):
                cookies = []

                def do_GET(self):
                    if self.path.split("?", 1)[0].endswith(".json"):
                        self.cookies.append(self.headers.get("Cookie"))
                    super().do_GET()

                def log_message(self, *args):
                    pass

            server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Handler, directory=str(ROOT / "examples")))
            thread = Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                url = f"http://127.0.0.1:{server.server_port}"
                await context.add_cookies([{"name": "test-private", "value": "test-only", "url": url}])
                await page.goto(url + "/player.html?course=economics-101.course.json", wait_until="domcontentloaded")
                await expect(page.locator(".brand b")).to_have_text("经济学入门")
                await page.evaluate("Explainer.loadURL('url-to-page.course.json')")
                await expect(page.locator(".brand b")).to_have_text(json.loads((ROOT / "examples/url-to-page.course.json").read_text())["meta"]["title"])
                rejected = await page.evaluate("Explainer.loadURL('https://example.org/course.json').then(()=>false,()=>true)")
                assert rejected, "cross-origin JSON should be rejected"
                assert Handler.cookies == [None, None], Handler.cookies
                print("check 6 ok: same-origin URL loading works, omits credentials and rejects cross-origin JSON")
            finally:
                server.shutdown()
                server.server_close()
                thread.join()
            assert not errors, errors
        except Exception:
            print("FAILED at", page.url)
            print(await page.locator("body").aria_snapshot())
            await page.screenshot(path=str(SHOTS / "failure.png"))
            raise
        finally:
            await browser.close()


asyncio.run(main())