"""Build the Fallout Gunpack jars for every target and check them.

Usage:  python multiversion/build.py            build and check all targets
        python multiversion/build.py 26.3-neoforge   build and check one target

Output: build/multiversion/tacz_fallout-<version>+mc<target>.jar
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

VERSION = "0.2.0"
MOD_ID = "tacz_fallout"
PACK_DIR = "assets/tacz_fallout/custom/fallout_gunpack"

# target name -> loader stub folder and content format (see PLAN.md: A, B, C, D)
TARGETS = {
    "26.3-neoforge": {"loader": "neoforge", "format": "D"},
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


# Tags that do not exist on a target: replaced by a plain item there.
TAG_TO_ITEM = {
    "D": {"c:slimeballs": "minecraft:slime_ball"},
}
# Tags known to exist on a target (taken from the TaCZ jar's own recipes); the check rejects others.
KNOWN_TAGS = {
    "D": {"c:dusts/glowstone", "c:dusts/redstone", "c:gems/amethyst", "c:gems/diamond", "c:gems/lapis",
          "c:gems/quartz", "c:glass_blocks", "c:gunpowders", "c:ingots/copper", "c:ingots/gold",
          "c:ingots/iron", "c:ingots/netherite", "c:leathers", "c:nuggets/iron", "c:raw_materials/netherite",
          "c:rods/blaze", "c:rods/wooden", "minecraft:logs", "minecraft:wool"},
}


def convert_ingredient(entry, fmt):
    """Format D (TaCZ Reforged 26.x) writes an ingredient as a plain string: "#tag" or "item_id"."""
    item = entry.get("item")
    if fmt != "D" or not isinstance(item, dict):
        return entry
    if "tag" in item and item["tag"] in TAG_TO_ITEM.get(fmt, {}):
        return {**entry, "item": TAG_TO_ITEM[fmt][item["tag"]]}
    if "tag" in item:
        return {**entry, "item": "#" + item["tag"]}
    if "item" in item:
        return {**entry, "item": item["item"]}
    raise ValueError(f"unknown ingredient {item}")


def convert_recipe(text, fmt):
    recipe = json.loads(text)
    recipe["materials"] = [convert_ingredient(m, fmt) for m in recipe["materials"]]
    return json.dumps(recipe, indent=2) + "\n"


def pack_files(fmt):
    """Yield (path inside the pack, bytes) for every file of the gun pack."""
    yield "gunpack.meta.json", (RES / "gunpack.meta.json").read_bytes()
    for top in ("assets", "data"):
        base = RES / top / MOD_ID
        for path in sorted(base.rglob("*")):
            if not path.is_file():
                continue
            rel = f"{top}/{MOD_ID}/" + path.relative_to(base).as_posix()
            data = path.read_bytes()
            if rel.startswith(f"data/{MOD_ID}/recipe/"):
                data = convert_recipe(data.decode("utf-8"), fmt).encode("utf-8")
            yield rel, data


def build_target(name, spec):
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
        for rel, data in pack_files(spec["format"]):
            jar.writestr(f"{PACK_DIR}/{rel}", data)
            index.append(rel)
        jar.writestr(f"{PACK_DIR}.index", "\n".join(index) + "\n")
    return jar_path


def check_jar(jar_path, spec):
    """Return a list of problems; empty means the jar passed."""
    problems = []
    with zipfile.ZipFile(jar_path) as jar:
        names = set(jar.namelist())
        required = ["me/xjqsh/Fallout.class", "me/xjqsh/PackExporter.class", "logo.png",
                    f"{PACK_DIR}/gunpack.meta.json", f"{PACK_DIR}.index"]
        if f"{PACK_DIR}.index" in names:
            listed = jar.read(f"{PACK_DIR}.index").decode().split()
            problems += [f"index lists missing file {f}" for f in listed if f"{PACK_DIR}/{f}" not in names]
            packed = [n for n in names if n.startswith(f"{PACK_DIR}/") and not n.endswith("/")]
            if len(listed) != len(packed):
                problems.append(f"index lists {len(listed)} files, jar holds {len(packed)}")
        if spec["loader"] == "neoforge":
            required.append("META-INF/neoforge.mods.toml")
        problems += [f"missing {r}" for r in required if r not in names]
        problems += [f"stub packaged: {n}" for n in names if n.startswith(("com/tacz/", "net/"))]
        for name in sorted(n for n in names if n.startswith(f"{PACK_DIR}/data/{MOD_ID}/recipe/")):
            problems += check_recipe(name, jar.read(name), spec["format"])
        for name in sorted(n for n in names if n.startswith(f"{PACK_DIR}/assets/{MOD_ID}/display/ammo/")):
            slot = json.loads(jar.read(name))["slot"].split(":", 1)[1]
            if f"{PACK_DIR}/assets/{MOD_ID}/textures/{slot}.png" not in names:
                problems.append(f"{name}: slot texture {slot} missing")
        meta = jar.read(next(n for n in names if n.endswith("mods.toml"))).decode()
        if "${version}" in meta:
            problems.append("version placeholder not replaced")
    return problems


def check_recipe(name, data, fmt):
    try:
        recipe = json.loads(data)
    except ValueError as error:
        return [f"{name}: invalid JSON ({error})"]
    problems = []
    if recipe.get("result", {}).get("type") == "ammo" and fmt in ("B", "C", "D") and "group" not in recipe["result"]:
        problems.append(f"{name}: ammo recipe without group")
    for material in recipe.get("materials", []):
        item = material.get("item")
        if fmt == "D" and not isinstance(item, str):
            problems.append(f"{name}: ingredient not in format D: {material}")
        elif fmt in KNOWN_TAGS and isinstance(item, str) and item.startswith("#") \
                and item[1:] not in KNOWN_TAGS[fmt]:
            problems.append(f"{name}: tag {item} not known on this target")
    return problems


def main():
    wanted = sys.argv[1:] or list(TARGETS)
    failed = False
    for name in wanted:
        if name not in TARGETS:
            sys.exit(f"unknown target {name}; known: {', '.join(TARGETS)}")
        jar_path = build_target(name, TARGETS[name])
        problems = check_jar(jar_path, TARGETS[name])
        status = "OK  " if not problems else "FAIL"
        print(f"{status} {jar_path.name}")
        for problem in problems:
            print(f"     - {problem}")
        failed = failed or bool(problems)
    shutil.rmtree(WORK, ignore_errors=True)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
