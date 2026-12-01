# TASKS

Status: IN PROGRESS
Task: Fallout Gunpack for every TaCZ version
Plan step: Step 4 in PLAN.md, built and tested; waiting for Chris's "continue" for Step 5
Updated: 2026-12-01

## Current step
None. Next is Step 5.

## Ruled out (with why)
- TaCZ `registerExportResource` from our mod -> Reforged 26.3 never exported our pack (only on first load, and it reads via our class from TaCZ's module); the mod now copies its pack into `<game>/tacz/fallout_gunpack` itself (`PackExporter`, file list in `fallout_gunpack.index`).
- Tag `c:slimeballs` in 26.3 recipes -> does not exist there and broke world loading; format D maps it to `minecraft:slime_ball` (as Reforged does), and the check rejects unknown tags.

## Known issues (not ours)
- TaCZ Fabric (1.21.1): shoot/aim keys do nothing while they share the left/right mouse button with break/place; on side mouse buttons they work. TaCZ input handling, our jar has no input code.

## Next
- [ ] Step 5: One-click publishing
- [ ] Step 6: Settings, shown in Dungeon Config (approved by Chris 2026-12-01; damage per gun plus a multiplier)

## Later
- Test instances (Chris, 2026-12-01): Dungeon Config added wherever it exists, Cloth Config API in the others (TaCZ shows its settings through it). For Step 6: settings in the Cloth Config menu on targets without Dungeon Config needs Chris's OK to add to PLAN.md.
- 26.3 and 1.21.1 Forge targets removed (Chris, 2026-12-01: Forge only up to 1.20.1, no 1.20.1 NeoForge); both old jars were deleted from `build/multiversion`.
- Issue #2: attachments do not fit the guns.
- Test instances ready in CurseForge: 1.18.2/1.19.2/1.20.1/1.21.1/26.3 Forge, 1.20.1/1.21.1/26.3 Fabric, 1.20.1/26.3 NeoForge, each with its TaCZ jar. 1.18.2 and 1.19.2 Fabric have no TaCZ and are not needed.
- Old `tacz_fallout-0.1.2.jar` from the "Fallout Gunpack" instance is in `Downloads/old-fallout-jars`.

## Done
- [x] Step 4: Older versions (proof: `python multiversion/build.py` -> `OK` for content A/B/C/D and all 8 jars, exit 0; 20 unit tests OK; in game Chris confirmed Forge 1.18.2/1.19.2/1.20.1, Fabric 1.20.1/1.21.1/26.3 and NeoForge 1.21.1/26.3 all work, 2026-12-01). Facts: every old TaCZ scans the game's `tacz` folder; only TaCZ 1.2.0 on 1.21.1 checks the pack's Minecraft version; Forge 40 (1.18.2) needs a no-argument constructor, Forge 43+ prefers the loading-context one (the entry class has both). Targets: Forge up to 1.20.1 only, NeoForge from 1.21.1, Fabric 1.20.1+.
- [x] Step 3: All loaders for 1.21.1 and 26.3 (proof: `python multiversion/build.py` -> `OK` for content A/B/C/D and all six jars, exit 0; 18 unit tests OK; in game Chris confirmed 1.21.1 NeoForge/Forge/Fabric and 26.3 NeoForge/Forge/Fabric: guns work, no warnings, 2026-12-01). Facts: Forge entry `@Mod` with an `FMLJavaModLoadingContext` constructor; Fabric entry in `preLaunch`; Forge jars need `pack.mcmeta` (else "failed to load a valid ResourcePackInfo"); TaCZ 1.2.0 needs `"dependencies": {"minecraft": "[1.21.1]"}` in `gunpack.meta.json` (else a chat warning). Metadata is one template per loader in `multiversion/loaders/<loader>`, values per target in `TARGETS`.
- [x] Step 2: Shared content and the format converter (proof: `python multiversion/build.py` -> `OK content A/B/C/D` and the 26.3 jar, exit 0; 12 unit tests OK; a broken recipe makes the check fail, 2026-12-01). Format facts: A (1.18.2/1.19.2) `recipes/`, `forge:` tags, no `group`; B (1.20.1) like A plus `group`; C (1.21.1) `recipe/`, `c:` tags, `group`; D (26.3) like C with `"#c:..."` ingredients. `c:slimeballs` is written as `minecraft:slime_ball` everywhere.
- [x] Step 1: Prove the riskiest target (26.3 NeoForge, Reforged) (proof: `python multiversion/build.py` builds `tacz_fallout-0.2.0+mc26.3-neoforge.jar` and its check passes, exit 0; in-game Chris saw the Fallout guns, tested them and "everything works", confirmed by Chris 2026-12-01)
- [x] Side task: 0.1.2 for 1.21.1 NeoForge (ammo group, damage, pack info, flat ammo icons), confirmed in-game by Chris, committed as 1936915 (not pushed)
