package me.xjqsh;

import net.neoforged.fml.common.Mod;

/** Loader entry for NeoForge: puts the gun pack where TaCZ scans for gun packs. */
@Mod(Fallout.MOD_ID)
public class Fallout {
    public static final String MOD_ID = "tacz_fallout";

    public Fallout() {
        PackExporter.export();
    }
}
