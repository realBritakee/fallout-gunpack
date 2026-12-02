package net.minecraft.core;

import net.minecraft.resources.Identifier;

/** Compile-only stub of Minecraft's Registry (only register, as TaCZ Reforged 26.3 calls it). Never packaged. */
public interface Registry<T> {
    static <V, T extends V> T register(Registry<V> registry, Identifier id, T value) {
        throw new UnsupportedOperationException("stub");
    }
}
