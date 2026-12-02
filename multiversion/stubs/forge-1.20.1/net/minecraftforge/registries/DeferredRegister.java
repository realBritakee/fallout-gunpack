package net.minecraftforge.registries;

import java.util.function.Supplier;

import net.minecraft.core.Registry;
import net.minecraft.resources.ResourceKey;
import net.minecraftforge.eventbus.api.IEventBus;

/** Compile-only stub of Forge's DeferredRegister (Forge 1.20.1). Never packaged. */
public class DeferredRegister<T> {
    public static <T> DeferredRegister<T> create(ResourceKey<? extends Registry<T>> key, String modId) {
        throw new UnsupportedOperationException("stub");
    }

    public <I extends T> RegistryObject<I> register(String name, Supplier<? extends I> value) {
        throw new UnsupportedOperationException("stub");
    }

    public void register(IEventBus bus) {
        throw new UnsupportedOperationException("stub");
    }
}
