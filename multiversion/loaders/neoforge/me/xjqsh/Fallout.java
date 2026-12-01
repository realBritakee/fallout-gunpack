package me.xjqsh;

import java.nio.file.Paths;

import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModContainer;
import net.neoforged.fml.common.Mod;

/** Loader entry for NeoForge: registers the settings and puts the gun pack where TaCZ scans for gun packs. */
@Mod(Fallout.MOD_ID)
public class Fallout {
    public static final String MOD_ID = "tacz_fallout";

    // NeoForge allows exactly one public constructor and hands it the mod's event bus and container.
    public Fallout(IEventBus bus, ModContainer container) {
        Settings settings = NeoForgeSettings.register(container, new Settings(PackExporter.gunDefaults()));
        PackExporter.export(Paths.get(""), settings);
        FalloutTab.register(bus, settings);
    }
}
