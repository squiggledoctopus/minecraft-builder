import json
import os
import re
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
        # Serve the page and its local images offline, including relative URLs.
        root = Path(__file__).resolve().parents[1]
        self.page.route("https://builder.test/index.html", lambda route: route.fulfill(path=root / "index.html"))
        self.page.route("https://builder.test/images/*", lambda route: route.fulfill(
            path=root / "images" / Path(route.request.url).name
        ))
        self.page.goto("https://builder.test/index.html")
        self.generate = self.page.get_by_role("button", name="Generate commands")
        self.commands = self.page.get_by_role("textbox")

    def test_squiggle_builds_card(self):
        card = self.page.get_by_role("region", name="Squiggle Builds")
        self.assertTrue(card.get_by_text("Big builds. Tiny commands.", exact=True).is_visible())
        for name in ("Atlantis", "Living Labyrinth", "The Descent"):
            self.assertTrue(card.locator(".hero").get_by_text(name).is_visible())
        link = card.get_by_role("link", name="Download Squiggle Builds")
        target = "downloads/SquiggleBuilds.mcpack"
        with ZipFile(Path(__file__).resolve().parents[1] / target) as pack:
            version = ".".join(map(str, json.loads(pack.read("manifest.json"))["header"]["version"]))
            builds = ["UFO" if path.stem == "ufo" else path.stem.capitalize() for path in map(Path, pack.namelist())
                      if path.parent == Path("functions") and path.suffix == ".mcfunction"
                      and path.stem != "help"]
        commands = card.locator("#guide code").all_text_contents()
        self.assertCountEqual(commands, [f"/function {name.lower()}" for name in builds])
        readme = (Path(__file__).resolve().parents[1] / "README.md").read_text(encoding="utf-8")
        footprints = re.findall(r"`(/function [a-z]+)` \| (\d+) × \d+ × (\d+) ", readme)
        self.assertCountEqual([cmd for cmd, _, _ in footprints], commands)
        self.assertNotRegex(card.locator("#guide").text_content(), r"\d+\s*[×x]\s*\d+")
        label = card.locator(".download + small")
        self.assertEqual(label.inner_text(), f"Free .mcpack · v{version} · Minecraft Bedrock 26.10+")
        grid = card.get_by_role("list", name="Available structures")
        items = grid.get_by_role("listitem")
        self.assertCountEqual(items.evaluate_all(
            "nodes => nodes.map(node => node.lastChild.textContent.trim())"
        ), builds)
        self.assertEqual(items.locator('span[aria-hidden="true"]').count(), len(builds))
        self.assertEqual(link.get_attribute("href"), target)
        instructions = card.locator("#install ol")
        compatibility = card.get_by_text("Compatibility", exact=True)
        for width in (320, 520, 740, 920, 1280):
            with self.subTest(width=width):
                self.page.set_viewport_size({"width": width, "height": 720})
                self.assertTrue(card.get_by_role("heading", name="Squiggle Builds").is_visible())
                self.assertTrue(link.is_visible())
                for command in ("/function castle", "/function treehouse", "/function help"):
                    self.assertTrue(card.locator(".steps").get_by_text(command, exact=True).is_visible())
                self.assertTrue(label.is_visible())
                self.assertLess(card.locator("aside").bounding_box()["y"], link.bounding_box()["y"])
                self.assertNotIn("awaiting in-game testing", card.text_content())
                positions = items.evaluate_all(
                    "nodes => nodes.map(node => [node.offsetLeft, node.offsetTop])"
                )
                columns = 2 if width < 500 or 740 <= width < 900 else 4
                self.assertEqual(len({x for x, y in positions}), columns)
                self.assertEqual(len({y for x, y in positions}), (len(builds)+columns-1)//columns)
                self.assertTrue(items.evaluate_all(
                    "nodes => nodes.every(node => node.scrollWidth <= node.clientWidth)"
                ))
                self.assertTrue(items.evaluate_all("""nodes => nodes.every(node => {
                    const range = document.createRange()
                    range.selectNodeContents(node.lastChild)
                    return range.getClientRects().length === 1
                })"""))
                self.assertTrue(instructions.is_hidden())
                self.assertTrue(compatibility.is_hidden())
                toggle = card.locator("#install summary")
                toggle.click()
                self.assertTrue(instructions.is_visible())
                self.assertTrue(compatibility.is_visible())
                self.assertTrue(card.get_by_text("No experiments needed.").is_visible())
                self.assertTrue(card.get_by_text("Using a bed in the Nether or the End").is_visible())
                self.assertTrue(card.get_by_text("Install on Android or Fire tablets").is_visible())
                self.assertTrue(card.get_by_text("through a Minecraft Realm").is_visible())
                self.assertTrue(self.page.evaluate(
                    "document.documentElement.scrollWidth <= window.innerWidth"
                ))
                toggle.press("Enter")
                self.assertTrue(instructions.is_hidden())
                self.assertTrue(compatibility.is_hidden())

    def test_player_guidance(self):
        pack = self.page.locator(".pack")
        self.assertEqual(self.page.locator("table, #space").count(), 0)
        self.assertNotIn("How much space do I need?", self.page.content())
        warning = pack.locator("aside").inner_text()
        for phrase in ("Back up your world", "new Creative world", "overwrite blocks",
                       "Cheats may disable achievements"):
            self.assertIn(phrase, warning)
            self.assertEqual(self.page.locator("body").text_content().count(phrase), 1)
        self.assertEqual(self.page.locator("#builder a[href='#safety']").count(), 1)
        self.assertTrue(pack.locator("aside#safety").is_visible())
        self.assertIn("Stand, face, build", pack.locator(".steps").inner_text())
        guide = pack.locator("#guide").text_content()
        for hint in ("Stand on the bank and face across", "deep, open water", "open sky", "Check the pool"):
            self.assertIn(hint, guide)

    def test_navigation_and_build_guide(self):
        for width in (320, 390, 740, 1280):
            with self.subTest(width=width):
                self.page.set_viewport_size({"width": width, "height": 720})
                self.page.get_by_role("link", name="Command Generator").click()
                self.assertTrue(self.page.locator("#builder").evaluate("el => el.matches(':target')"))
                self.assertTrue(self.generate.is_visible())
                self.page.get_by_role("link", name="Back to Squiggle Builds").click()
                self.assertTrue(self.page.locator("#pack-title").evaluate("el => el.matches(':target')"))
                entries = self.page.locator("#guide p")
                self.assertEqual(entries.count(), self.page.locator(".catalogue li").count())
                for entry in entries.all():
                    self.assertTrue(entry.locator("strong").is_visible())
                    self.assertTrue(entry.locator("code").is_visible())
                    self.assertTrue(entry.evaluate("p => p.lastChild.textContent.trim().length > 0"))
                self.assertTrue(self.page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
                self.page.get_by_text("Places to explore", exact=True).click()

                self.assertTrue(self.page.locator("#guide").is_hidden())
                self.page.get_by_text("Places to explore", exact=True).click()

    def test_release_gallery(self):
        expected = {
            "rollercoaster": ["rollercoaster-entrance", "rollercoaster-overview"],
            "ufo": ["ufo-crash", "ufo-mothership"],
            "volcano": ["volcano-night", "volcano-crater"],
            "bridge": ["bridge"],
            "arena": ["arena-exterior"], "maze": ["maze-overview"],
            "dungeon": ["dungeon-prison", "dungeon-guardian"],
            "atlantis": ["atlantis-exterior", "atlantis-interior"],
            "treehouse": ["treehouse-exterior", "treehouse-canopy"],
            "pyramid": ["pyramid-exterior", "pyramid-interior"],
            "parkour": ["parkour-aerial", "parkour-lakeside"],
            "bunker": ["bunker-entrance", "bunker-interior"],
            "castle": ["castle", "castle-aerial"], "house": ["cottage", "cottage-interior"], "skyscraper": ["tower"],
            "village": ["village-gate", "village-market"],
        }
        for place in self.page.locator("#guide .place").all():
            command = place.locator("code").inner_text().split()[-1]
            links = place.locator(".gallery a").all()
            self.assertCountEqual([link.get_attribute("href") for link in links],
                                  [f"images/{name}.jpg" for name in expected.pop(command, [])])
            for link in links:
                image = link.locator("img")
                self.assertEqual(link.get_attribute("href"), image.get_attribute("src"))
                self.assertTrue(image.get_attribute("alt").strip())
                self.assertEqual(image.evaluate("el => [el.naturalWidth, el.naturalHeight]"), [808, 360])
        self.assertFalse(expected)
        for width in (320, 390, 740, 1280):
            with self.subTest(width=width):
                self.page.set_viewport_size({"width": width, "height": 800})
                self.assertTrue(self.page.locator(".gallery img").evaluate_all("""
                    images => images.every(img => img.width > 0 &&
                        Math.abs(img.height - img.width * 360 / 808) < 1)
                """))
                self.assertTrue(self.page.evaluate("document.documentElement.scrollWidth <= innerWidth"))

    def test_copy_from_generator(self):
        self.page.evaluate("""Object.defineProperty(navigator, 'clipboard', {
            value: {writeText: async line => { window.copied = line }}
        })""")
        self.generate.click()
        copy = self.page.get_by_role("button", name="Copy command 1")
        copy.click()
        self.assertEqual(self.page.evaluate("window.copied"), self.commands.input_value())
        self.page.evaluate("() => { navigator.clipboard.writeText = async () => { throw Error() } }")
        copy.click()
        self.assertTrue(self.page.get_by_text("Copy failed.", exact=False).is_visible())
        self.assertTrue(self.commands.evaluate(
            "el => el.selectionStart === 0 && el.selectionEnd === el.value.length"
        ))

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
