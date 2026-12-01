package me.xjqsh;

import java.nio.file.Paths;

import net.fabricmc.loader.api.entrypoint.PreLaunchEntrypoint;

/**
 * Loader entry for Fabric and Quilt: reads the settings file and puts the gun pack where TaCZ scans for gun packs.
 * Runs before every mod's main entrypoint, so the pack is in place before TaCZ starts, whatever the mod order.
 * Uses no Minecraft classes, which is what the pre-launch phase requires.
 */
public class Fallout implements PreLaunchEntrypoint {
    public static final String MOD_ID = "tacz_fallout";

    @Override
    public void onPreLaunch() {
        PackExporter.exportWithConfigFile(Paths.get(""));
    }
}
