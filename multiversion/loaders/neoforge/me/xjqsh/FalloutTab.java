package me.xjqsh;

import net.neoforged.bus.api.IEventBus;

/**
 * The creative tab "Fallout Gunpack". This is the default for Minecraft versions without a tab: it does nothing.
 * A version that has one replaces this file with its own (see {@code overlay} in build.py).
 */
final class FalloutTab {
    private FalloutTab() {
    }

    static void register(IEventBus bus, Settings settings) {
    }
}
