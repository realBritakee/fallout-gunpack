"""Tests for the content converter and checks. Run: python -m unittest discover multiversion"""
import json
import shutil
import subprocess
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


class PackMeta(unittest.TestCase):
    def test_only_format_c_declares_minecraft_1_21_1(self):
        for fmt in build.FORMATS:
            meta = json.loads(build.pack_meta(fmt))
            self.assertEqual(meta["namespace"], "tacz_fallout", fmt)
            expected = "[1.21.1]" if fmt == "C" else None
            self.assertEqual(meta.get("dependencies", {}).get("minecraft"), expected, fmt)


class CheckContent(unittest.TestCase):
    def test_real_content_passes_and_broken_recipe_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = build.write_content("B", Path(temp) / "B")
            self.assertEqual(build.check_content(folder, "B"), [])
            recipe = folder / "data/tacz_fallout/recipes/ammo/10mm.json"
            recipe.write_text('{"materials": [', encoding="utf-8")
            self.assertTrue(build.check_content(folder, "B"))


class Metadata(unittest.TestCase):
    def test_every_target_fills_its_template_and_passes_the_check(self):
        for name, spec in build.TARGETS.items():
            files = dict(build.loader_metadata(name, spec))
            meta_name = build.LOADERS[spec["loader"]]["meta"]
            extra = build.LOADERS[spec["loader"]]["extra"]
            self.assertEqual(sorted(files), sorted([meta_name] + extra), name)
            self.assertEqual(build.check_metadata(meta_name, files[meta_name], spec), [], name)
            for name_extra in extra:
                self.assertEqual(build.check_pack_mcmeta(files[name_extra].encode()), [], name)

    def test_pack_mcmeta_without_format_is_reported(self):
        self.assertTrue(build.check_pack_mcmeta(b'{"pack": {"description": "x"}}'))
        self.assertTrue(build.check_pack_mcmeta(b'{"pack": '))

    def test_missing_value_is_rejected(self):
        with self.assertRaises(ValueError):
            build.fill_template('version = "${version}" mc = "${minecraft_range}"', {"version": "1"})

    def test_wrong_range_and_missing_entrypoint_are_reported(self):
        spec = build.TARGETS["26.3-fabric"]
        text = dict(build.loader_metadata("26.3-fabric", spec))["fabric.mod.json"]
        broken = text.replace(">=26.3 <26.4", ">=1.21.1").replace('"preLaunch"', '"main"')
        self.assertEqual(len(build.check_metadata("fabric.mod.json", broken, spec)), 2)

    def test_old_targets_use_their_content_format(self):
        formats = {name: spec["format"] for name, spec in build.TARGETS.items()}
        self.assertEqual([formats[n] for n in ("1.18.2-forge", "1.19.2-forge", "1.20.1-forge", "1.20.1-fabric")],
                         ["A", "A", "B", "B"])

    def test_forge_entry_has_both_constructors(self):
        # Forge 1.18.2 calls only a no-argument constructor; newer Forge prefers the loading-context one.
        shutil.rmtree(build.WORK, ignore_errors=True)
        self.addCleanup(shutil.rmtree, build.WORK, True)
        classes = build.compile_loader("forge")
        javap = Path(build.find_javac()).with_name("javap" + Path(build.find_javac()).suffix)
        result = subprocess.run([str(javap), "-cp", str(classes), "me.xjqsh.Fallout"],
                                capture_output=True, text=True, check=True)
        self.assertIn("public me.xjqsh.Fallout();", result.stdout)
        self.assertIn("public me.xjqsh.Fallout(net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext);",
                      result.stdout)

    def test_every_loader_has_an_entry_class_and_metadata(self):
        for loader, info in build.LOADERS.items():
            folder = build.MV / "loaders" / loader
            self.assertTrue((folder / "me/xjqsh/Fallout.java").exists(), loader)
            self.assertTrue((folder / info["meta"]).exists(), loader)


class PublishMatrix(unittest.TestCase):
    def test_one_upload_per_target_with_unique_versions(self):
        entries = build.publish_matrix()["include"]
        self.assertEqual([e["target"] for e in entries], list(build.TARGETS))
        self.assertEqual(len({e["version"] for e in entries}), len(entries))
        self.assertEqual(set(build.TARGET_TACZ), set(build.TARGETS))

    def test_entry_values(self):
        entries = {e["target"]: e for e in build.publish_matrix()["include"]}
        fabric = entries["26.3-fabric"]
        self.assertEqual(fabric["file"], f"tacz_fallout-{build.VERSION}+mc26.3-fabric.jar")
        self.assertEqual(fabric["game_versions"], "26.3")
        self.assertEqual(fabric["loaders"].split("\n"), ["fabric", "quilt"])
        self.assertIn("ignore:modrinth", fabric["dependencies"])
        forge = entries["1.18.2-forge"]
        self.assertEqual((forge["game_versions"], forge["loaders"]), ("1.18.2", "forge"))
        self.assertIn("modrinth:SzzJttH8", forge["dependencies"])

    def test_game_version_matches_metadata_range(self):
        # The upload must be tagged with the version the jar itself accepts.
        for entry in build.publish_matrix()["include"]:
            spec = build.TARGETS[entry["target"]]
            self.assertIn(entry["game_versions"], spec["values"]["minecraft_range"], entry["target"])

    def test_tag_decides_upload_and_type(self):
        v = build.VERSION
        self.assertEqual(build.release_info(f"v{v}"), {"publish": True, "version_type": "release", "suffix": ""})
        self.assertEqual(build.release_info(f"v{v}-beta.2"),
                         {"publish": True, "version_type": "beta", "suffix": "-beta.2"})
        self.assertEqual(build.release_info(f"v{v}-alpha.1")["version_type"], "alpha")
        self.assertFalse(build.release_info(f"v{v}-test.3")["publish"])

    def test_wrong_tags_are_rejected(self):
        for tag in ("v9.9.9", f"{build.VERSION}", f"v{build.VERSION}-rc.1", f"v{build.VERSION}-beta",
                    f"v{build.VERSION}-beta.1x"):
            with self.assertRaises(ValueError, msg=tag):
                build.release_info(tag)

    def test_prerelease_versions_differ_from_the_release(self):
        beta = {e["version"] for e in build.publish_matrix("-beta.1")["include"]}
        release = {e["version"] for e in build.publish_matrix()["include"]}
        self.assertFalse(beta & release)
        self.assertIn(f"{build.VERSION}-beta.1+mc26.3-fabric", beta)

    def test_workflow_uses_the_matrix_and_the_release_tag_check(self):
        workflow = (build.ROOT / ".github/workflows/release.yml").read_text(encoding="utf-8")
        for needed in ("build.py release-info", "outputs.publish == 'true'", "outputs.version_type",
                       "matrix.file", "matrix.dependencies",
                       "secrets.MODRINTH_TOKEN", "secrets.CURSEFORGE_TOKEN", "unittest discover multiversion"):
            self.assertIn(needed, workflow)


if __name__ == "__main__":
    unittest.main()
