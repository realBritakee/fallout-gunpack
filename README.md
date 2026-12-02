<p align="center">
<img src="https://img.shields.io/badge/Forge-1.18.2_to_1.20.1-df8c4a?style=for-the-badge&labelColor=1e2a3a" alt="Forge">
<img src="https://img.shields.io/badge/Fabric-1.20.1_to_26.3-dbd0b4?style=for-the-badge&labelColor=38342a" alt="Fabric">
<img src="https://img.shields.io/badge/NeoForge-1.21.1_and_26.3-d7742f?style=for-the-badge&labelColor=3a2418" alt="NeoForge">
</p>

<p align="center">
<a href="https://www.curseforge.com/minecraft/mc-mods/timeless-and-classics-zero"><img src="https://img.shields.io/badge/Requires-TaCZ-2d2d2d?style=for-the-badge&labelColor=dddddd" alt="Requires TaCZ"></a>
<a href="https://github.com/realBritakee/fallout-gunpack"><img src="https://img.shields.io/badge/Source-GitHub-2d2d2d?style=for-the-badge&logo=github&logoColor=181717&labelColor=dddddd" alt="Source"></a>
<a href="https://github.com/realBritakee/fallout-gunpack/issues"><img src="https://img.shields.io/badge/Report-Bugs-2d2d2d?style=for-the-badge&logo=github&logoColor=181717&labelColor=dddddd" alt="Report bugs"></a>
<a href="https://www.curseforge.com/minecraft/mc-mods/unofficial-tacz-fallout-gunpack"><img src="https://img.shields.io/curseforge/dt/1413748?label=&color=2d2d2d&labelColor=dddddd&style=for-the-badge&logo=curseforge&logoColor=f16436" alt="CurseForge downloads"></a>
<a href="https://modrinth.com/mod/unofficial-tacz-fallout-gunpack"><img src="https://img.shields.io/modrinth/dt/m6m1tv5d?label=&color=2d2d2d&labelColor=dddddd&style=for-the-badge&logo=modrinth&logoColor=1bd96a" alt="Modrinth downloads"></a>
</p>

<p align="center">
<a href="https://www.curseforge.com/minecraft/mc-mods/dungeonconfig"><img src="https://img.shields.io/badge/Optional-Dungeon_Config-2d2d2d?style=for-the-badge&labelColor=dddddd" alt="Optional: Dungeon Config"></a>
<a href="https://modrinth.com/mod/almanac"><img src="https://img.shields.io/badge/Optional-Almanac-2d2d2d?style=for-the-badge&labelColor=dddddd" alt="Optional: Almanac"></a>
</p>

## About

Unofficial port of LesRaisins Studio's Fallout-themed **[TACZ] Fallout Gunpack**, now for every TaCZ version. Fallout 4 themed weapons for the wasteland, plus a few colorful favorites.

**Please do not report bugs with this port to the original developers.** Report them in this project's [issues tab](https://github.com/realBritakee/fallout-gunpack/issues).

## Weapons

<table align="center">
<tr>
<td align="center" valign="bottom"><img src="docs/guns/10mm_pistol.png" alt="10mm Pistol" height="150"><br><b>10mm Pistol</b></td>
<td align="center" valign="bottom"><img src="docs/guns/laser_pistol.png" alt="Laser Pistol" height="150"><br><b>Laser Pistol</b></td>
<td align="center" valign="bottom"><img src="docs/guns/x26.png" alt="X26 Taser" height="150"><br><b>X26 Taser</b></td>
</tr>
<tr>
<td align="center" valign="bottom"><img src="docs/guns/assault_rifle.png" alt="Assault Rifle" height="150"><br><b>Assault Rifle</b></td>
<td align="center" valign="bottom"><img src="docs/guns/laser_rifle.png" alt="Laser Rifle" height="150"><br><b>Laser Rifle</b></td>
<td align="center" valign="bottom"><img src="docs/guns/gauss_rifle.png" alt="Gauss Rifle" height="150"><br><b>Gauss Rifle</b></td>
</tr>
<tr>
<td align="center" valign="bottom" colspan="2"><img src="docs/guns/dzj08.png" alt="DZJ-08 Rocket Launcher" height="150"><br><b>DZJ-08 Rocket Launcher</b></td>
<td align="center" valign="bottom"><img src="docs/guns/qlz87.png" alt="QLZ87 Grenade Launcher" height="150"><br><b>QLZ87 Grenade Launcher</b></td>
</tr>
</table>

## Features

- **8 weapons:** 10mm Pistol, Assault Rifle, Laser Pistol, Laser Rifle, Gauss Rifle, X26 Taser, DZJ-08 Rocket Launcher, QLZ87 Grenade Launcher
- **3 ammo types:** 10mm, Fusion Cell, 2mm EC
- **1 attachment:** DZJ-08 Scope
- **Attachments fit:** TaCZ sights, scopes, muzzles, magazines and stocks can be put on the 10mm Pistol, Assault Rifle, Laser Pistol, Laser Rifle and Gauss Rifle (setting `general.attachments`).
- **Settings:** switch the pack or its recipes on and off, change the damage of each gun or of all guns at once. With Dungeon Config or Almanac (NeoForge) they show in the Dungeon Configs menu; otherwise edit `config/tacz_fallout-startup.toml`.

## Installation

- Download the jar for your Minecraft version and loader and place it in your `mods` folder (**not** the tacz gunpack folder).
- Install the matching TaCZ from the table. Quilt players use the Fabric jar.
- At every start the mod keeps its own copy of the pack up to date in `<game folder>/tacz/fallout_gunpack`, where every TaCZ version reads gun packs. Do not edit files there: they are rewritten at the next start. Use the settings below instead.

