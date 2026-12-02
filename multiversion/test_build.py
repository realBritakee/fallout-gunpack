"""Tests for the content converter and checks. Run: python -m unittest discover multiversion"""
import json
import os
import re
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

    def test_attachment_lists_exist_for_every_gun_with_open_slots_in_every_format(self):
        with_slots = [g for g in build.gun_ids() if build.load_json(
            (build.SOURCE_GUNS / f"{g}_data.json").read_bytes()).get("allow_attachment_types")]
        self.assertEqual(with_slots, ["10mm_pistol", "assault_rifle", "gauss_rifle", "laser_pistol", "laser_rifle"])
        for fmt in build.FORMATS:
            names = {rel for rel, _ in build.pack_files(fmt)}
            for gun in with_slots:
                self.assertIn(f"{build.ATTACHMENT_TAGS_DIR}{gun}.json", names, (fmt, gun))
            for gun in set(build.gun_ids()) - set(with_slots):
                self.assertNotIn(f"{build.ATTACHMENT_TAGS_DIR}{gun}.json", names, (fmt, gun))

    def test_check_reports_missing_unknown_and_stray_attachment_lists(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = build.write_content("C", Path(temp) / "C")
            tags = folder / build.ATTACHMENT_TAGS_DIR
            (tags / "laser_rifle.json").unlink()
            (tags / "gauss_rifle.json").write_text('["#tacz:made_up"]', encoding="utf-8")
            (tags / "x26.json").write_text('["#tacz:muzzle"]', encoding="utf-8")
            problems = "\n".join(build.check_content(folder, "C"))
            self.assertIn("laser_rifle: has open attachment slots but no", problems)
            self.assertIn("gauss_rifle: allow_attachments names unknown tags ['#tacz:made_up']", problems)
            self.assertIn("x26: has an allow_attachments list but no open attachment slots", problems)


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


class CreativeTab(unittest.TestCase):
    """The creative tab (Step 8): real code in every target with overlays, the default does nothing."""

    # Every target except 1.21.1 NeoForge, where TaCZ 1.2.0 has its own pack filter.
    WITHOUT_TAB = {"1.21.1-neoforge"}

    @classmethod
    def setUpClass(cls):
        cls.temp = Path(tempfile.mkdtemp())
        shutil.rmtree(build.WORK, ignore_errors=True)
        cls.jars = {}
        for name, spec in build.TARGETS.items():
            content = build.write_content(spec["format"], cls.temp / f"content-{spec['format']}")
            cls.jars[name] = (build.build_target(name, spec, content), spec, content)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(build.WORK, ignore_errors=True)
        shutil.rmtree(cls.temp, ignore_errors=True)

    def test_every_target_but_one_has_the_tab_code_and_passes_its_check(self):
        import zipfile
        for name, (jar_path, spec, content) in self.jars.items():
            with zipfile.ZipFile(jar_path) as jar:
                names = set(jar.namelist())
            self.assertIn("me/xjqsh/FalloutTab.class", names, name)
            self.assertEqual(build.TAB_ITEMS in names, name not in self.WITHOUT_TAB, name)
            self.assertEqual(build.check_jar(jar_path, spec, content), [], name)

    def test_check_reports_a_tab_that_does_not_match_the_target(self):
        jar_path, spec, content = self.jars["26.3-neoforge"]
        problems = build.check_jar(jar_path, {k: v for k, v in spec.items() if k != "overlays"}, content)
        self.assertTrue(any("creative tab code" in p for p in problems), problems)

    def test_overlays_replace_only_files_of_the_same_path(self):
        base = {Path(p).name for p in build.loader_sources("fabric")}
        for name, spec in build.TARGETS.items():
            if spec["loader"] == "fabric":
                files = {Path(p).name for p in build.loader_sources("fabric", spec.get("overlays", ()))}
                self.assertTrue(base <= files, name)
                self.assertEqual(len(build.loader_sources("fabric", spec.get("overlays", ()))),
                                 len(files), name)

    def test_tab_title_is_in_both_language_files(self):
        for name in build.LANG_FILES:
            lang = json.loads((build.LANG / name).read_text(encoding="utf-8"))
            self.assertTrue(lang[build.TAB_LANG_KEY].strip(), name)

    def test_every_overlay_and_stub_folder_of_a_target_exists(self):
        for name, spec in build.TARGETS.items():
            for overlay in spec.get("overlays", ()):
                self.assertTrue((build.MV / "loaders" / overlay).is_dir(), f"{name}: {overlay}")
            for stubs in spec.get("stubs", ()):
                self.assertTrue((build.MV / "stubs" / stubs).is_dir(), f"{name}: {stubs}")


class TabFireMode(unittest.TestCase):
    """A gun taken from the creative tab needs a fire mode, or TaCZ says "Unknown fire mode" and it cannot shoot."""

    def test_every_gun_starts_in_a_known_fire_mode(self):
        guns = sorted((build.ROOT / "src/main/resources/data/tacz_fallout/data/guns").glob("*_data.json"))
        self.assertTrue(guns)
        for gun in guns:
            modes = build.load_json(gun.read_bytes())["fire_mode"]
            self.assertIn(modes[0], ("auto", "semi", "burst"), gun.name)

    def test_the_assault_rifle_starts_in_full_auto(self):
        data = (build.ROOT / "src/main/resources/data/tacz_fallout/data/guns/assault_rifle_data.json")
        self.assertEqual(build.load_json(data.read_bytes())["fire_mode"][0], "auto")

    def test_every_tab_sets_the_fire_mode_from_the_pack(self):
        sources = [build.MV / "loaders" / folder / "me/xjqsh" / name
                   for folder, name in (("tab-forge", "TabItems.java"), ("tab-26.3", "TabItems.java"),
                                        ("fabric-1.20.1", "TabEra.java"), ("fabric-1.21.1", "TabEra.java"))]
        for source in sources:
            text = source.read_text(encoding="utf-8")
            self.assertIn("setFireMode(FireMode.valueOf(PackExporter.fireMode(path)))", text, source.parent.parent.parent.name)


class PublishMatrix(unittest.TestCase):
    def test_one_upload_per_target_with_unique_versions(self):
        entries = build.publish_matrix()["include"]
        self.assertEqual([e["target"] for e in entries], list(build.TARGETS))
        self.assertEqual(len({e["version"] for e in entries}), len(entries))
        self.assertEqual(set(build.TARGET_TACZ), set(build.TARGETS))

    def test_entry_values(self):
        entries = {e["target"]: e for e in build.publish_matrix()["include"]}
        fabric = entries["26.3-fabric"]
        self.assertEqual(fabric["file"], f"tacz_fallout-fabric-26.3-{build.VERSION}.jar")
        self.assertEqual(fabric["name"], f"[UNOFFICIAL] [TACZ] Fallout Gunpack - v{build.VERSION}")
        self.assertEqual(fabric["game_versions"], "26.3")
        self.assertEqual(fabric["loaders"].split("\n"), ["fabric", "quilt"])
        self.assertIn("modrinth:SzzJttH8", fabric["dependencies"])
        self.assertIn("curseforge:tacz-reforged", fabric["dependencies"])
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

    def test_old_direct_workflow_uses_the_matrix_and_the_release_tag_check(self):
        workflow = (build.ROOT / ".github/workflows/release-direct.yml").read_text(encoding="utf-8")
        for needed in ("build.py release-info", "outputs.publish == 'true'", "outputs.version_type",
                       "matrix.file", "matrix.dependencies",
                       "secrets.MODRINTH_TOKEN", "secrets.CURSEFORGE_TOKEN", "unittest discover multiversion"):
            self.assertIn(needed, workflow)
        self.assertNotIn("release:\n    types", workflow)  # must not start together with the hub workflow

    def test_hub_workflow_is_set_up_for_this_project(self):
        workflow = (build.ROOT / ".github/workflows/release.yml").read_text(encoding="utf-8")
        for needed in ('HUB_SLUG: "fallout-gunpack"', 'TAG_MC_SUFFIX: "true"', "JARS_DIR: dist",
                       "python multiversion/build.py version", "unittest discover multiversion",
                       "RELEASE_VERSION: ${{ steps.info.outputs.version }}", "gh release upload",
                       "github.token", "secrets.HUB_TOKEN"):
            self.assertIn(needed, workflow)
        self.assertNotIn("{{HUB_SLUG}}", workflow)  # no template placeholder left
        self.assertNotIn("{{PROJECT_NAME}}", workflow)
        self.assertNotIn("secrets.MODRINTH_TOKEN", workflow)
        self.assertNotIn("secrets.CURSEFORGE_TOKEN", workflow)
        # the hub token must never create the repository release
        upload = workflow.split("Attach the jars to this repository's release")[1].split("- name:")[0]
        self.assertNotIn("HUB_TOKEN", upload)


class HubTargets(unittest.TestCase):
    HUB_LOADERS = {"fabric", "forge", "neoforge", "quilt"}

    def test_every_jar_is_listed_once_with_allowed_loaders(self):
        names = list(build.TARGETS)
        jars = build.hub_targets(names=names)["jars"]
        self.assertEqual([j["file"] for j in jars], [build.jar_name(n) for n in names])
        for jar in jars:
            self.assertTrue(set(jar["loaders"]) <= self.HUB_LOADERS, jar["file"])
            self.assertTrue(jar["minecraft"] and jar["required"], jar["file"])

    def with_branch(self, minecraft_version):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        (Path(tmp.name) / "gradle.properties").write_text(f"minecraft_version={minecraft_version}\n", encoding="utf-8")
        old_root = build.ROOT
        build.ROOT = Path(tmp.name)
        self.addCleanup(setattr, build, "ROOT", old_root)

    def test_a_branch_builds_only_the_loaders_of_its_minecraft_version(self):
        self.with_branch("1.20.1")
        self.assertEqual(build.branch_targets(), ["1.20.1-forge", "1.20.1-fabric"])
        self.with_branch("26.3")
        self.assertEqual(build.branch_targets(), ["26.3-neoforge", "26.3-fabric"])

    def test_every_minecraft_version_has_a_branch_list(self):
        for version in {name.split("-", 1)[0] for name in build.TARGETS}:
            self.with_branch(version)
            self.assertTrue(build.branch_targets(), version)

    def test_unknown_branch_version_stops_the_build(self):
        self.with_branch("1.7.10")
        with self.assertRaises(SystemExit):
            build.branch_targets()

    def test_this_branch_has_targets_and_its_jars_are_listed(self):
        names = build.branch_targets()
        self.assertEqual([j["file"] for j in build.hub_targets()["jars"]], [build.jar_name(n) for n in names])

    def test_jar_versions_start_with_the_release_version_and_differ(self):
        for release in ("0.2.2+1.20.1", "0.2.2-beta.1+1.20.1"):
            versions = [j["version"] for j in build.hub_targets(release, list(build.TARGETS))["jars"]]
            self.assertTrue(all(v.startswith(release + "-") for v in versions))
        self.assertIn("0.2.2+1.20.1-fabric", [j["version"] for j in
                                              build.hub_targets("0.2.2+1.20.1", ["1.20.1-fabric"])["jars"]])
        for name in ("1.20.1-forge", "1.20.1-fabric"):
            self.assertIn(build.TARGETS[name]["loader"], build.hub_targets("1", [name])["jars"][0]["version"])

    def test_dependency_names_a_project_per_platform(self):
        deps = {j["file"]: j["required"][0] for j in build.hub_targets(names=list(build.TARGETS))["jars"]}
        self.assertEqual(deps[build.jar_name("1.20.1-forge")],
                         "tacz{modrinth:SzzJttH8}{curseforge:timeless-and-classics-zero}")
        self.assertEqual(deps[build.jar_name("26.3-fabric")], "tacz{modrinth:SzzJttH8}{curseforge:tacz-reforged}")

    def test_dist_holds_the_jars_and_targets_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            old_root, old_out = build.ROOT, build.OUT
            build.ROOT, build.OUT = Path(tmp), Path(tmp) / "out"
            try:
                build.OUT.mkdir()
                names = ["1.20.1-forge", "1.20.1-fabric"]
                for name in build.TARGETS:
                    (build.OUT / build.jar_name(name)).write_bytes(b"jar")
                build.write_dist("0.2.2-test.1+1.20.1", names)
                data = json.loads((Path(tmp) / "dist" / "targets.json").read_text(encoding="utf-8"))
                self.assertEqual(sorted(p.name for p in (Path(tmp) / "dist").glob("*.jar")),
                                 sorted(build.jar_name(n) for n in names))
                self.assertEqual(sorted(j["file"] for j in data["jars"]), sorted(build.jar_name(n) for n in names))
            finally:
                build.ROOT, build.OUT = old_root, old_out


def scaled_bullet(data, factor):
    """Expected gun data after scaling: every damage number inside "bullet" multiplied, nothing else."""
    def scale(node):
        if isinstance(node, dict):
            return {k: round(v * factor, 2) if k == "damage" and isinstance(v, (int, float)) else scale(v)
                    for k, v in node.items()}
        if isinstance(node, list):
            return [scale(v) for v in node]
        return node
    return {**data, "bullet": scale(data["bullet"])}


class JavaSettings(unittest.TestCase):
    """Runs the shared settings code (multiversion/loaders/common) through the test-only SettingsTool."""

    @classmethod
    def setUpClass(cls):
        cls.temp = Path(tempfile.mkdtemp())
        javac = build.find_javac()
        cls.java = str(Path(javac).with_name("java" + Path(javac).suffix))
        classes = cls.temp / "classes"
        build.run([javac, "--release", "17", "-d", str(classes)]
                  + build.java_files(build.MV / "loaders" / "common") + build.java_files(build.MV / "tests"))
        content = build.write_content("B", cls.temp / "content-B")
        shutil.rmtree(build.WORK, ignore_errors=True)
        jar = build.build_target("1.20.1-fabric", build.TARGETS["1.20.1-fabric"], content)
        shutil.rmtree(build.WORK, ignore_errors=True)
        cls.classpath = str(classes) + os.pathsep + str(jar)
        cls.content = content

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.temp, ignore_errors=True)

    def tool(self, *args):
        result = subprocess.run([self.java, "-cp", self.classpath, "me.xjqsh.SettingsTool", *map(str, args)],
                                capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(result.returncode, 0, result.stderr)
        return result

    def test_settings_keys_match_both_language_files(self):
        keys = set(self.tool("keys", *build.gun_ids()).stdout.split())
        for name in build.LANG_FILES:
            lang = set(json.loads((build.LANG / name).read_text(encoding="utf-8")))
            self.assertEqual(keys | {build.TAB_LANG_KEY}, lang, name)
        self.assertEqual(build.check_lang(), [])

    def test_close_range_damage_of_every_gun(self):
        # The setting shows what TaCZ's tooltip shows: the first distance-table entry, else the base damage.
        for gun in build.gun_ids():
            path = build.SOURCE_GUNS / f"{gun}_data.json"
            bullet = build.load_json(path.read_bytes())["bullet"]
            table = bullet.get("extra_damage", {}).get("damage_adjust")
            expected = table[0]["damage"] if table else bullet["damage"]
            self.assertEqual(float(self.tool("base", path).stdout), expected, gun)

    def test_tab_guns_come_loaded_with_their_magazine_size(self):
        # The tab fills each gun with its "ammo_amount" (the rocket launcher is a one-shot gun: 1).
        for gun in build.gun_ids():
            data = build.load_json((build.SOURCE_GUNS / f"{gun}_data.json").read_bytes())
            self.assertEqual(int(self.tool("ammo", gun).stdout), data["ammo_amount"], gun)
        self.assertEqual(self.tool("ids", "guns").stdout.split(), build.gun_ids())
        self.assertEqual(len(self.tool("ids", "ammo").stdout.split()), 3)
        self.assertEqual(self.tool("ids", "attachments").stdout.split(), ["scope_dzj08"])

    def test_scaling_changes_only_bullet_damage_and_keeps_comments(self):
        for gun in build.gun_ids():
            path = build.SOURCE_GUNS / f"{gun}_data.json"
            out = self.temp / f"{gun}_scaled.json"
            self.tool("scale", path, 2.5, out)
            original = build.load_json(path.read_bytes())
            self.assertEqual(build.load_json(out.read_bytes()), scaled_bullet(original, 2.5), gun)
            self.assertEqual(out.read_text(encoding="utf-8").count("//"),
                             path.read_text(encoding="utf-8").count("//"), gun)

    def test_settings_file_drives_the_exported_pack(self):
        game = self.temp / "game"
        other = game / "tacz" / "other_pack" / "keep.txt"
        other.parent.mkdir(parents=True)
        other.write_text("x", encoding="utf-8")
        config = game / "config" / "tacz_fallout-startup.toml"
        pack = game / "tacz" / "fallout_gunpack"
        gun_file = "data/tacz_fallout/data/guns/{}_data.json"

        tags = pack / "data/tacz_fallout/tacz_tags/attachments/allow_attachments"

        self.tool("export", game)
        self.assertIn("multiplier = 1.0", config.read_text(encoding="utf-8"))
        for rel, path in build.content_files(self.content):
            self.assertEqual((pack / rel).read_bytes(), path.read_bytes(), rel)
        self.assertTrue(list(tags.glob("*.json")))

        text = config.read_text(encoding="utf-8")
        for key, value in (("guns", "false"), ("multiplier", "2.0"), ("10mm_pistol", "22.0"), ("ammo", "maybe"),
                           ("attachments", "false")):
            text = re.sub(rf"(?m)^(\s*){key} = .*$", rf"\g<1>{key} = {value}", text)
        config.write_text(text, encoding="utf-8")
        result = self.tool("export", game)
        self.assertIn("recipes.ammo = maybe is not valid", result.stderr)
        self.assertFalse(list((pack / "data/tacz_fallout/recipes/gun").glob("*.json")))
        self.assertTrue(list((pack / "data/tacz_fallout/recipes/ammo").glob("*.json")))
        self.assertFalse(list(tags.glob("*.json")))
        damage = {gun: build.load_json((pack / gun_file.format(gun)).read_bytes())["bullet"]["damage"]
                  for gun in ("10mm_pistol", "assault_rifle")}
        self.assertEqual(damage, {"10mm_pistol": 40, "assault_rifle": 14})
        saved = config.read_text(encoding="utf-8")
        self.assertIn("multiplier = 2.0", saved)
        self.assertIn("ammo = true", saved)

        config.write_text(saved.replace("enabled = true", "enabled = false"), encoding="utf-8")
        self.tool("export", game)
        self.assertFalse(pack.exists())
        self.assertTrue(other.exists())
        self.assertTrue(config.exists())


if __name__ == "__main__":
    unittest.main()
