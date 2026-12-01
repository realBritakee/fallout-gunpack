"""Tests for the content converter and checks. Run: python -m unittest discover multiversion"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build  # noqa: E402

SOURCE = json.dumps({
    "materials": [
        {"item": {"tag": "c:ingots/iron"}, "count": 2},
        {"item": {"tag": "c:glass_blocks"}, "count": 1},
        {"item": {"tag": "c:slimeballs"}, "count": 3},
        {"item": {"item": "minecraft:gunpowder"}, "count": 4},
    ],
    "result": {"type": "ammo", "group": "pd_cartridges", "id": "tacz_fallout:10mm", "count": 16},
    "type": "tacz:gun_smith_table_crafting",
})


def convert(fmt):
    return json.loads(build.convert_recipe(SOURCE, fmt))


def items(recipe):
    return [m["item"] for m in recipe["materials"]]


class ConvertRecipe(unittest.TestCase):
    def test_format_a_uses_forge_tags_without_group(self):
        recipe = convert("A")
        self.assertEqual(items(recipe), [{"tag": "forge:ingots/iron"}, {"tag": "forge:glass"},
                                         {"item": "minecraft:slime_ball"}, {"item": "minecraft:gunpowder"}])
        self.assertNotIn("group", recipe["result"])

    def test_format_b_keeps_group(self):
        recipe = convert("B")
        self.assertEqual(items(recipe)[1], {"tag": "forge:glass"})
        self.assertEqual(recipe["result"]["group"], "pd_cartridges")

    def test_format_c_keeps_c_tags(self):
        recipe = convert("C")
        self.assertEqual(items(recipe), [{"tag": "c:ingots/iron"}, {"tag": "c:glass_blocks"},
                                         {"item": "minecraft:slime_ball"}, {"item": "minecraft:gunpowder"}])

    def test_format_d_writes_plain_strings(self):
        recipe = convert("D")
        self.assertEqual(items(recipe), ["#c:ingots/iron", "#c:glass_blocks",
                                         "minecraft:slime_ball", "minecraft:gunpowder"])

    def test_every_format_passes_its_own_check(self):
        for fmt in build.FORMATS:
            self.assertEqual(build.check_recipe("r.json", convert(fmt), fmt), [], fmt)

    def test_unknown_ingredient_is_rejected(self):
        broken = json.dumps({"materials": [{"item": {"items": "x"}, "count": 1}], "result": {}})
        with self.assertRaises(ValueError):
            build.convert_recipe(broken, "C")


class CheckRecipe(unittest.TestCase):
    def test_unknown_tag_is_reported(self):
        recipe = {"materials": [{"item": {"tag": "forge:ingots/tin"}, "count": 1}], "result": {"type": "gun"}}
        self.assertEqual(len(build.check_recipe("r.json", recipe, "A")), 1)

    def test_wrong_ingredient_style_is_reported(self):
        self.assertTrue(build.check_recipe("r.json", convert("C"), "D"))

    def test_group_in_format_a_is_reported(self):
        self.assertTrue(build.check_recipe("r.json", convert("B"), "A"))


class LoadJson(unittest.TestCase):
    def test_comments_are_ignored_but_not_inside_strings(self):
        text = '{\n  // comment\n  "a": "http://x", /* block */ "b": 1 // tail\n}'
        self.assertEqual(build.load_json(text.encode()), {"a": "http://x", "b": 1})


class PackFiles(unittest.TestCase):
    def test_recipe_folder_per_format(self):
        for fmt, folder in (("A", "recipes"), ("B", "recipes"), ("C", "recipe"), ("D", "recipe")):
            recipes = [rel for rel, _ in build.pack_files(fmt) if "/recipe" in rel]
            self.assertTrue(recipes, fmt)
            self.assertTrue(all(rel.startswith(f"data/tacz_fallout/{folder}/") for rel in recipes), fmt)


class CheckContent(unittest.TestCase):
    def test_real_content_passes_and_broken_recipe_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = build.write_content("B", Path(temp) / "B")
            self.assertEqual(build.check_content(folder, "B"), [])
            recipe = folder / "data/tacz_fallout/recipes/ammo/10mm.json"
            recipe.write_text('{"materials": [', encoding="utf-8")
            self.assertTrue(build.check_content(folder, "B"))


if __name__ == "__main__":
    unittest.main()
