# [Unofficial] Port of LesRaisins Studio's Fallout-themed [TACZ] Fallout Gunpack for every TaCZ version

**DO NOT REPORT ANY BUGS WITH THIS PORT TO THE ORIGINAL DEVS!** Report bugs here in this project's issues tab.

![Fallout Gunpack preview](https://q1.boheurl.com/lesraisins/i/2025/01/08/fallout.png)

Fallout Gunpack is a Fallout 4 themed TaCZ addon mod featuring elaborate wasteland weapons plus colorful favorites from other creators. Subscribe for more exquisite Fallout weapons in future updates.

![Weapons showcase](https://q1.boheurl.com/lesraisins/i/2025/01/08/1k1udu.png)
![All guns preview](https://q1.boheurl.com/lesraisins/i/2025/01/08/fallout_cf_allgun.png)

## Dependencies & Installation
![Dependency info](https://q1.boheurl.com/lesraisins/i/2025/01/08/fallout_dependency.png)

- Download the jar for your Minecraft version and loader and place it in your `mods` folder **(not** the tacz gunpack folder).
- Install the matching TaCZ from the table. Quilt players use the Fabric jar.
- At every start the mod keeps its own copy of the pack up to date in `<game folder>/tacz/fallout_gunpack`, where every TaCZ version reads gun packs. Do not edit files there: they are rewritten at the next start. Use the settings below instead.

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

The 0.2.0 files were named `tacz_fallout-0.2.0+mc<minecraft>-<loader>.jar`.

Forge is supported up to 1.20.1; from 1.21.1 on use NeoForge or Fabric. Versions up to 0.1.2 were for 1.21.1 NeoForge only.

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
| `recipes.guns`, `recipes.ammo`, `recipes.scope` | `true` | Offer the Fallout gun, ammo and scope recipes. |
| `damage.multiplier` | `1.0` | Multiplies the damage of every Fallout gun (0 to 10). |
| `damage.<gun>` | the gun's own value | Close-range damage per shot, as shown in the gun tooltip (0 to 1000). All other damage of the gun (distance table, explosion) changes by the same share. |

Invalid values fall back to their default. Melee damage is not changed.

### Changing gun damage
1. Open the settings: the **Dungeon Configs** menu on NeoForge, or `config/tacz_fallout-startup.toml` (the file appears after the first start).
2. Under **Damage**, set the close-range damage of a gun, for example the 10mm Pistol from `11` to `20`, or raise `multiplier` to make every Fallout gun stronger (`2.0` doubles all of them).
3. Restart the game. The gun tooltip shows the new value.

On a server, change the server's file; TaCZ sends gun data from the server to players. Whether this reaches players in every version is not tested yet.

## Credits & Notes
**Original Author:** LesRaisins Studio (creator of the original Fallout Gunpack)  
**Port Author:** Britakee

**Publishing Note:** Original TaCZ dev has explicitly approved publishing this port: "it's ok to create the project and release it yourself... you can add me as the 'original author' or under any other appropriate role."

**How it is packaged:** the pack ships as one normal mod jar per Minecraft version and loader, so players never copy files by hand. The jar puts the pack where each TaCZ version reads it and keeps it in step with the settings.

**Known issue (TaCZ, not this pack):** on TaCZ Fabric 1.21.1, shooting and aiming do nothing while they share the left/right mouse button with break/place; binding them to other buttons works.

![Credits image](https://s1.directupload.eu/images/260101/sq85hf22.png)
