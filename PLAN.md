# PLAN: Fallout Gunpack for every TaCZ version

Updated: 2026-12-01

## Goal
Players on any Minecraft version that has TaCZ (original TaCZ or TaCZ Reforged/Refabricated) can use the Fallout Gunpack. Chris publishes all versions to CurseForge and Modrinth with one GitHub release instead of uploading every file by hand.

## Version 1
- One shared set of gun content (models, sounds, textures, gun data, damage, recipes), the same as 0.1.2.
- One jar per target below, each loads in its game and shows all guns, ammo and the scope with working recipes.
- One GitHub release builds every jar and uploads it to CurseForge, Modrinth and the GitHub release page.

Targets (from the TaCZ jars in Downloads):

| Minecraft | Loader | TaCZ | Content format |
|---|---|---|---|
| 1.18.2 | Forge | 1.1.4 | A: `recipes/`, `forge:` tags, no ammo workbench |
| 1.19.2 | Forge | 1.1.4 | A |
| 1.20.1 | Forge, Fabric (+Quilt) | 1.1.8 and 1.2.0 | B: `recipes/`, `forge:` tags, `group` |
| 1.21.1 | NeoForge | 1.2.0 | C: `recipe/`, `c:` tags, `group` (today's 0.1.2) |
| 1.21.1 | Fabric (+Quilt) | 1.1.8 Reforged | C |
| 26.3 | NeoForge, Fabric (+Quilt) | 1.1.8 Reforged | D: like C, but ingredients written as `"#c:..."` |

Forge is supported up to 1.20.1 only; 1.21.1 and newer get NeoForge and Fabric. No NeoForge jar for 1.20.1 (Chris, 2026-12-01).

## Out of scope
- New guns, new models.
- Reforged's other versions (1.21.11, 26.1.x, 26.2); can be added later as new rows.
- Fixing "attachments do not fit the guns" (issue #2); separate task.

## Assumptions
- Quilt players use the Fabric jar (Quilt loads Fabric mods); it is tagged Quilt on upload.
- All targets get the same version number and the same balance.
- Chris creates the CurseForge and Modrinth API tokens himself and stores them as GitHub secrets; I never see them.
- Modrinth project page is created by Chris (needed once before the first upload).

## Technical decisions
- **Content written once, converted per format.** The source content stays in one folder in format C. A small build script writes format A, B and D from it (recipe folder name, tag names, `group`, ingredient style). Why: no copied files to keep in sync.
- **Tiny loader stub instead of a full Minecraft mod per version.** The only code is one class that calls TaCZ's `ResourceManager.registerExtraGunPack` / `registerExportResource`. This API is identical in all checked TaCZ jars (1.1.4, 1.1.8, 1.2.0, 26.3). The stub needs no Minecraft classes, so it does not need a Minecraft dev setup per version. Per target only the metadata file differs (`mods.toml`, `neoforge.mods.toml`, `fabric.mod.json`).
- **Java 17 bytecode** for all stubs, so 1.18.2 (Java 17) and 26.3 (Java 25) both run it.
- **Upload with GitHub Actions** and the `mc-publish` action (used by many mods to publish one build to CurseForge, Modrinth and GitHub at once). One release tag = all jars uploaded.
- Learned from multi-version mods (Architectury, Stonecutter setups): keep one code base and put differences in small per-target files; adopt that. Avoid a full Architectury/Stonecutter setup: overkill for a mod with one class.
- **Repeatable test:** one command builds all jars and checks each one: right metadata, all JSON valid, every recipe in the right format for its target, every referenced model, texture and sound present.

## Risks and unknowns
- **TaCZ 1.1.x reads a gunpack from inside a mod jar differently than 1.2.0** (1.2.0 reads normal mod resources, 1.1.x a `custom/` pack folder). Unverified until Step 1 runs in the game. Riskiest point, so it comes first.
- The pack's gun data uses 1.2-era fields; older TaCZ 1.1.4 may ignore or reject some (damage, attachments, display). Unverified.
- TaCZ Reforged has no public source; everything is read from its jars.
- Fabric and old Forge may need the stub class in a loader-specific form (Fabric entrypoint vs Forge `@Mod`). Unverified for each loader.
- 26.x Minecraft and loader metadata formats may differ from 1.21.1. Unverified.
- `mc-publish` options and CurseForge game-version names for 26.3 must be checked in its current docs before Step 5.
- Testing 11 jars in the game takes time; Chris needs one CurseForge instance per target.

## Steps
Progress is not tracked here, only in `TASKS.md`.

### Step 1: Prove the riskiest target (26.3 NeoForge, Reforged)
- Goal: a jar that loads the Fallout pack in TaCZ Reforged 26.3 NeoForge, using the stub idea.
- Done when: in a 26.3 NeoForge instance the guns, ammo icons and recipes appear and a gun shoots.

### Step 2: Shared content and the format converter
- Goal: one content folder; the build writes formats A, B, C, D; the test command checks them.
- Done when: one command produces the content for all four formats and the check passes.

### Step 3: All loaders for 1.21.1 and 26.3
- Goal: NeoForge, Forge and Fabric jars for 1.21.1 and 26.3.
- Done when: each jar loads in its instance with guns and recipes (Chris checks).

### Step 4: Older versions (1.20.1, 1.19.2, 1.18.2)
- Goal: Forge and Fabric jars for 1.20.1, Forge jars for 1.19.2 and 1.18.2.
- Done when: each jar loads in its instance with guns and recipes (Chris checks).

### Step 5: One-click publishing
- Goal: a GitHub Actions workflow that builds every jar on a release and uploads them to CurseForge, Modrinth and GitHub with the right versions and loaders.
- Done when: a test release uploads all files (first as a draft or to a test project), and the file list on CurseForge and Modrinth shows every version and loader.

### Step 6: Settings, shown in Dungeon Config (added 2026-12-01 with Chris's OK)
- Goal: players and server owners can change the Fallout Gunpack in a settings menu: pack on/off, recipes on/off (guns, ammo, scope), damage per gun plus one damage multiplier for all Fallout guns on top (Chris, 2026-12-01). With Almanac/Dungeon Config installed the settings show in its "Dungeon Configs" menu next to TaCZ; without them the mod works as today and the settings stay in a file.
- How (read from the Dungeon Config 1.21.1/26.3 NeoForge jars, 2026-12-01): Dungeon Config shows every mod that registers a normal NeoForge config (`ModConfigSpec`); that is why TaCZ appears and we do not. So no hard link to Dungeon Config or Almanac is needed: we register our own config, of the "startup" kind (read before the pack is copied, the tab TaCZ also uses).
- Settings take effect at the next game start: when the mod copies its pack into `tacz/fallout_gunpack`, it writes the chosen damage into the gun files, leaves out switched-off recipes, or, with the pack off, removes only its own `tacz/fallout_gunpack` folder.
- Every setting has a name and description in English and German language files; defaults equal today's pack, so nothing changes without configuration.
- Settings logic (names, defaults, ranges, applying them to the pack) is shared code for all loaders; only registering the config is per loader. NeoForge first (1.21.1, 26.3). Forge and Fabric read the same settings from a plain config file; whether Dungeon Config exists for Forge/Fabric is unverified (only NeoForge jars checked), so they get its menu only if it does.
- Build change: the NeoForge part needs NeoForge's config classes to compile; the build uses the NeoForge jar from the local game install (compile only, never packaged); in Step 5 the workflow downloads it.
- Almanac ships Dungeon Config inside its jar (`META-INF/jarjar/DungeonConfig-...jar`, Chris tested 2026-12-01), and Dungeon Config alone is enough. Our mod links to neither, so all cases work: Almanac only, Dungeon Config only, both, or none.
- Done when: in 1.21.1 and 26.3 NeoForge, tested with Almanac only, with Dungeon Config only and with neither, "Fallout Gunpack" shows (when one is installed) with its settings; changing damage, switching gun recipes off and switching the pack off each work after a restart (Chris checks); without Dungeon Config the game still loads; Forge and Fabric still load with default settings.
- Unverified: whether a server's settings reach players' games in multiplayer (TaCZ syncs gun data from the server; to test).

### Step 7: Docs and release
- Goal: README with a version table, where to craft what, how to change damage; changelog; release 0.2.0.
- Done when: the release is live on both sites.

### Step 8: Own creative tab "Fallout Gunpack" (added 2026-12-01 with Chris's OK)
- Goal: on targets without TaCZ's per-pack side tabs (TaCZ Reforged/1.1.x), a creative tab with all Fallout guns, ammo and the scope.
- Done when: the tab shows in the creative inventory on 26.3 NeoForge, then on the other Reforged targets.
- Note: needs real Minecraft code per version and loader (not the stub-only approach), so it comes after the release; decide per target whether the effort is worth it.
