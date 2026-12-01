package net.neoforged.bus.api;

import java.util.function.Consumer;

/** Compile-only stub of the NeoForge mod event bus, signature read from bus 8.0.5 (NeoForge 26.3). Never packaged. */
public interface IEventBus {
    <T extends Event> void addListener(Class<T> eventType, Consumer<T> listener);
}
