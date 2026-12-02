package me.xjqsh;

import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.CreativeModeTab;

/**
 * The creative tab "Fallout Gunpack" for Minecraft 26.3 on Fabric (TaCZ Reforged): all Fallout guns, ammo and the
 * scope in one place. The items also stay in TaCZ's own tabs. Registered the way TaCZ registers its own tabs.
 */
final class FalloutTab {
    private FalloutTab() {
    }

    static void register(Settings settings) {
        if (!settings.creativeTabEnabled() || !settings.packEnabled()) {
            return;
        }
        try {
            Registry.register(BuiltInRegistries.CREATIVE_MODE_TAB, TabItems.id(TabItems.TAB_ID), build());
        } catch (RuntimeException | LinkageError e) {
            System.err.println("[Fallout Gunpack] Could not register the creative tab: " + e);
        }
    }

    private static CreativeModeTab build() {
        return CreativeModeTab.builder(CreativeModeTab.Row.TOP, 0)
                .title(Component.translatable(TabItems.TITLE_KEY))
                .icon(TabItems::icon)
                .displayItems((parameters, output) -> TabItems.items().forEach(output::accept))
                .build();
    }
}
