package me.xjqsh;

import java.nio.file.Paths;

import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;

/** Loader entry for Forge: reads the settings file and puts the gun pack where TaCZ scans for gun packs. */
@Mod(Fallout.MOD_ID)
public class Fallout {
    public static final String MOD_ID = "tacz_fallout";

    // Forge 1.19.2 and newer hand the loading context to this constructor (the form TaCZ itself uses).
    public Fallout(FMLJavaModLoadingContext context) {
        start();
    }

    // Forge 1.18.2 only calls a constructor without arguments.
    public Fallout() {
        start();
    }

    private static void start() {
        FalloutTab.register(PackExporter.exportWithConfigFile(Paths.get("")));
    }
}
