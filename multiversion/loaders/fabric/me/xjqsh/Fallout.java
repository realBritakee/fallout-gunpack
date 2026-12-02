package me.xjqsh;

import java.nio.file.Paths;

import net.fabricmc.api.ModInitializer;
import net.fabricmc.loader.api.entrypoint.PreLaunchEntrypoint;

/**
 * Loader entry for Fabric and Quilt: reads the settings file and puts the gun pack where TaCZ scans for gun packs.
 * The pre-launch part runs before every mod's main entrypoint, so the pack is in place before TaCZ starts, whatever
 * the mod order; it uses no Minecraft classes, which is what the pre-launch phase requires. The main entrypoint
 * runs later and registers the creative tab (where the version has one).
 */
public class Fallout implements PreLaunchEntrypoint, ModInitializer {
    public static final String MOD_ID = "tacz_fallout";

    private static Settings settings;

    @Override
    public void onPreLaunch() {
        settings = PackExporter.exportWithConfigFile(Paths.get(""));
    }

    @Override
    public void onInitialize() {
        if (settings != null) {
            FalloutTab.register(settings);
        }
    }
}
