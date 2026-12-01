# [Unofficial] NeoForge Port of LesRaisins Studio's Fallout-themed [TACZ] Fallout Gunpack

**DO NOT REPORT ANY BUGS WITH THIS PORT TO THE ORIGINAL DEVS!** Report bugs here in this project's issues tab.

![Fallout Gunpack preview](https://q1.boheurl.com/lesraisins/i/2025/01/08/fallout.png)

Fallout Gunpack is a Fallout 4 themed TaCZ addon mod featuring elaborate wasteland weapons plus colorful favorites from other creators. Subscribe for more exquisite Fallout weapons in future updates.

![Weapons showcase](https://q1.boheurl.com/lesraisins/i/2025/01/08/1k1udu.png)
![All guns preview](https://q1.boheurl.com/lesraisins/i/2025/01/08/fallout_cf_allgun.png)

## Dependencies & Installation
![Dependency info](https://q1.boheurl.com/lesraisins/i/2025/01/08/fallout_dependency.png)

- Place the `.jar` file in your `mods` folder **(not** tacz gunpack path).
- Requires **TaCZ 1.1.6+** for **Minecraft 1.21.1** (NeoForge loader).

| Minecraft | Addon Version | TaCZ Version |
|-----------|---------------|--------------|
| 1.21.1    | 0.1.2         | 1.2.0+       |

## Crafting
- **Guns** are crafted at the TaCZ **Gun Smith Table**.
- **Ammo** (10mm, Fusion Cell, 2mm EC) is crafted at the TaCZ **Ammo Workbench**: 10mm is in the *Personal Defense Cartridges* tab, Fusion Cells and 2mm EC are in the *Large Caliber & Specialized* tab.
- The **DZJ-08 Scope** is crafted at the TaCZ **Attachment Workbench**.

## Settings
All settings are in `config/tacz_fallout-startup.toml` and take effect after a restart. On NeoForge they also show in the **Dungeon Configs** menu (from Dungeon Config or Almanac) under "Fallout Gunpack".

| Setting | Default | What it does |
|---|---|---|
| `general.enabled` | `true` | Load the gun pack. `false` removes the pack from the `tacz` folder. |
| `recipes.guns`, `recipes.ammo`, `recipes.scope` | `true` | Offer the Fallout gun, ammo and scope recipes. |
| `damage.multiplier` | `1.0` | Multiplies the damage of every Fallout gun (0 to 10). |
| `damage.<gun>` | the gun's own value | Close-range damage per shot, as shown in the gun tooltip (0 to 1000). All other damage of the gun (distance table, explosion) changes by the same share. |

Invalid values fall back to their default. Melee damage is not changed.

## Credits & Notes
**Original Author:** LesRaisins Studio (creator of the original Fallout Gunpack)  
**Port Author:** Britakee

**Publishing Note:** Original TaCZ dev has explicitly approved publishing this NeoForge port: "it's ok to create the project and release it yourself... you can add me as the 'original author' or under any other appropriate role."

**Important Note from Original Devs:** The previous approach of extracting JAR contents directly into the tacz folder is not ideal. This port uses a unified packaging process with lowcodefml (similar to the latest Delta Force Melee Pack).

![Credits image](https://s1.directupload.eu/images/260101/sq85hf22.png)
