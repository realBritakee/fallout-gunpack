# TASKS

Status: IN PROGRESS
Task: Fallout Gunpack for every TaCZ version
Plan step: Step 2 in PLAN.md, built and tested; waiting for Chris's "continue" for Step 3
Updated: 2026-12-01

## Current step: Shared content and the format converter
Done when: one command produces the content for all four formats (A, B, C, D) and the check passes.

Format facts (read from the 12g recipe and all default-pack recipes of each TaCZ jar in Downloads, 2026-12-01):
A (1.18.2/1.19.2 TaCZ 1.1.4): `recipes/`, `{"tag": "forge:..."}`, no `group`. B (1.20.1 TaCZ 1.1.8/1.2.0, Forge and Fabric): like A plus `group`. C (1.21.1): `recipe/`, `{"tag": "c:..."}`, `group`. D (26.3): like C, ingredient as `"#c:..."` or `"item_id"`.
Tag names c: -> forge: `glass_blocks`->`glass`, `leathers`->`leather`, `gunpowders`->`gunpowder`, the rest keep their path. `c:slimeballs` is in no TaCZ recipe of any version -> written as `minecraft:slime_ball` everywhere.

- [x] Build: converter writes the content for A, B, C, D into `build/multiversion/content/<format>/` from `src/main/resources` (format C stays the source)
- [x] Build: content check per format (recipe folder, ingredient style, `group` present/absent, only tags the TaCZ jars of that format use, every JSON valid, read with comments like TaCZ does); the jar build packs from the checked content
- [x] Build: unit tests for the converter in `multiversion/test_build.py` (each format, unknown tag, wrong style, group in A, comments, broken recipe)
- [x] Test: `python multiversion/build.py` -> `OK content A/B/C/D`, `OK tacz_fallout-0.2.0+mc26.3-neoforge.jar`, exit 0 (2026-12-01). First run failed with exit 1 on commented gun JSON, so a failing check does stop the build. `python -m unittest discover multiversion` -> 12 tests OK (one test breaks a recipe and expects the check to fail). The new 26.3 jar holds exactly the same files and bytes as the Step 1 jar, only the index order differs (same file set).
- Note: `c:rods/wooden` was dropped from the 26.3 tag list (no 26.3 TaCZ recipe uses it); our recipes do not use it.

## Ruled out (with why)
- TaCZ `registerExportResource` from our mod -> Reforged 26.3 never exported our pack (only on first load, and it reads via our class from TaCZ's module); the mod now copies its pack into `<game>/tacz/fallout_gunpack` itself (`PackExporter`, file list in `fallout_gunpack.index`).
- Tag `c:slimeballs` in 26.3 recipes -> does not exist there and broke world loading; format D maps it to `minecraft:slime_ball` (as Reforged does), and the check rejects unknown tags.

## Next
- [ ] Step 3: All loaders for 1.21.1 and 26.3

## Later
- Add a 1.20.1 NeoForge target (TaCZ Reforged `tacz-neoforge-1.20.1-1.1.8-hotfix2.jar` exists); needs Chris's OK to add to PLAN.md, planned for Step 4.
- Issue #2: attachments do not fit the guns.
- Test instances ready in CurseForge: 1.18.2/1.19.2/1.20.1/1.21.1/26.3 Forge, 1.20.1/1.21.1/26.3 Fabric, 1.20.1/26.3 NeoForge, each with its TaCZ jar. 1.18.2 and 1.19.2 Fabric have no TaCZ and are not needed.

## Done
- [x] Step 1: Prove the riskiest target (26.3 NeoForge, Reforged) (proof: `python multiversion/build.py` builds `tacz_fallout-0.2.0+mc26.3-neoforge.jar` and its check passes, exit 0; in-game Chris saw the Fallout guns, tested them and "everything works", confirmed by Chris 2026-12-01)
- [x] Side task: 0.1.2 for 1.21.1 NeoForge (ammo group, damage, pack info, flat ammo icons), confirmed in-game by Chris, committed as 1936915 (not pushed)
