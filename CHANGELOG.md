# Changelog
All notable changes to the Fallout Gunpack port will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.2.2] - 2026-12-02 - creative tab

### Added
- Creative tab "Fallout Gunpack" (guns, ammo, scope; items also stay in TaCZ's tabs), for versions where TaCZ has no pack filter. Setting `general.creative_tab` (default on, English and German texts). Written for every target without TaCZ's own pack filter: 26.3 NeoForge and Fabric, 1.21.1 Fabric, 1.20.1 Fabric and Forge, 1.19.2 Forge, 1.18.2 Forge (1.21.1 NeoForge keeps TaCZ's own tab). 38 unit tests and the build for all 8 jars pass; every tab compiles against the real game jars; confirmed in game on 26.3 NeoForge only so far.

## [0.2.1] - 2026-12-01 - attachments fit the guns (issue #2)

### Added
- Attachment lists `tacz_tags/attachments/allow_attachments/<gun>.json` for the 10mm Pistol, Assault Rifle, Laser Pistol, Laser Rifle and Gauss Rifle; TaCZ allows nothing on a gun without its list. Slot types in the gun data trimmed to match.
- Setting `general.attachments` (default on, English and German texts); off leaves the lists out.
- `build.py` checks that every gun with slots has a list naming only known tags; the settings test covers the new switch. 33 unit tests and the build for all 8 jars pass.

### Fixed
- Silenced shots of the 10mm Pistol and Assault Rifle were silent: their display files now name the existing silenced sounds (`silence`, `silence_3p`).

### Open
- Confirmed in game by Chris: attachments fit on NeoForge, Forge and Fabric (lists under `tacz_fallout` work), silenced sound correct. Setting off removes attachments on 26.3 NeoForge and 1.19.2 Forge (Chris). 0.2.1 is not released.

## [Unreleased] - 2026-12-01 - release 0.2.0 published, tidier file names

### Added
- 0.2.0 is live: GitHub release v0.2.0, all 8 files on Modrinth and approved on CurseForge (workflow run 46720258609, Chris checked both sites).

### Changed
- Uploads from the next release on all share one name, `[UNOFFICIAL] [TACZ] Fallout Gunpack - v<version>`, and jars are `tacz_fallout-<loader>-<minecraft>-<version>.jar`, as MrCrayfish does ([build.py](multiversion/build.py)); 31 tests and the build pass.

### Open
- Next: Step 8, own creative tab. (CurseForge lists TaCZ and TaCZ Reforged as required dependencies, checked by Chris.)

## [0.2.0] - 2026-12-01 - every TaCZ version

Summary of the four Unreleased entries below, written as the release notes.

### Added
- Jars for Forge 1.18.2, 1.19.2 and 1.20.1, NeoForge 1.21.1 and 26.3, and Fabric (also Quilt) 1.20.1, 1.21.1 and 26.3: 8 jars from one shared pack, each confirmed in game by Chris.
- Settings in `config/tacz_fallout-startup.toml`: pack on/off, gun/ammo/scope recipes on/off, close-range damage per gun and one damage multiplier. On NeoForge they show in the Dungeon Configs menu (Dungeon Config or Almanac, neither required); English and German names.
- [README.md](README.md): version table with jar names and the TaCZ each needs, crafting per TaCZ version (1.1.4 crafts everything at the Gun Smith Table, read from its jar), how to change damage.

### Changed
- The mod keeps its own copy of the pack in `<game>/tacz/fallout_gunpack` and rewrites it at every start from the settings.
- Forge is supported up to 1.20.1 only; 1.21.1 and newer use NeoForge or Fabric.

### Open
- Release not published yet: needs the `v0.2.0` GitHub release (Step 7). CurseForge accepting `26.3` and the TaCZ dependency slugs is unverified until then.
- Unverified: a server's settings reaching players in multiplayer.

## [Unreleased] - 2026-12-01 - settings

### Added
- Settings for every loader in `config/tacz_fallout-startup.toml`: pack on/off, gun/ammo/scope recipes on/off, damage per gun and a damage multiplier ([Settings.java](multiversion/loaders/common/me/xjqsh/Settings.java)). Applied when the pack is copied into the `tacz` folder.
- NeoForge registers them as a startup config, so Dungeon Config and Almanac show them; numbers are text boxes. English and German names in [multiversion/lang](multiversion/lang).
- Release workflow that uploads every jar to Modrinth, CurseForge and GitHub; the tag decides release, beta, alpha or build only.
- 31 unit tests, including Java tests for damage scaling and the settings file.

### Tested
- Chris, in game: 1.21.1 and 26.3 NeoForge with Dungeon Config, with Almanac only and with neither; damage, recipes off and pack off work; Forge and Fabric load.

### Unverified
- Whether a server's settings reach players in multiplayer.

## [Unreleased] - 2026-12-01 - older versions (1.18.2, 1.19.2, 1.20.1)

### Added
- Jars for Forge 1.18.2, 1.19.2 and 1.20.1 and Fabric 1.20.1 (targets in [multiversion/build.py](multiversion/build.py)); confirmed in game by Chris.
- Forge entry class has a no-argument constructor too, because Forge 1.18.2 calls only that one ([Fallout.java](multiversion/loaders/forge/me/xjqsh/Fallout.java)).
- Unit tests for the old targets' formats and both Forge constructors (20 tests).

### Changed
- Forge is supported up to 1.20.1 only: the 1.21.1 and 26.3 Forge jars were dropped, and there is no 1.20.1 NeoForge jar (Chris's decision). 8 jars in total.

### Open
- Step 5: one-click publishing. Step 6 may show settings in Cloth Config where Dungeon Config does not exist (needs Chris's OK).

## [Unreleased] - 2026-12-01 - all loaders for 1.21.1 and 26.3

### Added
- Forge and Fabric jars for 1.21.1 and 26.3, plus a 1.21.1 NeoForge jar built the same way: six jars from one command, all confirmed in game by Chris.
- Entry classes in [multiversion/loaders/forge](multiversion/loaders/forge) and [multiversion/loaders/fabric](multiversion/loaders/fabric) (Fabric runs in `preLaunch`, before TaCZ starts).
- One metadata template per loader, filled per target from `TARGETS` in [multiversion/build.py](multiversion/build.py); the jar check verifies metadata, ranges and `pack.mcmeta`. 18 unit tests.

### Changed
- `multiversion/targets/` was replaced by the loader templates; the 26.3 NeoForge metadata stayed byte-identical.

### Fixed
- 1.21.1 Forge "failed to load a valid ResourcePackInfo": Forge jars now carry `pack.mcmeta`; confirmed in game.
- TaCZ 1.2.0 chat warning "do not declare support for Minecraft 1.21.1": format C now declares `[1.21.1]` in `gunpack.meta.json`; confirmed in game.

### Open
- TaCZ Fabric shoot/aim keys clash with break/place on the main mouse buttons (TaCZ issue; side buttons work).
- Next: Step 4, older versions (1.20.1, 1.19.2, 1.18.2). Nothing committed yet.

## [Unreleased] - 2026-12-01 - content for every TaCZ format

### Added
- [multiversion/build.py](multiversion/build.py) writes the gun pack in all four content formats (A: 1.18.2/1.19.2, B: 1.20.1, C: 1.21.1, D: 26.3) into `build/multiversion/content/<format>/`, from the one source in `src/main/resources`.
- Content check per format: recipe folder, ingredient style, `group`, only tags the TaCZ jars of that format use, every JSON valid (comments allowed, as TaCZ reads them). Jars are packed from the checked content.
- [multiversion/test_build.py](multiversion/test_build.py): 12 unit tests, run with `python -m unittest discover multiversion`.

### Changed
- `c:slimeballs` is written as `minecraft:slime_ball` in every format, because no TaCZ version uses that tag in its own recipes.
- The 26.3 NeoForge jar is unchanged in content (same files and bytes as before, only the index order differs).

### Did not work
- The first check run failed on gun and display JSON with `//` comments; the check now strips comments like TaCZ's lenient reader.

### Open
- Formats A and B are only checked by the script, not loaded in a game yet (Step 4, unverified). Next: Step 3, all loaders for 1.21.1 and 26.3.

## [0.1.2] - 2026-12-01

### Fixed
- Ammo recipes did not show up in TaCZ 1.2: they had no `group`, so TaCZ put them in a tab that does not exist. 10mm is now in the Ammo Workbench's *Personal Defense Cartridges* tab, Fusion Cells and 2mm EC in *Large Caliber & Specialized*.
- Five guns shared a copy-pasted damage profile (55 base, 70 point-blank). Damage is now on the TaCZ scale (issue #2):
  - 10mm Pistol: 11 close, 6 far
  - Assault Rifle: 8 close, 5 far
  - Laser Pistol: 9 close, 5 far
  - Laser Rifle: 11 close, 7 far
  - Gauss Rifle: 40 close, 30 far


### Changed
- Pack info shows "Fallout Gunpack", version 0.1.2 and both authors.
- README explains where ammo is crafted and how to change gun damage (TaCZ `DamageBaseMultiplier` or a datapack).

## [0.1.1] - 2025-01-07

### Fixed
- Fixed 10mm ammo recipe using invalid gunpowder tag - now uses direct `minecraft:gunpowder` item reference
- Fixed DZJ-08 Scope not appearing in creative menu - changed `"hidden": false` in attachment index
- Fixed typo in `gauss_rifle_display.json` sound reference (`gauss_rifleput_away` → `gauss_rifle_put_away`)
- Fixed non-existent sound reference for Gauss Rifle inspect_empty (now uses standard inspect sound)
- Removed invalid reload sound reference from DZJ-08 display file (disposable weapon doesn't need reload sound)

### Added
- **Ammo Crafting Recipes** (Gun Smith Table):
  - 10mm Bullets: Crafts 16 rounds using iron ingots (2), gunpowder (3), iron nuggets (5)
  - Fusion Cells: Crafts 12 rounds using iron ingots (2), redstone dust (6), glowstone dust (3), glass blocks (2)
  - 2mm EC: Crafts 4 rounds using iron ingots (3), redstone dust (8), glowstone dust (4), diamond (1)
- **Attachment Crafting Recipe** (Gun Smith Table):
  - DZJ-08 Scope: Crafts 1 scope using iron ingots (6), glass blocks (4), redstone dust (2), iron nuggets (8)
- Complete language translations for scope attachment (English and Chinese)

### Changed
- Enhanced README.md with detailed Features section documenting all weapons, ammo types, and crafting system

## [0.1.0] - 2024-2025

### Added
- Initial NeoForge 1.21.1 port of LesRaisins Studio's Fallout Gunpack
- **8 Fallout-themed Weapons**:
  - 10mm Pistol - Classic wasteland sidearm
  - Assault Rifle - Commonwealth favorite (uses TaCZ 5.56x45 ammo)
  - Laser Pistol - AER9 energy weapon
  - Laser Rifle - AER9 rifle variant
  - Gauss Rifle - Electromagnetic powerhouse
  - X26 Taser - Pre-war self-defense weapon
  - DZJ-08 Rocket Launcher - Disposable anti-armor weapon (uses TaCZ RPG rockets)
  - QLZ87 Chinese Grenade Launcher - Pre-war ordinance (uses TaCZ 40mm grenades)
- **3 Custom Ammo Types**:
  - 10mm Bullets (stack size: 60)
  - Fusion Cells (stack size: 60)
  - 2mm EC (stack size: 15)
- **1 Attachment**:
  - DZJ-08 Scope (built-in scope for rocket launcher)
- Complete gun crafting recipes (8 recipes)
- Full asset implementation:
  - 3D models and geometry for all weapons
  - UV textures for all items
  - Slot and HUD icons
  - 57 sound files (fire, reload, inspect, draw, put away sounds)
  - 7 animation files (GLTF format)
- Bilingual support (English and Chinese)
- Complete weapon data files with balanced stats:
  - Damage values
  - Recoil patterns
  - Fire modes (auto/semi)
  - Reload times
  - Ammo capacities
  - Attachment slots

### Technical
- Built with Gradle 9.0.0
- Compatible with TaCZ 1.1.6+
- Uses NeoForge convention tags (c:) for cross-mod compatibility
- Follows TaCZ addon structure for proper integration
- Standalone JAR packaging (not datapack extraction)

---

## Version History Summary

- **0.2.0** - Every TaCZ version (Forge, NeoForge, Fabric, 1.18.2 to 26.3) and settings
- **0.1.2** - Craftable ammo, balanced damage, pack info
- **0.1.1** - Bug fixes and recipe additions
- **0.1.0** - Initial NeoForge port release

---

### Notes
- Some weapons intentionally use base TaCZ ammunition (Assault Rifle, DZJ-08, QLZ87) as they are real-world weapons, not Fallout-specific designs
- This is an **unofficial port** with explicit permission from the original author of the Fallout Gunpack
- Report bugs in this repository's Issues tab, NOT to the original developers
