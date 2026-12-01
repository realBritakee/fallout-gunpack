"""Build the Fallout Gunpack content for every format and the jars for every target, and check them.

Usage:  python multiversion/build.py                  content for all formats, all jars
        python multiversion/build.py content          content for all formats only
        python multiversion/build.py 26.3-neoforge    content for all formats, one jar
Tests:  python -m unittest discover multiversion

Output: build/multiversion/content/<format>/          the gun pack in format A, B, C or D
        build/multiversion/tacz_fallout-<version>+mc<target>.jar
Exits non-zero if a build or a check fails.
"""
import json
import os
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

VERSION = "0.2.0"
MOD_ID = "tacz_fallout"
PACK_DIR = "assets/tacz_fallout/custom/fallout_gunpack"
SOURCE_RECIPES = f"data/{MOD_ID}/recipe/"

# Content formats (see PLAN.md). The source in src/main/resources is format C.
FORMATS = {
    "A": {"recipe_dir": "recipes", "tags": "forge", "group": False, "plain_ingredients": False},
    "B": {"recipe_dir": "recipes", "tags": "forge", "group": True, "plain_ingredients": False},
    "C": {"recipe_dir": "recipe", "tags": "c", "group": True, "plain_ingredients": False},
    "D": {"recipe_dir": "recipe", "tags": "c", "group": True, "plain_ingredients": True},
}

# target name -> loader stub folder and content format
TARGETS = {
    "26.3-neoforge": {"loader": "neoforge", "format": "D"},
}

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


def compile_loader(loader):
    javac = find_javac()
    stubs_out = WORK / "stubs"
    classes_out = WORK / f"classes-{loader}"
    for folder in (stubs_out, classes_out):
        shutil.rmtree(folder, ignore_errors=True)
        folder.mkdir(parents=True)
    run([javac, "--release", "17", "-d", str(stubs_out)] + java_files(MV / "compile-stubs"))
    run([javac, "--release", "17", "-cp", str(stubs_out), "-d", str(classes_out)]
        + java_files(MV / "loaders" / "common") + java_files(MV / "loaders" / loader))
    return classes_out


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


def pack_files(fmt):
    """Yield (path inside the pack, bytes) for every file of the gun pack in the given format."""
    yield "gunpack.meta.json", (RES / "gunpack.meta.json").read_bytes()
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

def build_target(name, spec, content):
    classes = compile_loader(spec["loader"])
    jar_path = OUT / f"{MOD_ID}-{VERSION}+mc{name}.jar"
    jar_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(jar_path, "w", zipfile.ZIP_DEFLATED) as jar:
        jar.writestr("META-INF/MANIFEST.MF", "Manifest-Version: 1.0\n")
        for path in sorted((MV / "targets" / name).rglob("*")):
            if path.is_file():
                text = path.read_text(encoding="utf-8").replace("${version}", VERSION)
                jar.writestr(path.relative_to(MV / "targets" / name).as_posix(), text)
        for path in sorted(classes.rglob("*.class")):
            jar.write(path, path.relative_to(classes).as_posix())
        jar.write(RES / "logo.png", "logo.png")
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
        required = ["me/xjqsh/Fallout.class", "me/xjqsh/PackExporter.class", "logo.png",
                    f"{PACK_DIR}/gunpack.meta.json", f"{PACK_DIR}.index"]
        if spec["loader"] == "neoforge":
            required.append("META-INF/neoforge.mods.toml")
        problems += [f"missing {r}" for r in required if r not in names]
        packed = {n[len(PACK_DIR) + 1:] for n in names if n.startswith(f"{PACK_DIR}/") and not n.endswith("/")}
        if packed != {rel for rel, _ in content_files(content)}:
            problems.append(f"pack in jar differs from content folder {content.name}")
        if f"{PACK_DIR}.index" in names:
            listed = jar.read(f"{PACK_DIR}.index").decode().split()
            if set(listed) != packed or len(listed) != len(packed):
                problems.append(f"index lists {len(listed)} files, jar holds {len(packed)}")
        problems += [f"stub packaged: {n}" for n in names if n.startswith(("com/tacz/", "net/"))]
        meta = jar.read(next(n for n in names if n.endswith("mods.toml"))).decode()
        if "${version}" in meta:
            problems.append("version placeholder not replaced")
    return problems


def report(label, problems):
    """Print the result of one check; return True if it failed."""
    print(f"{'OK  ' if not problems else 'FAIL'} {label}")
    for problem in problems:
        print(f"     - {problem}")
    return bool(problems)


def main():
    args = sys.argv[1:]
    unknown = [a for a in args if a != "content" and a not in TARGETS]
    if unknown:
        sys.exit(f"unknown target {', '.join(unknown)}; known: content, {', '.join(TARGETS)}")
    targets = [a for a in args if a in TARGETS] if args else list(TARGETS)
    failed_formats = set()
    for fmt in FORMATS:
        folder = write_content(fmt, CONTENT / fmt)
        if report(f"content {fmt}", check_content(folder, fmt)):
            failed_formats.add(fmt)
    failed = bool(failed_formats)
    for name in targets:
        spec = TARGETS[name]
        if spec["format"] in failed_formats:
            print(f"SKIP {name}: content {spec['format']} failed")
            continue
        content = CONTENT / spec["format"]
        jar_path = build_target(name, spec, content)
        failed = report(jar_path.name, check_jar(jar_path, spec, content)) or failed
    shutil.rmtree(WORK, ignore_errors=True)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
