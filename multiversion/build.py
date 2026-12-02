"""Build the Fallout Gunpack content for every format and the jars for every target, and check them.

Usage:  python multiversion/build.py                  content for all formats, the jars of this branch's
                                                      Minecraft version (minecraft_version in gradle.properties)
        python multiversion/build.py content          content for all formats only
        python multiversion/build.py 26.3-neoforge    content for all formats, one jar
        python multiversion/build.py version          print the mod version
        python multiversion/build.py publish-matrix   print the upload list for .github/workflows/release.yml
        python multiversion/build.py release-info v0.2.0-beta.1
                                                      upload yes/no, release type and upload list for a tag
Tests:  python -m unittest discover multiversion

Output: build/multiversion/content/<format>/          the gun pack in format A, B, C or D
        build/multiversion/tacz_fallout-<loader>-<minecraft>-<version>.jar
Exits non-zero if a build or a check fails.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MV = ROOT / "multiversion"
RES = ROOT / "src" / "main" / "resources"
OUT = ROOT / "build" / "multiversion"
WORK = OUT / "work"
CONTENT = OUT / "content"

VERSION = "0.2.2"
MOD_ID = "tacz_fallout"
PACK_DIR = "assets/tacz_fallout/custom/fallout_gunpack"
SOURCE_RECIPES = f"data/{MOD_ID}/recipe/"
SOURCE_GUNS = RES / "data" / MOD_ID / "data" / "guns"
# Language files of the mod itself (settings names, Step 6), packed as normal mod resources.
LANG = MV / "lang"
LANG_FILES = ("en_us.json", "de_de.json")
LANG_DIR = f"assets/{MOD_ID}/lang"
SETTINGS_PREFIX = f"{MOD_ID}.configuration."
# The creative tab title is the one text in the language files that is not a setting.
TAB_LANG_KEY = f"itemGroup.tab.{MOD_ID}"
# The class that lists the tab's items exists only in targets that have a creative tab.
TAB_ITEMS = "me/xjqsh/TabItems.class"

# Content formats (see PLAN.md). The source in src/main/resources is format C.
FORMATS = {
    "A": {"recipe_dir": "recipes", "tags": "forge", "group": False, "plain_ingredients": False},
    "B": {"recipe_dir": "recipes", "tags": "forge", "group": True, "plain_ingredients": False},
    # TaCZ 1.2.0 warns in chat about packs whose gunpack.meta.json does not declare the Minecraft version.
    "C": {"recipe_dir": "recipe", "tags": "c", "group": True, "plain_ingredients": False, "minecraft": "[1.21.1]"},
    "D": {"recipe_dir": "recipe", "tags": "c", "group": True, "plain_ingredients": True},
}

# Loader folders in multiversion/loaders/<loader>: the entry class plus the metadata template.
# Forge warns "failed to load a valid ResourcePackInfo" without pack.mcmeta; formats copied from TaCZ's Forge jars.
LOADERS = {
    "neoforge": {"meta": "META-INF/neoforge.mods.toml", "extra": []},
    "forge": {"meta": "META-INF/mods.toml", "extra": ["pack.mcmeta"]},
    "fabric": {"meta": "fabric.mod.json", "extra": []},
}

# target name -> loader, content format and the values for the metadata template.
# Ranges follow the TaCZ jar of each target (read 2026-12-01); TaCZ itself enforces its exact loader version.
_MC_1211 = {"minecraft_range": "[1.21.1,1.21.2)"}
_MC_263 = {"minecraft_range": "[26.3,26.4)"}
# The creative tab (Step 8) is Minecraft code per version and loader. A target with "overlays" gets Java files from
# multiversion/loaders/<overlay> (a file replaces the loader's file of the same path), and "stubs" names the folders
# in multiversion/stubs with the compile-only stand-ins of the Minecraft classes that code calls.
# 1.21.1 NeoForge has none: TaCZ 1.2.0 has its own pack filter there.
TARGETS = {
    "1.18.2-forge": {"loader": "forge", "format": "A", "overlays": ["tab-forge", "forge-legacy"],
                     "stubs": ["forge-common", "forge-legacy"], "values": {
        "minecraft_range": "[1.18.2,1.19)", "loader_version": "[40,)", "loader_range": "[40,)",
        "tacz_range": "[1.1.4,)", "pack_formats": '"pack_format": 9'}},
    "1.19.2-forge": {"loader": "forge", "format": "A", "overlays": ["tab-forge", "forge-legacy"],
                     "stubs": ["forge-common", "forge-legacy"], "values": {
        "minecraft_range": "[1.19.2,1.19.3)", "loader_version": "[43,)", "loader_range": "[43,)",
        "tacz_range": "[1.1.4,)", "pack_formats": '"pack_format": 9'}},
    "1.20.1-forge": {"loader": "forge", "format": "B", "overlays": ["tab-forge", "forge-1.20.1"],
                     "stubs": ["forge-common", "forge-1.20.1"], "values": {
        "minecraft_range": "[1.20.1,1.20.2)", "loader_version": "[47,)", "loader_range": "[47,)",
        "tacz_range": "[1.1.8,)", "pack_formats": '"pack_format": 15'}},
    "1.20.1-fabric": {"loader": "fabric", "format": "B", "overlays": ["tab-fabric", "fabric-1.20.1"],
                      "stubs": ["fabric-intermediary"], "values": {
        "minecraft_range": ">=1.20.1 <1.20.2", "loader_range": ">=0.15.0", "tacz_range": ">=1.1.8"}},
    "1.21.1-neoforge": {"loader": "neoforge", "format": "C", "values": {
        **_MC_1211, "loader_version": "[4,)", "loader_range": "[21.1,)", "tacz_range": "[1.1.4,)"}},
    "1.21.1-fabric": {"loader": "fabric", "format": "C", "overlays": ["tab-fabric", "fabric-1.21.1"],
                      "stubs": ["fabric-intermediary"], "values": {
        "minecraft_range": ">=1.21.1 <1.21.2", "loader_range": ">=0.15.0", "tacz_range": ">=1.1.8"}},
    "26.3-neoforge": {"loader": "neoforge", "format": "D", "overlays": ["tab-26.3", "neoforge-26.3"],
                      "stubs": ["26.3"], "values": {
        **_MC_263, "loader_version": "[1,)", "loader_range": "[26.3.0.4-beta,)", "tacz_range": "[1.1.8,)"}},
    "26.3-fabric": {"loader": "fabric", "format": "D", "overlays": ["tab-26.3", "fabric-26.3"],
                    "stubs": ["26.3"], "values": {
        "minecraft_range": ">=26.3 <26.4", "loader_range": ">=0.15.0", "tacz_range": ">=1.1.8"}},
}

# Publishing (Step 5): which TaCZ project each target needs, as an mc-publish dependency line.
# Project ids read from CurseForge and Modrinth, 2026-12-01. TaCZ Reforged is not on Modrinth, so its targets
# list the normal TaCZ there (Chris, 2026-12-02); the Modrinth description says Reforged comes from CurseForge.
TACZ_DEPENDENCY = {
    "original": "tacz(required){modrinth:SzzJttH8}{curseforge:timeless-and-classics-zero}#(ignore:github)",
    "reforged": "tacz(required){modrinth:SzzJttH8}{curseforge:tacz-reforged}#(ignore:github)",
}
# target -> TaCZ project; the TaCZ jars Chris tested with came from these projects.
TARGET_TACZ = {
    "1.18.2-forge": "original", "1.19.2-forge": "original", "1.20.1-forge": "original",
    "1.20.1-fabric": "reforged", "1.21.1-neoforge": "original", "1.21.1-fabric": "reforged",
    "26.3-neoforge": "reforged", "26.3-fabric": "reforged",
}
# Quilt loads Fabric mods, so Fabric jars are tagged Quilt too.
PUBLISH_LOADERS = {"forge": ["forge"], "neoforge": ["neoforge"], "fabric": ["fabric", "quilt"]}
LOADER_NAMES = {"forge": "Forge", "neoforge": "NeoForge", "fabric": "Fabric"}

# Tags that no TaCZ version uses in its own recipes: written as a plain item in every format.
TAG_TO_ITEM = {"c:slimeballs": "minecraft:slime_ball"}
# c: tag paths whose forge: tag has another name; all other paths stay the same.
FORGE_TAG_NAMES = {"glass_blocks": "glass", "leathers": "leather", "gunpowders": "gunpowder"}

# Tags used by the own recipes of every TaCZ jar of a format (read from the jars, 2026-12-01).
# The check rejects any other tag, because it may not exist on that target.
_FORGE_TAGS = {"forge:dusts/glowstone", "forge:dusts/redstone", "forge:gems/amethyst", "forge:gems/diamond",
               "forge:gems/lapis", "forge:gems/quartz", "forge:glass", "forge:gunpowder", "forge:ingots/copper",
               "forge:ingots/gold", "forge:ingots/iron", "forge:ingots/netherite", "forge:leather",
               "forge:nuggets/iron", "forge:rods/blaze", "minecraft:logs"}
_C_TAGS = {"c:dusts/glowstone", "c:dusts/redstone", "c:gems/amethyst", "c:gems/diamond", "c:gems/lapis",
           "c:gems/quartz", "c:glass_blocks", "c:gunpowders", "c:ingots/copper", "c:ingots/gold", "c:ingots/iron",
           "c:ingots/netherite", "c:leathers", "c:nuggets/iron", "c:rods/blaze", "minecraft:logs", "minecraft:wool"}
# Attachment tags (tacz_tags/attachments) that exist in every TaCZ jar checked on 2026-12-01 (1.1.4, 1.1.8, 1.2.0, 26.3).
# TaCZ allows an attachment on a gun only if the gun's allow_attachments list names it through such a tag.
ATTACHMENT_TAGS_DIR = f"data/{MOD_ID}/tacz_tags/attachments/allow_attachments/"
KNOWN_ATTACHMENT_TAGS = {"#tacz:pistol_sight", "#tacz:pistol_muzzle", "#tacz:light_extended_mag", "#tacz:scope_scope",
                         "#tacz:scope_sight", "#tacz:muzzle", "#tacz:extended_mag", "#tacz:stock"}
KNOWN_TAGS = {
    "A": _FORGE_TAGS,
    "B": _FORGE_TAGS | {"minecraft:wool"},
    "C": _C_TAGS,
    "D": _C_TAGS | {"c:raw_materials/netherite"},
}


def find_javac():
    candidates = []
    if os.environ.get("JAVA_HOME"):
        candidates.append(Path(os.environ["JAVA_HOME"]) / "bin")
    candidates += sorted(Path("C:/Program Files/Java").glob("jdk-21*/bin"))
    candidates += sorted(Path("C:/Program Files/Java").glob("jdk-*/bin"))
    for folder in candidates:
        for name in ("javac.exe", "javac"):
            if (folder / name).exists():
                return str(folder / name)
    found = shutil.which("javac")
    if found:
        return found
    sys.exit("javac not found: install a JDK (17 or newer) or set JAVA_HOME")


def java_files(folder):
    return [str(p) for p in folder.rglob("*.java")]


def loader_sources(loader, overlays=()):
    """The Java files of a loader folder; a file of an overlay folder replaces the file of the same path."""
    files = {}
    for name in (loader, *overlays):
        folder = MV / "loaders" / name
        files.update({p.relative_to(folder): str(p) for p in folder.rglob("*.java")})
    return list(files.values())


def compile_stubs(stub_sets):
    """Compile the loader stubs plus the given stub sets (multiversion/stubs/<name>) once per run."""
    stubs_out = WORK / ("stubs-" + "-".join(stub_sets) if stub_sets else "stubs")
    if not stubs_out.exists():
        stubs_out.mkdir(parents=True)
        sources = java_files(MV / "compile-stubs")
        for name in stub_sets:
            sources += java_files(MV / "stubs" / name)
        run([find_javac(), "--release", "17", "-d", str(stubs_out)] + sources)
    return stubs_out


def compile_loader(loader, overlays=(), stub_sets=()):
    """Compile the common code and one loader's entry class once per run; return the class folder.

    Overlays (folders next to the loader's, for example neoforge-26.3) add or replace Java files for the Minecraft
    versions that need their own code, such as the creative tab; stub sets hold the compile-only stand-ins of the
    Minecraft classes that code calls.
    """
    classes_out = WORK / ("classes-" + "-".join((loader, *overlays)))
    if classes_out.exists():
        return classes_out
    stubs_out = compile_stubs(stub_sets)
    classes_out.mkdir(parents=True)
    run([find_javac(), "--release", "17", "-cp", str(stubs_out), "-d", str(classes_out)]
        + java_files(MV / "loaders" / "common") + loader_sources(loader, overlays))
    return classes_out


def fill_template(text, values):
    """Replace ${name} placeholders; fail on any placeholder without a value."""
    for name, value in values.items():
        text = text.replace("${" + name + "}", value)
    if "${" in text:
        start = text.index("${")
        raise ValueError(f"no value for {text[start:text.index('}', start) + 1]}")
    return text


def loader_metadata(name, spec):
    """Yield (path inside the jar, text) for every metadata file of the target's loader."""
    folder = MV / "loaders" / spec["loader"]
    values = {"version": VERSION, **spec["values"]}
    for path in sorted(folder.rglob("*")):
        if path.is_file() and path.suffix != ".java":
            try:
                text = fill_template(path.read_text(encoding="utf-8"), values)
            except ValueError as error:
                sys.exit(f"{name}: {path.name}: {error}")
            yield path.relative_to(folder).as_posix(), text


def run(cmd):
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        sys.exit(f"Command failed: {cmd[0]}\n{result.stdout}\n{result.stderr}")


# ---------------------------------------------------------------- content converter

def convert_tag(tag, fmt):
    if FORMATS[fmt]["tags"] == "c" or not tag.startswith("c:"):
        return tag
    path = tag[len("c:"):]
    return "forge:" + FORGE_TAG_NAMES.get(path, path)


def convert_ingredient(entry, fmt):
    """The source writes an ingredient as {"tag": "c:..."} or {"item": "id"}."""
    item = entry.get("item")
    if not isinstance(item, dict) or len(item) != 1 or not item.keys() <= {"tag", "item"}:
        raise ValueError(f"unknown ingredient {item}")
    if item.get("tag") in TAG_TO_ITEM:
        item = {"item": TAG_TO_ITEM[item["tag"]]}
    if "tag" in item:
        item = {"tag": convert_tag(item["tag"], fmt)}
    if FORMATS[fmt]["plain_ingredients"]:
        item = "#" + item["tag"] if "tag" in item else item["item"]
    return {**entry, "item": item}


def convert_recipe(text, fmt):
    recipe = json.loads(text)
    recipe["materials"] = [convert_ingredient(m, fmt) for m in recipe["materials"]]
    if not FORMATS[fmt]["group"]:
        recipe.get("result", {}).pop("group", None)
    return json.dumps(recipe, indent=2) + "\n"


def pack_meta(fmt):
    """gunpack.meta.json, with the supported Minecraft version for formats whose TaCZ reads it."""
    data = (RES / "gunpack.meta.json").read_bytes()
    if "minecraft" not in FORMATS[fmt]:
        return data
    meta = json.loads(data)
    meta.setdefault("dependencies", {})["minecraft"] = FORMATS[fmt]["minecraft"]
    return (json.dumps(meta, indent=2) + "\n").encode("utf-8")


def pack_files(fmt):
    """Yield (path inside the pack, bytes) for every file of the gun pack in the given format."""
    yield "gunpack.meta.json", pack_meta(fmt)
    recipe_dir = f"data/{MOD_ID}/{FORMATS[fmt]['recipe_dir']}/"
    for top in ("assets", "data"):
        base = RES / top / MOD_ID
        for path in sorted(base.rglob("*")):
            if not path.is_file():
                continue
            rel = f"{top}/{MOD_ID}/" + path.relative_to(base).as_posix()
            data = path.read_bytes()
            if rel.startswith(SOURCE_RECIPES):
                rel = recipe_dir + rel[len(SOURCE_RECIPES):]
                data = convert_recipe(data.decode("utf-8"), fmt).encode("utf-8")
            yield rel, data


def write_content(fmt, folder):
    shutil.rmtree(folder, ignore_errors=True)
    for rel, data in pack_files(fmt):
        path = folder / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return folder


def content_files(folder):
    """Return (path inside the pack, file path) for every file of a content folder."""
    return [(p.relative_to(folder).as_posix(), p) for p in sorted(folder.rglob("*")) if p.is_file()]


# ---------------------------------------------------------------- content check

def strip_comments(text):
    """Remove // and /* */ comments outside strings; TaCZ reads its JSON files leniently (with comments)."""
    out, i, in_string = [], 0, False
    while i < len(text):
        char = text[i]
        if in_string:
            out.append(char)
            if char == "\\":
                out.append(text[i + 1:i + 2])
                i += 1
            elif char == '"':
                in_string = False
        elif text.startswith("//", i):
            end = text.find("\n", i)
            i = len(text) if end < 0 else end
            continue
        elif text.startswith("/*", i):
            end = text.find("*/", i + 2)
            i = len(text) if end < 0 else end + 2
            continue
        else:
            out.append(char)
            in_string = char == '"'
        i += 1
    return "".join(out)


def load_json(data):
    return json.loads(strip_comments(data.decode("utf-8-sig")))


def check_content(folder, fmt):
    """Return a list of problems with a content folder; empty means it passed."""
    problems = []
    recipe_dir = f"data/{MOD_ID}/{FORMATS[fmt]['recipe_dir']}/"
    wrong_dirs = [f"data/{MOD_ID}/{d}/" for d in ("recipe", "recipes") if f"data/{MOD_ID}/{d}/" != recipe_dir]
    files = content_files(folder)
    names = {rel for rel, _ in files}
    recipes = 0
    for rel, path in files:
        if rel.startswith(tuple(wrong_dirs)):
            problems.append(f"{rel}: wrong recipe folder for format {fmt}")
        if not rel.endswith(".json"):
            continue
        try:
            data = load_json(path.read_bytes())
        except ValueError as error:
            problems.append(f"{rel}: invalid JSON ({error})")
            continue
        if rel.startswith(recipe_dir):
            recipes += 1
            problems += check_recipe(rel, data, fmt)
        if rel.startswith(f"assets/{MOD_ID}/display/ammo/"):
            slot = data["slot"].split(":", 1)[1]
            if f"assets/{MOD_ID}/textures/{slot}.png" not in names:
                problems.append(f"{rel}: slot texture {slot} missing")
    if recipes == 0:
        problems.append(f"no recipes in {recipe_dir}")
    problems += check_attachment_tags(files)
    return problems


def check_attachment_tags(files):
    """Every gun with open slots needs an allow_attachments list of known tags; no list for a gun without slots."""
    problems = []
    lists = {rel[len(ATTACHMENT_TAGS_DIR):-len(".json")]: path for rel, path in files
             if rel.startswith(ATTACHMENT_TAGS_DIR) and rel.endswith(".json")}
    for gun in gun_ids():
        slots = load_json((SOURCE_GUNS / f"{gun}_data.json").read_bytes()).get("allow_attachment_types", [])
        if slots and gun not in lists:
            problems.append(f"{gun}: has open attachment slots but no {ATTACHMENT_TAGS_DIR}{gun}.json")
        if not slots and gun in lists:
            problems.append(f"{gun}: has an allow_attachments list but no open attachment slots")
    for gun, path in lists.items():
        if gun not in gun_ids():
            problems.append(f"{gun}: allow_attachments list for an unknown gun")
            continue
        entries = load_json(path.read_bytes())
        if not entries or not set(entries) <= KNOWN_ATTACHMENT_TAGS:
            problems.append(f"{gun}: allow_attachments names unknown tags {sorted(set(entries) - KNOWN_ATTACHMENT_TAGS)}")
    return problems


def gun_ids():
    """The id of every gun in the source content, from its gun data file name."""
    return sorted(p.name[:-len("_data.json")] for p in SOURCE_GUNS.glob("*_data.json"))


def check_lang():
    """Return problems with the mod's language files: invalid, empty values, differing keys, missing gun names."""
    problems, keys = [], {}
    for name in LANG_FILES:
        try:
            data = json.loads((LANG / name).read_text(encoding="utf-8"))
        except (OSError, ValueError) as error:
            problems.append(f"{name}: {error}")
            continue
        keys[name] = set(data)
        problems += [f"{name}: {key} is empty" for key, value in data.items() if not str(value).strip()]
        if TAB_LANG_KEY not in data:
            problems.append(f"{name}: {TAB_LANG_KEY} missing")
        for gun in gun_ids():
            key = f"{SETTINGS_PREFIX}damage.{gun}"
            problems += [f"{name}: {k} missing" for k in (key, key + ".tooltip") if k not in data]
    if len(keys) == len(LANG_FILES):
        every = set.union(*keys.values())
        for name, found in keys.items():
            problems += [f"{name}: {key} missing" for key in sorted(every - found)]
    return problems


def ingredient_tag(item):
    """Return the tag an ingredient uses, or None for a plain item."""
    if isinstance(item, str):
        return item[1:] if item.startswith("#") else None
    return item.get("tag")


def check_recipe(name, recipe, fmt):
    spec = FORMATS[fmt]
    problems = []
    result = recipe.get("result", {})
    if result.get("type") == "ammo" and spec["group"] and "group" not in result:
        problems.append(f"{name}: ammo recipe without group")
    if "group" in result and not spec["group"]:
        problems.append(f"{name}: group is not used in format {fmt}")
    for material in recipe.get("materials", []):
        item = material.get("item")
        expected = str if spec["plain_ingredients"] else dict
        if not isinstance(item, expected):
            problems.append(f"{name}: ingredient not in format {fmt}: {material}")
            continue
        tag = ingredient_tag(item)
        if tag is not None and tag not in KNOWN_TAGS[fmt]:
            problems.append(f"{name}: tag {tag} not known on format {fmt}")
    return problems


# ---------------------------------------------------------------- jars

def jar_name(name):
    # Like refurbished_furniture-neoforge-26.2-1.0.25.jar (MrCrayfish): mod, loader, Minecraft, version.
    game_version, loader = name.rsplit("-", 1)
    return f"{MOD_ID}-{loader}-{game_version}-{VERSION}.jar"


def build_target(name, spec, content):
    classes = compile_loader(spec["loader"], spec.get("overlays", ()), spec.get("stubs", ()))
    jar_path = OUT / jar_name(name)
    jar_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(jar_path, "w", zipfile.ZIP_DEFLATED) as jar:
        jar.writestr("META-INF/MANIFEST.MF", "Manifest-Version: 1.0\n")
        for rel, text in loader_metadata(name, spec):
            jar.writestr(rel, text)
        for path in sorted(classes.rglob("*.class")):
            jar.write(path, path.relative_to(classes).as_posix())
        jar.write(RES / "logo.png", "logo.png")
        for lang in LANG_FILES:
            jar.write(LANG / lang, f"{LANG_DIR}/{lang}")
        index = []
        for rel, path in content_files(content):
            jar.write(path, f"{PACK_DIR}/{rel}")
            index.append(rel)
        jar.writestr(f"{PACK_DIR}.index", "\n".join(index) + "\n")
    return jar_path


def check_jar(jar_path, spec, content):
    """Return a list of problems; empty means the jar passed."""
    problems = []
    with zipfile.ZipFile(jar_path) as jar:
        names = set(jar.namelist())
        meta_name = LOADERS[spec["loader"]]["meta"]
        required = ["me/xjqsh/Fallout.class", "me/xjqsh/PackExporter.class", "me/xjqsh/Settings.class",
                    "logo.png", meta_name, f"{PACK_DIR}/gunpack.meta.json", f"{PACK_DIR}.index"]
        required += [f"{LANG_DIR}/{lang}" for lang in LANG_FILES]
        problems += [f"missing {r}" for r in required if r not in names]
        others = [loader["meta"] for loader in LOADERS.values() if loader["meta"] != meta_name]
        problems += [f"metadata of another loader: {o}" for o in others if o in names]
        if meta_name in names:
            problems += check_metadata(meta_name, jar.read(meta_name).decode("utf-8"), spec)
        for extra in LOADERS[spec["loader"]]["extra"]:
            problems += check_pack_mcmeta(jar.read(extra)) if extra in names else [f"missing {extra}"]
        if "pack.mcmeta" in names and "pack.mcmeta" not in LOADERS[spec["loader"]]["extra"]:
            problems.append("pack.mcmeta in a loader that does not use it")
        packed = {n[len(PACK_DIR) + 1:] for n in names if n.startswith(f"{PACK_DIR}/") and not n.endswith("/")}
        if packed != {rel for rel, _ in content_files(content)}:
            problems.append(f"pack in jar differs from content folder {content.name}")
        if f"{PACK_DIR}.index" in names:
            listed = jar.read(f"{PACK_DIR}.index").decode().split()
            if set(listed) != packed or len(listed) != len(packed):
                problems.append(f"index lists {len(listed)} files, jar holds {len(packed)}")
        problems += [f"stub packaged: {n}" for n in names if n.startswith(("com/tacz/", "net/"))]
        problems += check_creative_tab(names, spec)
    return problems


def check_creative_tab(names, spec):
    """Every loader has FalloutTab; only a target with overlays holds a real tab (its item list, TabItems)."""
    if "me/xjqsh/FalloutTab.class" not in names:
        return ["missing me/xjqsh/FalloutTab.class"]
    real = TAB_ITEMS in names
    if bool(spec.get("overlays")) != real:
        return [f"creative tab code {'present' if real else 'missing'}, target says overlays={spec.get('overlays')}"]
    return []


def check_pack_mcmeta(data):
    """Return problems with pack.mcmeta: valid JSON with a pack section that names its formats."""
    try:
        pack = json.loads(data.decode("utf-8")).get("pack", {})
    except ValueError as error:
        return [f"pack.mcmeta: invalid JSON ({error})"]
    if "pack_format" not in pack and "min_format" not in pack:
        return ["pack.mcmeta: no pack format"]
    return []


def check_metadata(meta_name, text, spec):
    """Return problems with a loader metadata file: placeholders left, wrong mod id, version or ranges."""
    problems = [f"{meta_name}: placeholder not replaced"] if "${" in text else []
    expected = [MOD_ID, VERSION] + [v for k, v in spec["values"].items() if k != "pack_formats"]
    if meta_name.endswith(".json"):
        try:
            meta = json.loads(text)
        except ValueError as error:
            return problems + [f"{meta_name}: invalid JSON ({error})"]
        if meta.get("entrypoints", {}).get("preLaunch") != ["me.xjqsh.Fallout"]:
            problems.append(f"{meta_name}: preLaunch entrypoint missing")
    problems += [f"{meta_name}: {value} missing" for value in expected if f'"{value}"' not in text]
    return problems


# ---------------------------------------------------------------- publishing

TAG_PATTERN = re.compile(r"v(?P<version>\d+\.\d+\.\d+)(?:-(?P<kind>alpha|beta|test)\.(?P<number>\d+))?")


def release_info(tag):
    """Read a release tag: v<version> uploads a release, -beta.N / -alpha.N a beta / alpha, -test.N nothing.

    Raise ValueError for any other tag or a version that differs from VERSION.
    """
    match = TAG_PATTERN.fullmatch(tag)
    if not match:
        raise ValueError(f"tag {tag} is not v{VERSION}, v{VERSION}-beta.N, -alpha.N or -test.N")
    if match["version"] != VERSION:
        raise ValueError(f"tag {tag} does not match the mod version {VERSION}")
    kind = match["kind"] or "release"
    suffix = f"-{kind}.{match['number']}" if match["kind"] else ""
    return {"publish": kind != "test", "version_type": kind, "suffix": suffix}


def publish_entry(name, spec, suffix=""):
    """Return the mc-publish values of one target: one upload per jar, with its own version and loaders."""
    game_version = name.split("-", 1)[0]
    loader_name = LOADER_NAMES[spec["loader"]]
    return {
        "target": name,
        "file": jar_name(name),
        # One name for all files, as MrCrayfish does; the sites show game version and loader in their own columns.
        "name": f"[UNOFFICIAL] [TACZ] Fallout Gunpack - v{VERSION}{suffix}",
        "version": f"{VERSION}{suffix}+mc{name}",
        "game_versions": game_version,
        "loaders": "\n".join(PUBLISH_LOADERS[spec["loader"]]),
        "dependencies": TACZ_DEPENDENCY[TARGET_TACZ[name]],
    }


def publish_matrix(suffix=""):
    """The GitHub Actions matrix for the release workflow, one entry per target."""
    return {"include": [publish_entry(name, spec, suffix) for name, spec in TARGETS.items()]}


def hub_dependency(name):
    """The TaCZ dependency of a target as a hub targets.json entry: slug plus its project on each platform."""
    return re.sub(r"\(required\)|#\(.*\)$", "", TACZ_DEPENDENCY[TARGET_TACZ[name]])


def branch_minecraft_version():
    """The Minecraft version this branch releases: minecraft_version in gradle.properties.

    One branch per Minecraft version (mc_1182, mc_1192, mc_1201, mc_1211, mc_263). Only this line differs
    between the branches, so a merge from mc_1211 never conflicts on it.
    """
    for line in (ROOT / "gradle.properties").read_text(encoding="utf-8").splitlines():
        if line.startswith("minecraft_version="):
            return line.split("=", 1)[1].strip()
    sys.exit("gradle.properties has no minecraft_version line")


def branch_targets():
    """Names of the targets this branch builds and releases (all loaders of its Minecraft version)."""
    version = branch_minecraft_version()
    names = [name for name in TARGETS if name.split("-", 1)[0] == version]
    if not names:
        sys.exit(f"no target for minecraft_version {version} in gradle.properties; known: "
                 f"{', '.join(sorted({n.split('-', 1)[0] for n in TARGETS}))}")
    return names


def hub_targets(release_version=VERSION, names=None):
    """The hub's dist/targets.json: one entry per jar of the branch. Each jar's version is <release>-<loader>.

    release_version is the version of the hub release (the tag's version, for example 0.2.2+1.21.1 or
    0.2.2-beta.1+1.21.1); the version of a jar has to start with it.
    """
    jars = []
    for name in names or branch_targets():
        spec = TARGETS[name]
        jars.append({
            "file": jar_name(name),
            "minecraft": [name.split("-", 1)[0]],
            "loaders": PUBLISH_LOADERS[spec["loader"]],
            "required": [hub_dependency(name)],
            "optional": [],
            "version": f"{release_version}-{spec['loader']}",
        })
    return {"jars": jars}


def write_dist(release_version=VERSION, names=None):
    """Copy the built jars to dist/ and write dist/targets.json next to them (the hub build contract)."""
    names = names or branch_targets()
    dist = ROOT / "dist"
    shutil.rmtree(dist, ignore_errors=True)
    dist.mkdir()
    for name in names:
        shutil.copy2(OUT / jar_name(name), dist / jar_name(name))
    data = hub_targets(release_version, names)
    (dist / "targets.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def report(label, problems):
    """Print the result of one check; return True if it failed."""
    print(f"{'OK  ' if not problems else 'FAIL'} {label}")
    for problem in problems:
        print(f"     - {problem}")
    return bool(problems)


def main():
    args = sys.argv[1:]
    if args == ["version"]:
        print(VERSION)
        return
    if args[:1] == ["release-info"] and len(args) == 2:
        try:
            info = release_info(args[1])
        except ValueError as error:
            sys.exit(str(error))
        print(f"publish={str(info['publish']).lower()}")
        print(f"version_type={info['version_type']}")
        print(f"matrix={json.dumps(publish_matrix(info['suffix']))}")
        return
    if args == ["publish-matrix"]:
        print(json.dumps(publish_matrix()))
        return
    unknown = [a for a in args if a != "content" and a not in TARGETS]
    if unknown:
        sys.exit(f"unknown target {', '.join(unknown)}; known: content, {', '.join(TARGETS)}")
    targets = [a for a in args if a in TARGETS] if args else branch_targets()
    shutil.rmtree(WORK, ignore_errors=True)
    failed_formats = set()
    for fmt in FORMATS:
        folder = write_content(fmt, CONTENT / fmt)
        if report(f"content {fmt}", check_content(folder, fmt)):
            failed_formats.add(fmt)
    failed = report("language files", check_lang()) or bool(failed_formats)
    for name in targets:
        spec = TARGETS[name]
        if spec["format"] in failed_formats:
            print(f"SKIP {name}: content {spec['format']} failed")
            continue
        content = CONTENT / spec["format"]
        jar_path = build_target(name, spec, content)
        failed = report(jar_path.name, check_jar(jar_path, spec, content)) or failed
    shutil.rmtree(WORK, ignore_errors=True)
    if not failed and not args:
        # The hub release version comes from the workflow (RELEASE_VERSION, for example 0.2.1-beta.1).
        write_dist(os.environ.get("RELEASE_VERSION") or VERSION)
        print("OK   dist/ and targets.json")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
