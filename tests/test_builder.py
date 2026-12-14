import os
import unittest
from pathlib import Path

from playwright.sync_api import sync_playwright


class BuilderTests(unittest.TestCase):
    def setUp(self):
        playwright = sync_playwright().start()
        self.addCleanup(playwright.stop)
        browser = playwright.chromium.launch(
            executable_path=os.getenv("CHROMIUM_PATH")
        )
        self.addCleanup(browser.close)
        self.page = browser.new_page(viewport={"width": 320, "height": 650})
        html = Path(__file__).resolve().parents[1] / "index.html"
        self.page.set_content(html.read_text(encoding="utf-8"))
        self.generate = self.page.get_by_role("button", name="Generate commands")
        self.commands = self.page.get_by_role("textbox")

    def test_default_commands_on_mobile(self):
        examples = {
            "Platform": ["/fill ~ ~-1 ~ ~19 ~-1 ~9 stone"],
            "Wall": ["/fill ~ ~ ~1 ~4 ~2 ~1 stone"],
            "Hole": ["/fill ~ ~-2 ~1 ~3 ~-1 ~3 air"],
            "House": [
                "/fill ~ ~-1 ~2 ~5 ~2 ~6 stone hollow",
                "/fill ~3 ~ ~2 ~3 ~1 ~2 air",
            ],
        }
        for structure, expected in examples.items():
            with self.subTest(structure=structure):
                self.page.get_by_role("button", name=structure).click()
                self.generate.click()
                self.assertEqual([box.input_value() for box in self.commands.all()], expected)
                self.assertTrue(self.page.evaluate(
                    "document.documentElement.scrollWidth <= window.innerWidth"
                ))

    def test_platform_limits_and_stale_output(self):
        width = self.page.get_by_label("Width")
        self.page.get_by_label("Length").fill("1")
        width.fill("32768")
        self.generate.click()
        self.assertEqual(self.commands.input_value(), "/fill ~ ~-1 ~ ~32767 ~-1 ~ stone")

        for value in ("32769", "", "0", "-1", "1.5", "9007199254740993"):
            with self.subTest(width=value):
                width.fill(value)
                self.assertEqual(self.commands.count(), 0)
                self.generate.click()
                self.assertEqual(self.commands.count(), 0)

        width.fill("1")
        self.generate.click()
        self.assertEqual(self.commands.input_value(), "/fill ~ ~-1 ~ ~ ~-1 ~ stone")

    def test_material_change_clears_commands_and_keeps_doorway_air(self):
        self.page.get_by_role("button", name="House").click()
        self.generate.click()
        self.assertEqual(self.commands.count(), 2)

        self.page.get_by_role("combobox").select_option(label="Cherry planks")
        self.assertEqual(self.commands.count(), 0)
        self.generate.click()
        self.assertEqual(
            [box.input_value() for box in self.commands.all()],
            ["/fill ~ ~-1 ~2 ~5 ~2 ~6 cherry_planks hollow", "/fill ~3 ~ ~2 ~3 ~1 ~2 air"],
        )
