package net.neoforged.neoforge.registries;

import java.util.function.Supplier;

import net.minecraft.core.Registry;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.neoforged.bus.api.Event;

/** Compile-only stub of NeoForge's RegisterEvent, signatures read from NeoForge 26.3.0.118. Never packaged. */
public class RegisterEvent extends Event {
    public ResourceKey<? extends Registry<?>> getRegistryKey() {
        throw new UnsupportedOperationException("stub");
    }

    public <T> void register(ResourceKey<? extends Registry<T>> registryKey, Identifier id, Supplier<T> value) {
        throw new UnsupportedOperationException("stub");
    }
}
