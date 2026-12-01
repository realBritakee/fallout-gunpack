package net.neoforged.fml;

import net.neoforged.fml.config.IConfigSpec;
import net.neoforged.fml.config.ModConfig;

/** Compile-only stub of FML's ModContainer, same signature in FML 4.0.42 and 12.0.17. Never packaged. */
public abstract class ModContainer {
    public void registerConfig(ModConfig.Type type, IConfigSpec spec) {
        throw new UnsupportedOperationException("stub");
    }
}
