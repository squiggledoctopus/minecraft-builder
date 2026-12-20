import os
import unittest
from pathlib import Path
from zipfile import ZipFile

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

    def test_squiggle_builds_card(self):
        card = self.page.get_by_role("region", name="Squiggle Builds")
        for text in ("Big builds. Tiny commands.",
                     "Make entire structures appear in seconds with a single Minecraft command.",
                     "Free · Minecraft Bedrock Edition", "/function castle"):
            self.assertTrue(card.get_by_text(text, exact=True).is_visible())
        link = card.get_by_role("link", name="Download Squiggle Builds")
        target = "downloads/SquiggleBuilds.mcpack"
        with ZipFile(Path(__file__).resolve().parents[1] / target) as pack:
            builds = [path.stem.capitalize() for path in map(Path, pack.namelist())
                      if path.parent == Path("functions") and path.suffix == ".mcfunction"
                      and path.stem != "help"]
        grid = card.get_by_role("list", name="Available structures")
        items = grid.get_by_role("listitem")
        self.assertCountEqual(items.evaluate_all(
            "nodes => nodes.map(node => node.lastChild.textContent.trim())"
        ), builds)
        self.assertEqual(items.locator('span[aria-hidden="true"]').count(), len(builds))
        self.assertEqual(link.get_attribute("href"), target)
        instructions = card.get_by_text("/function help", exact=True)
        compatibility = card.get_by_text("Compatibility", exact=True)
        for width in (320, 520, 1280):
            with self.subTest(width=width):
                self.page.set_viewport_size({"width": width, "height": 720})
                self.assertTrue(card.get_by_role("heading", name="Squiggle Builds").is_visible())
                self.assertTrue(link.is_visible())
                self.assertTrue(card.get_by_text("Treehouse · Canopy Retreat").is_visible())
                self.assertTrue(card.get_by_text("Skyscraper · Squiggle Tower").is_visible())
                self.assertTrue(card.get_by_text("Crownwater Castle").is_visible())
                self.assertTrue(card.get_by_text("House · Lantern Cottage").is_visible())
                self.assertTrue(card.get_by_text("Parkour · Sky Circuit").is_visible())
                self.assertTrue(card.get_by_text("For a bridge, stand on the bank").is_visible())
                positions = items.evaluate_all(
                    "nodes => nodes.map(node => [node.offsetLeft, node.offsetTop])"
                )
                self.assertEqual(len({x for x, y in positions}), 3)
                self.assertEqual(len({y for x, y in positions}), 4)
                self.assertTrue(items.evaluate_all(
                    "nodes => nodes.every(node => node.scrollWidth <= node.clientWidth)"
                ))
                self.assertTrue(instructions.is_hidden())
                self.assertTrue(compatibility.is_hidden())
                toggle = card.locator("summary")
                toggle.click()
                self.assertTrue(instructions.is_visible())
                self.assertTrue(compatibility.is_visible())
                self.assertTrue(card.get_by_text("Download directly on Android").is_visible())
                self.assertTrue(card.get_by_text("Minecraft Realm").is_visible())
                self.assertTrue(self.page.evaluate(
                    "document.documentElement.scrollWidth <= window.innerWidth"
                ))
                toggle.press("Enter")
                self.assertTrue(instructions.is_hidden())
                self.assertTrue(compatibility.is_hidden())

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