### Supported versions

| Minecraft | Loader | Jar | Needs TaCZ |
|---|---|---|---|
| 1.18.2 | Forge | `tacz_fallout-forge-1.18.2-<version>.jar` | TaCZ 1.1.4+ |
| 1.19.2 | Forge | `tacz_fallout-forge-1.19.2-<version>.jar` | TaCZ 1.1.4+ |
| 1.20.1 | Forge | `tacz_fallout-forge-1.20.1-<version>.jar` | TaCZ 1.1.8+ |
| 1.20.1 | Fabric, Quilt | `tacz_fallout-fabric-1.20.1-<version>.jar` | TaCZ Reforged (Fabric) 1.1.8+ |
| 1.21.1 | NeoForge | `tacz_fallout-neoforge-1.21.1-<version>.jar` | TaCZ 1.2.0+ |
| 1.21.1 | Fabric, Quilt | `tacz_fallout-fabric-1.21.1-<version>.jar` | TaCZ Reforged (Fabric) 1.1.8+ |
| 26.3 | NeoForge | `tacz_fallout-neoforge-26.3-<version>.jar` | TaCZ Reforged 1.1.8+ |
| 26.3 | Fabric, Quilt | `tacz_fallout-fabric-26.3-<version>.jar` | TaCZ Reforged (Fabric) 1.1.8+ |

The 0.2.0 files were named `tacz_fallout-0.2.0+mc<minecraft>-<loader>.jar`. Forge is supported up to 1.20.1; from 1.21.1 on use NeoForge or Fabric. Versions up to 0.1.2 were for 1.21.1 NeoForge only.

## Crafting

- **Guns** are crafted at the TaCZ **Gun Smith Table**.
- **Ammo** (10mm, Fusion Cell, 2mm EC) is crafted at the TaCZ **Ammo Workbench**: 10mm is in the *Personal Defense Cartridges* tab, Fusion Cells and 2mm EC are in the *Large Caliber & Specialized* tab.
- The **DZJ-08 Scope** is crafted at the TaCZ **Attachment Workbench**.
- On 1.18.2 and 1.19.2 (TaCZ 1.1.4) there are no separate workbenches: guns, ammo and the scope are all crafted at the **Gun Smith Table**.

## Settings

All settings are in `config/tacz_fallout-startup.toml` and take effect after a restart. On NeoForge they also show in the **Dungeon Configs** menu (from Dungeon Config or Almanac) under "Fallout Gunpack"; neither mod is required. On Forge and Fabric, edit the file with a text editor.

| Setting | Default | What it does |
|---|---|---|
| `general.enabled` | `true` | Load the gun pack. `false` removes the pack from the `tacz` folder. |
| `general.creative_tab` | `true` | Show the Fallout Gunpack creative tab (not on 1.21.1 NeoForge, where TaCZ has its own). `false` removes it. |
| `general.attachments` | `true` | Allow TaCZ attachments (sights, muzzles, magazines, stocks) on the Fallout guns that have attachment slots. `false` leaves the attachment lists out. |
| `recipes.guns`, `recipes.ammo`, `recipes.scope` | `true` | Offer the Fallout gun, ammo and scope recipes. |
| `damage.multiplier` | `1.0` | Multiplies the damage of every Fallout gun (0 to 10). |
| `damage.<gun>` | the gun's own value | Close-range damage per shot, as shown in the gun tooltip (0 to 1000). All other damage of the gun (distance table, explosion) changes by the same share. |

Invalid values fall back to their default. Melee damage is not changed.

### Changing gun damage

1. Open the settings: the **Dungeon Configs** menu on NeoForge, or `config/tacz_fallout-startup.toml` (the file appears after the first start).
2. Under **Damage**, set the close-range damage of a gun, for example the 10mm Pistol from `11` to `20`, or raise `multiplier` to make every Fallout gun stronger (`2.0` doubles all of them).
3. Restart the game. The gun tooltip shows the new value.

On a server, change the server's file; TaCZ sends gun data from the server to players. Whether this reaches players in every version is not tested yet.

## Optional compatibility

Neither mod is required. On NeoForge, [Dungeon Config](https://www.curseforge.com/minecraft/mc-mods/dungeonconfig) or [Almanac](https://modrinth.com/mod/almanac) adds a settings menu for this pack (Dungeon Configs, under "Fallout Gunpack"). Without them, edit `config/tacz_fallout-startup.toml`.

<details>
<summary>Settings screenshots (with Dungeon Config or Almanac)</summary>

<p align="center"><img src="docs/settings/dungeon-configs.png" alt="Dungeon Configs menu" width="100%"></p>
<p align="center"><img src="docs/settings/general.png" alt="General settings" width="100%"></p>
<p align="center"><img src="docs/settings/recipes.png" alt="Recipe settings" width="100%"></p>
<p align="center"><img src="docs/settings/damage.png" alt="Damage settings" width="100%"></p>

</details>

## Known issue

On TaCZ Fabric 1.21.1 (a TaCZ issue, not this pack), shooting and aiming do nothing while they share the left/right mouse button with break/place; binding them to other buttons works.

## Credits

**Original author:** LesRaisins Studio, creator of the Fallout Gunpack  
**Port:** Britakee

**Publishing note:** the original author of the Fallout Gunpack explicitly approved publishing this port: "it's ok to create the project and release it yourself... you can add me as the 'original author' or under any other appropriate role."

**How it is packaged:** the pack ships as one normal mod jar per Minecraft version and loader, so players never copy files by hand. The jar puts the pack where each TaCZ version reads it and keeps it in step with the settings.

<p align="center"><img src="docs/credits.png" alt="Message from the original author of the Fallout Gunpack approving this port" width="100%"></p>
