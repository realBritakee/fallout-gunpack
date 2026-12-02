package me.xjqsh;

import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.CreativeModeTab;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.RegisterEvent;

/**
 * The creative tab "Fallout Gunpack" for Minecraft 26.3 on NeoForge: all Fallout guns, ammo and the scope in one
 * place. The items also stay in TaCZ's own tabs. Registered through NeoForge's RegisterEvent.
 */
final class FalloutTab {
    private FalloutTab() {
    }

    static void register(IEventBus bus, Settings settings) {
        if (!settings.creativeTabEnabled() || !settings.packEnabled()) {
            return;
        }
        try {
            bus.addListener(RegisterEvent.class, FalloutTab::onRegister);
        } catch (RuntimeException | LinkageError e) {
            System.err.println("[Fallout Gunpack] Could not add the creative tab: " + e);
        }
    }

    private static void onRegister(RegisterEvent event) {
        if (!Registries.CREATIVE_MODE_TAB.equals(event.getRegistryKey())) {
            return;
        }
        try {
            event.register(Registries.CREATIVE_MODE_TAB, TabItems.id(TabItems.TAB_ID), FalloutTab::build);
        } catch (RuntimeException | LinkageError e) {
            System.err.println("[Fallout Gunpack] Could not register the creative tab: " + e);
        }
    }

    private static CreativeModeTab build() {
        return CreativeModeTab.builder()
                .title(Component.translatable(TabItems.TITLE_KEY))
                .icon(TabItems::icon)
                .displayItems((parameters, output) -> TabItems.items().forEach(output::accept))
                .build();
    }
}
