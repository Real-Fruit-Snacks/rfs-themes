"""Check how the gallery opens previews when the connection is slow or fails, and what it weighs."""
from functools import partial
import gzip
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import re
from threading import Thread
import unittest

from playwright.sync_api import expect, sync_playwright

DOCS = Path(__file__).resolve().parents[1] / "docs"
expect.set_options(timeout=20_000)  # A busy computer can take a while.

# What the gallery may load before the visitor does anything, with text compressed as GitHub Pages
# sends it. It is 242 KiB in 14 requests. Raise a limit only for something the first view needs.
FIRST_VIEW_KIB = 270
FIRST_VIEW_REQUESTS = 17


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


class Server(ThreadingHTTPServer):
    request_queue_size = 64  # Windows refuses connections beyond the default of 5.


class GalleryTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = Server(("127.0.0.1", 0), partial(Quiet, directory=DOCS))
        Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.addClassCleanup(cls.server.shutdown)
        cls.url = f"http://127.0.0.1:{cls.server.server_port}/"
        playwright = sync_playwright().start()
        cls.addClassCleanup(playwright.stop)
        cls.browser = playwright.chromium.launch()
        cls.addClassCleanup(cls.browser.close)

    def setUp(self):
        self.page = self.browser.new_page()
        self.addCleanup(self.page.close)
        self.page.set_default_timeout(20_000)
        self.refused = []
        self.page.on("requestfailed", lambda request: self.refused.append(request.url)
                     if "/assets/catalog" not in request.url else None)
        self.addCleanup(lambda: self.assertEqual(self.refused, []))
        self.answers = {"catalog.json": "pass", "catalog-index.json": "pass"}
        self.held = {name: [] for name in self.answers}
        for name in self.answers:
            self.page.route(f"**/assets/{name}*", partial(self.answer, name))
        self.dialog = self.page.locator("#detail")
        self.error = self.page.locator("#listing-error")
        self.cards = self.page.locator("#apps-grid a")
        self.bar = self.page.locator("#loading")
        self.status = self.page.locator("#loading-status")

    def answer(self, name, route):
        """Pass a request on, fail it, or keep it until release()."""
        if self.answers[name] == "hold":
            self.held[name].append(route)
        elif self.answers[name] == "fail":
            route.abort()
        else:
            route.continue_()

    def release(self, name):
        self.answers[name] = "pass"
        while self.held[name]:
            self.held[name].pop(0).continue_()

    def start(self, address=""):
        self.page.goto(self.url + address)
        expect(self.cards.first).to_be_visible()

    def expect_open(self, card):
        expect(self.dialog).to_be_visible()
        slug = self.cards.nth(card).get_attribute("href").split("app=")[1].split("&")[0]
        self.assertIn(f"#app={slug}&", self.page.url)
        self.assertEqual(self.page.locator("#app-select").input_value(), slug)
        self.assertGreater(self.page.locator("#steps li").count(), 0)

    def close(self):
        self.page.locator("#close").click()
        expect(self.dialog).to_be_hidden()
        # A second preview would open a moment after this one closes.
        self.page.wait_for_timeout(300)
        expect(self.dialog).to_be_hidden()

    def for_each_change(self, check):
        """Start from a fresh page with a slow preview, once for each way to rebuild the cards."""
        for name, change in {
            "next page": lambda: self.page.locator("#next").click(),
            "search": lambda: self.page.locator("#app-search").fill("json"),
            "category": lambda: (self.page.locator("#category").focus(),
                                 self.page.locator("#category").select_option(index=2)),
            "theme": lambda: self.page.locator("#gallery-theme button").nth(1).click(),
        }.items():
            with self.subTest(name):
                self.answers["catalog.json"] = "hold"
                self.start()
                self.cards.first.click()
                expect(self.bar).to_be_visible()
                check(change)

    def fail_to_open(self, card):
        self.answers["catalog.json"] = "fail"
        self.cards.nth(card).click()
        expect(self.error).to_be_visible()

    def test_first_view_stays_light(self):
        for width in (412, 1350):
            with self.subTest(width=width):
                page = self.browser.new_page(viewport={"width": width, "height": 900})
                self.addCleanup(page.close)
                responses = []
                page.on("response", lambda response, seen=responses: seen.append(response))
                page.goto(self.url, wait_until="networkidle")
                size = 0
                for response in responses:
                    body = response.body()
                    text = re.match(r"text/|application/(javascript|json|manifest)|image/svg", response.headers["content-type"])
                    size += len(gzip.compress(body, 6) if text else body)
                print(f"First view at {width} px: {size / 1024:.0f} KiB in {len(responses)} requests")
                self.assertLessEqual(size / 1024, FIRST_VIEW_KIB)
                self.assertLessEqual(len(responses), FIRST_VIEW_REQUESTS)

    def test_previews_open_one_after_another(self):
        self.start()
        for card in (0, 1):
            self.cards.nth(card).click()
            self.expect_open(card)
            self.close()
        self.assertNotIn("#app=", self.page.url)

    def test_closing_twice_at_once_stays_in_the_gallery(self):
        self.page.goto(self.url + "assets/catalog-index.json")  # The page a visitor came from.
        for twice in ("click(); close.click()", "click(); close.closest('dialog').dispatchEvent(new Event('cancel'))"):
            with self.subTest(twice):
                self.start()
                # The second round shows that Close still works after the first.
                for card in (0, 1):
                    self.cards.nth(card).click()
                    self.expect_open(card)
                    self.page.evaluate(f"const close = document.querySelector('#close'); close.{twice}")
                    expect(self.dialog).to_be_hidden()
                    self.page.wait_for_timeout(300)
                    self.assertEqual(self.page.url.split("#")[0], self.url)

    def test_try_again_opens_the_failed_preview(self):
        self.start()
        self.fail_to_open(1)
        self.answers["catalog.json"] = "pass"
        self.page.locator("#reload").click()
        self.expect_open(1)
        expect(self.error).to_be_hidden()
        self.close()

    def test_try_again_while_another_preview_loads(self):
        self.start()
        self.fail_to_open(0)
        self.answers.update({"catalog.json": "hold", "catalog-index.json": "hold"})
        self.cards.nth(1).click()
        self.page.locator("#reload").click()
        # The preview arrives first, then the theme list if it was requested again.
        self.release("catalog.json")
        self.expect_open(1)
        self.release("catalog-index.json")
        self.page.wait_for_timeout(300)
        self.close()
        for card in (2, 0):
            self.cards.nth(card).click()
            self.expect_open(card)
            self.close()

    def test_closing_a_preview_does_not_open_a_failed_one(self):
        self.start()
        self.fail_to_open(0)
        self.answers["catalog.json"] = "pass"
        self.cards.nth(1).click()
        self.expect_open(1)
        self.close()
        self.assertNotIn("#app=", self.page.url)

    def test_closing_a_preview_does_not_open_a_skipped_one(self):
        self.start()
        self.answers["catalog.json"] = "hold"
        self.cards.nth(0).click()
        self.cards.nth(1).click()
        self.release("catalog.json")
        self.expect_open(1)
        self.close()

    def test_failed_link_keeps_the_visitor_on_the_page(self):
        self.answers["catalog.json"] = "fail"
        self.start("#app=vscode&variant=cyclorama-day")
        expect(self.error).to_be_visible()
        # The address stays, so reloading the page tries the same preview.
        self.assertIn("#app=vscode", self.page.url)
        self.answers["catalog.json"] = "pass"
        self.cards.nth(1).click()
        self.expect_open(1)
        self.close()
        self.assertTrue(self.page.url.startswith(self.url))

    def test_slow_preview_shows_that_it_is_loading(self):
        self.start()
        self.answers["catalog.json"] = "hold"
        for trigger, scope in ((self.cards.nth(2), "#apps-grid li:nth-child(3) #loading"),
                               (self.page.locator("#inspector"), "#inspector #loading")):
            trigger.click()
            expect(self.page.locator(scope)).to_be_visible()
            expect(self.status).to_have_text("Loading preview…")
        self.release("catalog.json")
        expect(self.dialog).to_be_visible()
        expect(self.bar).to_be_hidden()
        expect(self.status).to_be_empty()

    def test_previews_close_after_a_slow_one_and_new_cards(self):
        def check(change):
            self.release("catalog.json")
            expect(self.dialog).to_be_visible()
            self.close()
            change()
            self.cards.nth(1).click()
            self.expect_open(1)
            self.close()

        self.for_each_change(check)

    def test_new_cards_while_a_preview_loads(self):
        def check(change):
            change()
            # The chosen card is gone, so the bar moves to the top of the window.
            expect(self.page.locator("body > #loading")).to_be_visible()
            self.release("catalog.json")
            expect(self.dialog).to_be_visible()
            expect(self.bar).to_be_hidden()
            self.close()

        self.for_each_change(check)

    def test_new_cards_after_a_preview_fails(self):
        def check(change):
            self.answers["catalog.json"] = "fail"
            while self.held["catalog.json"]:
                self.held["catalog.json"].pop().abort()
            expect(self.error).to_be_visible()
            change()
            self.answers["catalog.json"] = "hold"
            self.page.locator("#reload").click()
            # The chosen card is gone, so the search field takes the keyboard focus.
            expect(self.page.locator("#app-search")).to_be_focused()
            expect(self.page.locator("body > #loading")).to_be_visible()
            self.release("catalog.json")
            expect(self.dialog).to_be_visible()
            self.close()
            self.cards.nth(1).click()
            self.expect_open(1)
            self.close()

        self.for_each_change(check)

    def test_error_goes_away_once_previews_work_again(self):
        self.start()
        self.fail_to_open(0)
        self.answers["catalog.json"] = "pass"
        # Pointing at the hero preview loads the details, so the next preview opens at once.
        with self.page.expect_response("**/assets/catalog.json*") as loaded:
            self.page.locator("#inspector").hover()
        loaded.value.finished()
        self.page.wait_for_timeout(300)
        self.cards.nth(1).click()
        self.expect_open(1)
        self.close()
        expect(self.error).to_be_hidden()

    def test_closing_does_not_jump_when_the_card_is_gone(self):
        def check(change):
            change()
            used = self.page.evaluate_handle("document.activeElement")
            before = self.page.evaluate("scrollY")
            self.release("catalog.json")
            expect(self.dialog).to_be_visible()
            self.close()
            self.assertTrue(used.evaluate("used => used === document.activeElement"))
            self.assertEqual(self.page.evaluate("scrollY"), before)

        self.for_each_change(check)

    def test_closing_goes_to_the_search_when_nothing_has_the_focus(self):
        def check(change):
            change()
            # Some browsers do not focus a button that is tapped.
            self.page.evaluate("document.activeElement.blur()")
            self.release("catalog.json")
            expect(self.dialog).to_be_visible()
            self.close()
            expect(self.page.locator("#app-search")).to_be_focused()

        self.for_each_change(check)

    def test_loading_sign_stops_when_a_preview_fails_or_is_left(self):
        self.start()
        self.answers["catalog.json"] = "hold"
        self.cards.first.click()
        expect(self.bar).to_be_visible()
        self.page.go_back()
        expect(self.bar).to_be_hidden()
        self.cards.first.click()
        expect(self.bar).to_be_visible()
        while self.held["catalog.json"]:
            self.held["catalog.json"].pop().abort()
        expect(self.error).to_be_visible()
        expect(self.bar).to_be_hidden()
        expect(self.status).to_be_empty()

    def test_slow_link_shows_that_it_is_loading(self):
        self.answers["catalog.json"] = "hold"
        self.start("#app=vscode&variant=cyclorama-day")
        expect(self.page.locator("body > #loading")).to_be_visible()
        self.release("catalog.json")
        expect(self.dialog).to_be_visible()
        expect(self.bar).to_be_hidden()

    def test_theme_list_can_be_loaded_again(self):
        self.answers["catalog-index.json"] = "fail"
        self.page.goto(self.url)
        expect(self.error).to_be_visible()
        self.answers["catalog-index.json"] = "pass"
        self.page.locator("#reload").click()
        self.cards.first.click()
        self.expect_open(0)


if __name__ == "__main__":
    unittest.main()
